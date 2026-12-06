import base64
from io import BytesIO
import sys
import subprocess
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "yf-image"
sys.path.insert(0, str(SKILL / "scripts"))

from poster import build_html, parse_size, render


PIXEL = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aFpkAAAAASUVORK5CYII="
)


class PosterTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.project = Path(work.name)
        self.source = self.project / "poster.html"
        self.asset = self.project / "花朵 图.png"
        self.asset.write_bytes(PIXEL)
        self.size = parse_size("1080x1350")

    def draft(self, body, styles=""):
        self.source.write_text(
            f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
            f"<style>{styles}</style></head><body><main data-yf-poster>{body}</main></body></html>",
            encoding="utf-8",
        )

    def test_embeds_images_and_keeps_chinese_text_when_rebuilt(self):
        self.draft(
            '<h1 data-yf-edit="标题">入夜见花 &amp; 夜游</h1><img src="花朵 图.png" alt="昙花">',
            "main { background-image: url('花朵 图.png'); }",
        )
        content = build_html(self.source, self.size)
        self.assertEqual(content.count("data:image/png;base64,"), 2)
        self.assertIn("入夜见花 &amp; 夜游", content)
        self.assertNotIn("花朵 图.png", content)
        self.source.write_text(content, encoding="utf-8")
        again = build_html(self.source, parse_size("1080x1080"))
        self.assertEqual(again.count('id="yf-image-editor"'), 1)
        self.assertIn("--yf-height:1080px", again)
        self.assertNotIn("--yf-height:1350px", again)

    def test_keeps_project_assets_local(self):
        for invalid in ("https://example.org/flower.png", "../flower.png", "file:///C:/flower.png"):
            with self.subTest(invalid=invalid):
                self.draft(f'<img alt="" src="{invalid}">')
                with self.assertRaises(ValueError):
                    build_html(self.source, self.size)

    def test_disallows_arbitrary_scripts_and_remote_css(self):
        self.draft("<script>console.log(1)</script>")
        with self.assertRaises(ValueError):
            build_html(self.source, self.size)
        self.draft("<h1>夜游</h1>", '@import "https://example.org/extra.css";')
        with self.assertRaises(ValueError):
            build_html(self.source, self.size)

    def test_psd_preserves_chinese_names_and_the_composed_image(self):
        try:
            import playwright.sync_api
            from PIL import Image, ImageChops
            from psd_tools import PSDImage
        except ImportError:
            self.skipTest("需要可运行的 Playwright 和 psd-tools")

        self.draft(
            '<h1 data-yf-edit="标题" data-yf-layer="文字">入夜</h1>'
            '<div class="hero" data-yf-layer="主视觉"></div>',
            "main {background:#122720;position:relative}"
            "h1 {position:absolute;left:18px;top:14px;margin:0;color:#fff;font:38px sans-serif}"
            ".hero {position:absolute;left:110px;top:65px;width:90px;height:70px;background:#bf845f}",
        )
        size = parse_size("280x210")
        output = render(build_html(self.source, size), size, ("png", "psd"))
        psd = PSDImage.open(BytesIO(output["psd"]))
        self.assertEqual(psd.size, (280, 210))
        self.assertEqual([layer.name for layer in psd], ["背景", "文字", "主视觉"])
        self.assertLess(psd[1].width, psd.width)
        with Image.open(BytesIO(output["png"])) as reference:
            difference = ImageChops.difference(reference.convert("RGB"), psd.composite(force=True).convert("RGB"))
        self.assertLessEqual(max(high for _, high in difference.getextrema()), 2)

    def test_batch_exports_each_size_and_matches_single_render(self):
        from PIL import Image

        self.draft('<h1 data-yf-edit="title">海报</h1>')
        out = self.project / "batch"
        result = subprocess.run([sys.executable, str(SKILL / "scripts/poster.py"), str(self.source),
                                 "--sizes", "280x210,300x260", "--formats", "html,png",
                                 "--out-dir", str(out)], capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        for label in ("280x210", "300x260"):
            size = parse_size(label)
            html = build_html(self.source, size)
            self.assertEqual((out / f"poster-{label}.html").read_text(encoding="utf-8"), html)
            with Image.open(out / f"poster-{label}.png") as image:
                with Image.open(BytesIO(render(html, size, ("png",))["png"])) as single:
                    self.assertEqual(image.tobytes(), single.tobytes())


if __name__ == "__main__":
    unittest.main()
