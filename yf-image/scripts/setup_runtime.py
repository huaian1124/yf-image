from __future__ import annotations

import argparse
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
from tempfile import NamedTemporaryFile
import venv


PSD_PACKAGE = "psd-tools>=1.27,<2"
BROWSER_PACKAGE = "playwright>=1.50,<2"
INPAINT_PACKAGE = "opencv-python-headless>=4.8,<6"
MODEL_PACKAGE = "rembg[cpu]==2.0.88"



def install_signature(python: Path, packages: tuple[str, ...], mode: str) -> str:
    runtime = python.parent.parent
    pattern = "Lib/site-packages" if sys.platform == "win32" else "lib/python*/site-packages"
    installed = sorted(path.parent.name for site in runtime.glob(pattern)
                       for path in site.glob("*.dist-info/METADATA") if path.is_file())
    identity = (sys.executable, sys.version_info[:3], mode, packages, repr(os.environ.get("PLAYWRIGHT_BROWSERS_PATH")),
                installed)
    return sha256(repr(identity).encode("utf-8")).hexdigest()


def save_stamp(path: Path, signature: str) -> None:
    staged = None
    try:
        with NamedTemporaryFile(dir=path.parent, mode="w", encoding="ascii", delete=False) as stream:
            staged = Path(stream.name)
            stream.write(signature)
        staged.replace(path)
    finally:
        if staged is not None:
            staged.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="在项目内准备海报渲染、分层 PSD 和本地抠图的运行环境。")
    parser.add_argument("project", type=Path, nargs="?", default=Path.cwd(), help="海报项目目录")
    parser.add_argument("--mode", choices=("all", "poster", "psd", "cutout"), default="all",
                        help="poster 海报渲染，psd 已有蒙版分层，cutout 自动抠图，all 全部能力")
    parser.add_argument("--refresh", action="store_true", help="重新检查并安装当前模式的依赖")
    args = parser.parse_args()
    browser = args.mode in ("all", "poster")
    model = args.mode in ("all", "cutout")
    if sys.version_info < (3, 11):
        parser.error("初始化需要 Python 3.11 或更新版本。")
    project = args.project.resolve()
    runtime = (project / ".yf-image-runtime").resolve()
    if not runtime.is_relative_to(project):
        parser.error("运行环境须留在当前项目内。")
    python = runtime / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    cache = runtime / "models"
    packages = [PSD_PACKAGE]
    if browser:
        packages.append(BROWSER_PACKAGE)
    if args.mode != "poster":
        packages.append(INPAINT_PACKAGE)
    if model:
        packages.append(MODEL_PACKAGE)
    packages = tuple(packages)
    stamp = runtime / ".stamp"
    model_path = cache / "models/birefnet-general-lite/birefnet-general-lite.onnx"
    try:
        runtime.mkdir(parents=True, exist_ok=True)
        cached = (not args.refresh and python.is_file() and stamp.is_file()
                  and (not model or model_path.is_file())
                  and stamp.read_bytes() == install_signature(python, packages, args.mode).encode("ascii"))
        if not cached:
            stamp.unlink(missing_ok=True)
            if not python.is_file():
                venv.create(runtime, with_pip=True)
            subprocess.run([str(python), "-m", "pip", "install", "--disable-pip-version-check", *packages], check=True)
            if browser:
                subprocess.run([str(python), "-m", "playwright", "install", "chromium"], check=True)
            if model:
                download_model = (
                    "from rembg.sessions.birefnet_general_lite import BiRefNetSessionGeneralLite; "
                    "print(BiRefNetSessionGeneralLite.download_models())"
                )
                subprocess.run([str(python), "-c", download_model], env={**os.environ, "U2NET_HOME": str(cache)}, check=True)
            save_stamp(stamp, install_signature(python, packages, args.mode))
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"yf-image 初始化失败：{exc}\n")
    print(f"Python：{python}")
    if model:
        print(f"抠图模型缓存：{cache}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
