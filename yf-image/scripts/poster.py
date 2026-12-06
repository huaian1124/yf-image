from __future__ import annotations

import argparse
import base64
import hashlib
import re
import sys
from contextlib import contextmanager, nullcontext
from dataclasses import dataclass
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import unquote, urlsplit

ASSETS = Path(__file__).resolve().parents[1] / "assets"
IMAGE_TYPES = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
    ".webp": "image/webp", ".avif": "image/avif", ".svg": "image/svg+xml",
}
FONT_TYPES = {".woff": "font/woff", ".woff2": "font/woff2", ".ttf": "font/ttf", ".otf": "font/otf"}
MEDIA_TYPES = IMAGE_TYPES | FONT_TYPES
BLOCKED_TAGS = {"base", "embed", "form", "frame", "iframe", "link", "object", "script"}
CSS_URL = re.compile(r"""url\(\s*(?:"([^"]*)"|'([^']*)'|([^)\s]+))\s*\)""", re.I)
GENERATED = re.compile(r"<!-- yf-image:(head|editor) -->.*?<!-- /yf-image:\1 -->", re.S)
FORMAT_NAMES = {"html", "png", "jpg", "pdf", "psd"}


@dataclass(frozen=True)
class Size:
    width: int
    height: int
    unit: str

    @property
    def viewport(self) -> dict[str, int]:
        factor = 96 / 25.4 if self.unit == "mm" else 1
        return {"width": max(1, round(self.width * factor)), "height": max(1, round(self.height * factor))}

    @property
    def label(self) -> str:
        return f"{self.width}x{self.height}" + ("mm" if self.unit == "mm" else "")


def parse_size(raw: str) -> Size:
    match = re.fullmatch(r"([1-9]\d*)[x×]([1-9]\d*)(px|mm)?", raw.strip().lower())
    if not match:
        raise argparse.ArgumentTypeError("尺寸示例 1080x1350 或 210x297mm")
    return Size(int(match[1]), int(match[2]), match[3] or "px")


def parse_formats(raw: str) -> tuple[str, ...]:
    values = tuple(dict.fromkeys(item.strip().lower() for item in raw.split(",")))
    if not set(values) <= FORMAT_NAMES:
        raise argparse.ArgumentTypeError("可导出 html、png、jpg、pdf、psd，多个格式用逗号隔开")
    return values


class LocalLayout(HTMLParser):
    def __init__(self, directory: Path):
        super().__init__(convert_charrefs=False)
        self.directory = directory
        self.parts: list[str] = []
        self.cache: dict[Path, str] = {}
        self.poster_count = 0
        self.in_style = False

    def embed(self, raw: str) -> str:
        value = raw.strip()
        if value.startswith("#"):
            return value
        if value.startswith("data:") and value.split(";base64,", 1)[0][5:] in MEDIA_TYPES.values():
            if ";base64," in value:
                return value
        url = urlsplit(value)
        relative = Path(unquote(url.path))
        if url.scheme or url.netloc or relative.anchor or not value:
            raise ValueError(f"素材须使用项目内文件：{value[:120]}")
        path = (self.directory / relative).resolve()
        if not path.is_relative_to(self.directory) or not path.is_file():
            raise ValueError(f"素材须使用项目内文件：{value[:120]}")
        mime = MEDIA_TYPES.get(path.suffix.lower())
        if mime is None:
            raise ValueError(f"暂不支持该素材格式：{path.name}")
        if path not in self.cache:
            encoded = base64.b64encode(path.read_bytes()).decode("ascii")
            self.cache[path] = f"data:{mime};base64,{encoded}"
        return self.cache[path]

    def css(self, value: str) -> str:
        if re.search(r"@import\b", value, re.I):
            raise ValueError("请内联样式表并移除 CSS @import。")

        def replace_url(match: re.Match) -> str:
            url = next(group for group in match.groups() if group is not None)
            return f'url("{self.embed(url)}")'

        return CSS_URL.sub(replace_url, value)

    def add_tag(self, tag, attrs, closing=""):
        if tag in BLOCKED_TAGS:
            raise ValueError(f"请从源稿移除 <{tag}>，保留静态 HTML 和内联 CSS。")
        markup = []
        for key, value in attrs:
            if key in {"srcset", "http-equiv", "srcdoc", "background"} or key.startswith("on"):
                raise ValueError(f"请从源稿移除 {key} 属性。")
            if key == "data-yf-poster":
                self.poster_count += 1
            if value is not None and key == "src":
                value = self.embed(value)
            if value is not None and key == "style":
                value = self.css(value)
            markup.append(f" {key}" if value is None else f' {key}="{escape(value, quote=True)}"')
        self.parts.append(f"<{tag}{''.join(markup)}{closing}>")
        self.in_style = tag == "style"

    def handle_starttag(self, tag, attrs):
        self.add_tag(tag, attrs)

    def handle_startendtag(self, tag, attrs):
        self.add_tag(tag, attrs, " /")

    def handle_endtag(self, tag):
        self.parts.append(f"</{tag}>")
        if tag == "style":
            self.in_style = False

    def handle_data(self, data):
        self.parts.append(self.css(data) if self.in_style else data)

    def handle_entityref(self, name):
        self.parts.append(f"&{name};")

    def handle_charref(self, name):
        self.parts.append(f"&#{name};")

    def handle_comment(self, data):
        self.parts.append(f"<!--{data}-->")

    def handle_decl(self, decl):
        self.parts.append(f"<!{decl}>")


