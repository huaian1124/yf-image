# 工作台安装与交付

从 [GitHub Releases](https://github.com/huaian1124/yf-image/releases/latest) 下载 `yf-image.zip`。解压或复制时保留完整 `yf-image` 技能目录。工作台会先读取 `SKILL.md`，再按需读取脚本和参考文件。

| 工作台 | 安装和使用 |
| --- | --- |
| Codex | 项目目录可放在 `.agents/skills/yf-image/`。用户级可放在 `~/.codex/skills/yf-image/`。新会话可说「用 `$yf-image` 做一张活动海报」。 |
| DeepSeek Harness | 把完整目录放到选定工作区的 `.dsh/skills/yf-image/` 或 `.agents/skills/yf-image/`，也可放在 `~/.dsh/skills/yf-image/`。在新会话用 `skill` 加载 `yf-image`。成品在会话工作区内时，如有 `present` 工具可用它登记。 |
| WorkBuddy 桌面版 | 从「技能 → 添加技能 → 上传技能」导入 ZIP，或放在 `~/.workbuddy/skills/yf-image/`。本地任务选择技能，成品存到当前工作空间，从文件链接或产物区打开。 |

## 一次初始化

在能够调用本机终端的任务中，从已安装的技能目录运行以下命令。全部功能的一次初始化使用 Python 3.11 或更新版本。

```sh
python -X utf8 "<技能目录>/scripts/setup_runtime.py" "<项目目录>"
```

命令在项目内建立 `.yf-image-runtime`，安装本地渲染与 PSD 依赖、Chromium 浏览器，并下载约 224 MB 的 BiRefNet Lite 抠图模型。首次需要网络。之后直接使用命令输出的 Python。Windows 对应 `Scripts/python.exe`，macOS 和 Linux 对应 `bin/python`。模型会随这个环境复用，已有素材的排版与抠图可在本地处理。

## 运行环境

使用 Python 3.10 或更新版本。只生成独立 HTML 时，Python 标准库即可运行。出 PNG、JPG、PDF 或 PSD 需要可运行的 Chromium 和 Playwright。Windows 可利用本机 Chrome 或 Edge，也可安装 Playwright Chromium。导出 PSD 再安装 `psd-tools`。

```sh
python -m pip install playwright
python -m playwright install chromium
python -m pip install "psd-tools>=1.12,<2"
```

用任务实际使用的终端运行 `poster.py --doctor`，有 PSD 需求时加 `--formats psd`。若工作台沙箱限制启动浏览器，在被允许的本机终端完成导出。云工作区先分别检查 Python、字体、浏览器与素材路径。生图使用工作台已有能力，已有素材可以直接排版。

已有 PNG/JPG 直接转 PSD 使用独立的 `image_to_psd.py`，只需本地图片及 PSD 库。自动主体抠图和背景修补使用可选依赖，见[位图转分层 PSD](image-to-psd.md)。

[Agent Skills 规范](https://agentskills.io/specification) · [Harness 技能发现](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/skills) · [WorkBuddy 技能导入](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)
