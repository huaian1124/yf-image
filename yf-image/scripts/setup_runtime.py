from __future__ import annotations

import argparse
import os
from pathlib import Path
import subprocess
import sys
import venv


PACKAGES = (
    "playwright>=1.50,<2", "psd-tools>=1.27,<2", "rembg[cpu]==2.0.88", "opencv-python-headless>=4.8,<6",
)


def main() -> int:
    parser = argparse.ArgumentParser(description="在项目内准备海报渲染、分层 PSD 和本地抠图的运行环境。")
    parser.add_argument("project", type=Path, nargs="?", default=Path.cwd(), help="海报项目目录")
    args = parser.parse_args()
    if sys.version_info < (3, 11):
        parser.error("初始化全部功能需要 Python 3.11 或更新版本。")
    project = args.project.resolve()
    runtime = (project / ".yf-image-runtime").resolve()
    if not runtime.is_relative_to(project):
        parser.error("运行环境须留在当前项目内。")
    python = runtime / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    cache = runtime / "models"
    try:
        if not python.is_file():
            venv.create(runtime, with_pip=True)
        subprocess.run([str(python), "-m", "pip", "install", "--disable-pip-version-check", *PACKAGES], check=True)
        subprocess.run([str(python), "-m", "playwright", "install", "chromium"], check=True)
        download_model = (
            "from rembg.sessions.birefnet_general_lite import BiRefNetSessionGeneralLite; "
            "print(BiRefNetSessionGeneralLite.download_models())"
        )
        subprocess.run([str(python), "-c", download_model], env={**os.environ, "U2NET_HOME": str(cache)}, check=True)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"yf-image 初始化失败：{exc}\n")
    print(f"Python：{python}\n抠图模型缓存：{cache}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
