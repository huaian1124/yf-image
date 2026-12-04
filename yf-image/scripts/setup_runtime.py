from __future__ import annotations

import argparse
import os
from pathlib import Path
import subprocess
import sys
import venv


PSD_PACKAGE = "psd-tools>=1.27,<2"
BROWSER_PACKAGE = "playwright>=1.50,<2"
INPAINT_PACKAGE = "opencv-python-headless>=4.8,<6"
MODEL_PACKAGE = "rembg[cpu]==2.0.88"


def main() -> int:
    parser = argparse.ArgumentParser(description="在项目内准备海报渲染、分层 PSD 和本地抠图的运行环境。")
    parser.add_argument("project", type=Path, nargs="?", default=Path.cwd(), help="海报项目目录")
    parser.add_argument("--mode", choices=("all", "poster", "psd", "cutout"), default="all",
                        help="poster 海报渲染，psd 已有蒙版分层，cutout 自动抠图，all 全部能力")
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
    try:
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
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"yf-image 初始化失败：{exc}\n")
    print(f"Python：{python}")
    if model:
        print(f"抠图模型缓存：{cache}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
