# 工作台安装与交付

从 [GitHub Releases](https://github.com/huaian1124/yf-image/releases/latest) 下载 `yf-image.zip`。解压或复制时保留完整 `yf-image` 技能目录。工作台会先读取 `SKILL.md`，再按需读取脚本和参考文件。

| 工作台 | 安装和使用 |
| --- | --- |
| Codex | 项目目录可放在 `.agents/skills/yf-image/`。用户级可放在 `~/.codex/skills/yf-image/`。新会话可说「用 `$yf-image` 做一张活动海报」。 |
| DeepSeek Harness | 把完整目录放到选定工作区的 `.dsh/skills/yf-image/` 或 `.agents/skills/yf-image/`，也可放在 `~/.dsh/skills/yf-image/`。在新会话用 `skill` 加载 `yf-image`。成品在会话工作区内时，如有 `present` 工具可用它登记。 |
| WorkBuddy 桌面版 | 从「技能 → 添加技能 → 上传技能」导入 ZIP，或放在 `~/.workbuddy/skills/yf-image/`。本地任务选择技能，成品存到当前工作空间，从文件链接或产物区打开。 |
| Antigravity | 解压 `yf-image-Antigravity.zip`，让 `.agents/skills/yf-image/SKILL.md` 位于打开的项目内。App 或 CLI 可用 `/yf-image`。 |
| 豆包工作电脑版 | 在技能页上传 `yf-image-Doubao.zip`，在任务中选择 `yf-image`。 |

## Antigravity

把 `yf-image-Antigravity.zip` 解压到 Antigravity 打开的项目根目录。在所有项目中使用时，从通用 ZIP 取出完整 `yf-image` 文件夹，放入 `~/.gemini/config/skills/`。两种作用域按实际使用选其一。App 可在新会话输入 `/yf-image`，CLI 也支持先 `/skills reload`。 [Google Antigravity 技能文档](https://antigravity.google/docs/skills)

从当前项目终端运行对应模式。需要出海报图、毫米 PDF 或海报 PSD 时用 `poster`，PNG/JPG 已有蒙版的分层用 `psd`。带字海报用工作台当前有权限调用的生图能力准备无字视觉，文字用本地 HTML 排版。交付 `dist/` 里的实际文件和用于复编的 HTML 源稿。

## 豆包工作

在电脑版的「插件·技能·伙伴」里进入「技能 → 添加 → 上传技能」，上传 `yf-image-Doubao.zip`。ZIP 根目录有 `SKILL.md`，并同时提供脚本、参考和编辑器模板。选用技能时同时提交图片或海报文案、画布尺寸及所需格式。 [豆包工作技能帮助](https://www.doubao.com/work/docs/zh-cn/articles/081010973544) · [豆包开放平台打包说明](https://open.doubao.com/document/doubao-developer-guide/skill-integration-guide)

优先选能运行 Python 并读写素材目录的本地任务。先定位实际技能目录，再在当前工作区安装所需模式。已有透明 PNG 或现成蒙版可直接走位图分层，只有自动抠图才需要本地模型。云端任务需要分别准备能读到的素材和依赖。交 PSD 前确认文件存在、可回读，并检查图层名称、透明度和叠合外观。

## 一次初始化

在能够调用本机终端的任务中，从已安装的技能目录运行以下命令。

```sh
python -X utf8 "<技能目录>/scripts/setup_runtime.py" "<项目目录>"
```

| 任务 | 初始化选项 | 安装内容 |
| --- | --- | --- |
| 从海报 HTML 导出图片、PDF 和 PSD | `--mode poster` | Chromium、渲染和 PSD 依赖。 |
| 有透明 PNG、已确认的蒙版或分层方案 | `--mode psd` | PSD 与必要的背景修补依赖。 |
| 对普通照片用模型自动抠图 | `--mode cutout` | PSD、背景修补及约 224 MB 的 BiRefNet Lite 模型。 |
| 完整环境 | `--mode all`，也可省略 | 上述全部组件。 |

请在自己创建或已验证的项目里初始化，勿运行他人随项目附带的 .yf-image-runtime。

初始化使用 Python 3.11 或更新版本，以安装支持可编辑蒙版的 PSD 库。首次运行需访问对应依赖源。同一项目中解释器和依赖清单一致时可复用初始化。手工清理浏览器或模型缓存后可加 --refresh 检查并补装。命令在项目内建立 `.yf-image-runtime`，可以追加其他模式复用同一个环境。之后使用命令输出的 Python。Windows 对应 `Scripts/python.exe`，macOS 和 Linux 对应 `bin/python`。只编译离线 HTML 可直接使用标准库。

## 运行环境

使用 Python 3.10 或更新版本。只生成独立 HTML 时，Python 标准库即可运行。出 PNG、JPG、PDF 或 PSD 需要可运行的 Chromium 和 Playwright。Windows 可利用本机 Chrome 或 Edge，也可安装 Playwright Chromium。导出 PSD 再安装 `psd-tools`。

```sh
python -m pip install playwright
python -m playwright install chromium
python -m pip install "psd-tools>=1.27,<2"
```

用任务实际使用的终端运行 `poster.py --doctor`，有 PSD 需求时加 `--formats psd`。若工作台沙箱限制启动浏览器，在被允许的本机终端完成导出。云工作区先分别检查 Python、字体、浏览器与素材路径。生图使用工作台已有能力，已有素材可以直接排版。

已有 PNG/JPG 直接转 PSD 使用独立的 `image_to_psd.py`，只需本地图片及 PSD 库。自动主体抠图和背景修补使用可选依赖，见[位图转分层 PSD](image-to-psd.md)。

[Agent Skills 规范](https://agentskills.io/specification) · [Harness 技能发现](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/skills) · [WorkBuddy 技能导入](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)