def build_html(source: Path, size: Size) -> str:
    layout = LocalLayout(source.resolve().parent)
    layout.feed(GENERATED.sub("", source.read_text(encoding="utf-8-sig")))
    layout.close()
    content = "".join(layout.parts)
    if layout.poster_count != 1 or not all(tag in content for tag in ("<head>", "</head>", "</body>")):
        raise ValueError("源稿须为完整 HTML 文档，且包含一个 data-yf-poster 画布。")

    editor = (ASSETS / "editor.html").read_text(encoding="utf-8").strip()
    script = editor.split("<script>", 1)[1].split("</script>", 1)[0]
    digest = base64.b64encode(hashlib.sha256(script.encode("utf-8")).digest()).decode("ascii")
    policy = (
        "default-src 'none'; img-src data:; font-src data:; style-src 'unsafe-inline'; "
        f"script-src 'sha256-{digest}'; base-uri 'none'; form-action 'none'"
    )
    head = (
        '<!-- yf-image:head -->'
        f'<meta http-equiv="Content-Security-Policy" content="{policy}">'
        f"<style>:root{{--yf-width:{size.width}{size.unit};--yf-height:{size.height}{size.unit}}}"
        "body{margin:0}[data-yf-poster]{box-sizing:border-box;width:var(--yf-width);height:var(--yf-height)}"
        "</style><!-- /yf-image:head -->"
    )
    content = content.replace("<head>", "<head>" + head, 1)
    return content.rsplit("</body>", 1)[0] + f"\n<!-- yf-image:editor -->\n{editor}\n<!-- /yf-image:editor -->\n</body></html>\n"


@contextmanager
def open_browser():
    from playwright.sync_api import Error, sync_playwright

    with sync_playwright() as playwright:
        errors = []
        browser = None
        for channel in (None, "chrome", "msedge"):
            try:
                # 透明图层和整张预览统一用灰度抗锯齿，避免叠合后字边出现彩边。
                browser = playwright.chromium.launch(channel=channel, args=["--disable-lcd-text"])
                break
            except Error as exc:
                errors.append(str(exc).split("\n", 1)[0])
        if browser is None:
            raise RuntimeError(f"Chromium 未能启动：{' / '.join(errors)}")
        try:
            yield browser
        except Error as exc:
            raise RuntimeError(str(exc)) from exc
        finally:
            browser.close()


def render(html: str, size: Size, formats: tuple[str, ...]) -> dict[str, bytes]:
    with open_browser() as browser:
        return render_in_browser(browser, html, size, formats)


def render_in_browser(browser, html: str, size: Size, formats: tuple[str, ...]) -> dict[str, bytes]:
    page = browser.new_page(viewport=size.viewport, offline=True, device_scale_factor=1)
    try:
        page.set_content(html, wait_until="load")
        page.emulate_media(media="screen")
        page.evaluate("document.fonts.ready")
        page.add_style_tag(content="#yf-image-editor{display:none!important}")
        issues = page.evaluate("""() => {
            const poster = document.querySelector('[data-yf-poster]');
            const box = poster.getBoundingClientRect();
            const issues = [];
            for (const image of poster.querySelectorAll('img')) {
                if (!image.complete || !image.naturalWidth) issues.push('素材未加载 ' + image.alt);
            }
            for (const field of poster.querySelectorAll('[data-yf-edit]')) {
                const range = document.createRange();
                range.selectNodeContents(field);
                const outside = [...range.getClientRects()].some(rect =>
                    rect.left < box.left - 1 || rect.top < box.top - 1 ||
                    rect.right > box.right + 1 || rect.bottom > box.bottom + 1);
                const style = getComputedStyle(field);
                const clipped =
                    style.overflowY !== 'visible' && field.clientHeight > 0 &&
                    field.scrollHeight > field.clientHeight + 2 ||
                    style.overflowX !== 'visible' && field.clientWidth > 0 &&
                    field.scrollWidth > field.clientWidth + 2;
                if (outside || clipped) issues.push('文字超出可用区域 ' + field.dataset.yfEdit);
                if (!field.innerText.trim() || !field.getClientRects().length || style.visibility !== 'visible') {
                    issues.push('可编辑字段缺少可见内容 ' + field.dataset.yfEdit);
                }
            }
            return issues;
        }""")
        if issues:
            raise ValueError("画布检查未通过\n" + "\n".join(issues))

        poster = page.locator("[data-yf-poster]")
        box = poster.bounding_box()
        logical = size.viewport
        if box is None or abs(box["width"] - logical["width"]) > 1 or abs(box["height"] - logical["height"]) > 1:
            raise ValueError("画布实际尺寸与目标尺寸不符，请检查源稿的尺寸样式。")
        outputs = {}
        if "png" in formats:
            outputs["png"] = poster.screenshot(type="png", animations="disabled")
        if "jpg" in formats:
            outputs["jpg"] = poster.screenshot(type="jpeg", quality=94, animations="disabled")
        if "pdf" in formats:
            page.add_style_tag(content=f"@page{{size:{size.width}{size.unit} {size.height}{size.unit};margin:0}}")
            outputs["pdf"] = page.pdf(print_background=True, prefer_css_page_size=True)
        if "psd" in formats:
            from psd_export import export_layers

            outputs["psd"] = export_layers(page, poster, outputs.get("png"))
        return outputs

    finally:
        page.close()


def write_artifact(path: Path, content: bytes) -> None:
    with NamedTemporaryFile(dir=path.parent, prefix=".yf-image-", delete=False) as file:
        temp = Path(file.name)
        try:
            file.write(content)
            file.close()
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="构建离线可编辑海报，导出本地交付文件。")
    parser.add_argument("source", nargs="?", type=Path, help="海报源稿 HTML")
    dimensions = parser.add_mutually_exclusive_group()
    dimensions.add_argument("--size", type=parse_size, default=parse_size("1080x1350"))
    dimensions.add_argument("--sizes", help="用逗号分隔多个尺寸，共用一次 Chromium 启动")
    parser.add_argument("--formats", type=parse_formats, default=("html", "png"))
    parser.add_argument("--out-dir", type=Path)
    parser.add_argument("--doctor", action="store_true", help="测试当前环境能否实际启动 Chromium")
    args = parser.parse_args()
    if args.doctor:
        with open_browser() as browser:
            print(f"Python {sys.version.split()[0]} · Chromium {browser.version}")
        if "psd" in args.formats:
            from psd_tools import __version__

            print(f"PSD 导出 psd-tools {__version__}")
        return
    if args.source is None:
        parser.error("提供海报源稿 HTML，或运行 --doctor 自检。")
    try:
        sizes = list(dict.fromkeys(parse_size(raw) for raw in args.sizes.split(","))) if args.sizes else [args.size]
    except argparse.ArgumentTypeError as error:
        parser.error(str(error))
    if "psd" in args.formats and any(size.unit != "px" for size in sizes):
        parser.error("PSD 画布使用像素尺寸。毫米尺寸可用于单独导出 PDF。")

    out = (args.out_dir or args.source.resolve().parent / "dist").resolve()
    with (nullcontext() if args.formats == ("html",) else open_browser()) as browser:
        for size in sizes:
            html = build_html(args.source, size)
            outputs = {"html": html.encode("utf-8")} if "html" in args.formats else {}
            if browser is not None:
                outputs.update(render_in_browser(browser, html, size, args.formats))
            out.mkdir(parents=True, exist_ok=True)
            for suffix, content in outputs.items():
                path = out / f"poster-{size.label}.{suffix}"
                write_artifact(path, content)
                print(path)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, ImportError) as exc:
        sys.exit(f"yf-image：{exc}")
