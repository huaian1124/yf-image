# yf-image v2.1.0

制作可改字的活动海报、商品宣传图、社媒封面与学术海报。支持参考图抽色、七套预设、多尺寸 HTML、PNG、JPG、PDF 和分层 PSD。已有 PNG/JPG 可单独抠图、分层并导出可编辑蒙版。

v2.1.0 支持离线改字后保留命令行选定的配色和字体。把浏览器下载的 HTML 交给另一台电脑，改变尺寸也无需携带原始 theme.json。只保存渲染需要的设置，字体文件仍须可用。[改稿和覆盖顺序](yf-image/references/build.md)

v2.0.1 修复源稿、素材与输出重名时的覆盖风险，校验外部主题色，限制离线链接。对比度检查改为临时隐藏字形后采样行内背景，计入文字透明度，使用未舍入的比值判定。只覆盖带 `data-yf-edit` 的文字，复杂背景仍需人工复核。[检查方法与限制](yf-image/references/build.md#low-contrast-text)

**[下载技能安装包](https://github.com/huaian1124/yf-image/releases/latest/download/yf-image.zip)** · [海报制作演示](https://github.com/huaian1124/yf-image/releases/download/v1.0.0/yf-image-demo.zip) · [PNG/JPG 分层与蒙版演示](https://github.com/huaian1124/yf-image/releases/download/v1.6.0/yf-image-psd-demo.zip) · [版本发布说明](https://github.com/huaian1124/yf-image/releases/latest)

![入夜见花示例海报，浅色标题与白色昙花置于深绿色版面](examples/night-bloom.jpg)

《入夜见花》使用虚构活动资料和 AI 生成的花卉主视觉。演示包内有源稿、素材和各格式成品，可以用来试改字和重新导出。

## 可以怎么用

| 任务 | 制作流程 |
| --- | --- |
| 做活动、招募或产品宣传海报 | 从资料核对文案，选择视觉方向，用真实文字排版。 |
| 按截图重做或改一个字段 | 核对原稿，复用可用的素材。已有 HTML 可直接改内容并重新导出。 |
| 把已有 PNG/JPG 转分层 PSD | 自动分离照片主体，保留透明 PNG 的软边与镂空。合成海报可以按视觉、标题、信息和标识指定图层。需要继续修边时可交独立像素蒙版。 |
| 同一宣传主题发布到不同版位 | 复用配色与文案，逐个尺寸调整裁切、文字和信息位置。 |
| 交给同事继续编辑 | 给离线 HTML 改文字，给分层 PSD 做图层调整。 |

## 安装与调用

从 Release 下载 `yf-image.zip`。通过目录安装时保留解压后的整个 `yf-image` 文件夹，确保目标目录中有 `SKILL.md`。WorkBuddy 可直接导入 ZIP。

| 工作台 | 安装方式 | 开始制作 |
| --- | --- | --- |
| Codex | 放进项目的 `.agents/skills/yf-image/`，或用户的 `~/.codex/skills/yf-image/`。 | 新会话说「用 `$yf-image` 根据附件做一张可改字海报」。 |
| DeepSeek Harness | 放进当前工作区的 `.dsh/skills/yf-image/` 或 `.agents/skills/yf-image/`，也可放进 `~/.dsh/skills/yf-image/`。 | 在选定的工作区开新会话，按名称加载 `yf-image`。 |
| WorkBuddy 桌面版 | 在「技能 → 添加技能 → 上传技能」选中 `yf-image.zip`。 | 在「这台电脑」的任务中选择 `yf-image`，用工作空间保存资料和成品。 |
| Antigravity | 将 `yf-image-Antigravity.zip` 解压到项目根目录。 | 在 Antigravity App 或 CLI 选择 `/yf-image`。 |
| 豆包工作电脑版 | 在「插件·技能·伙伴 → 技能 → 添加 → 上传技能」选中 `yf-image-Doubao.zip`。 | 在可运行 Python 的本地任务中选择 `yf-image`。 |

首次使用建议把**用途、尺寸、要保留的文案、交付格式**写在同一条请求里。例如「把附件里的植物园活动资料做成 1080×1350 海报，日期和地点照原文。交可改字 HTML、PNG 和分层 PSD，再做一张 1080×1080 方图。」

全新工作台可用 `python "<技能目录>/scripts/setup_runtime.py" "<项目目录>"` 初始化项目。只做海报渲染、已有蒙版转 PSD 或自动抠图时，可分别加 `--mode poster`、`--mode psd` 或 `--mode cutout`。随后用命令输出的 Python。 [首次使用与依赖](yf-image/references/install.md#一次初始化)

## 交付文件怎么选

| 格式 | 适合的用途 |
| --- | --- |
| HTML | 浏览器离线打开。点「改文字」，编辑标题、日期等已标记字段，再点「保存改稿 HTML」。 |
| PNG / JPG | 用于线上发布、给客户看稿与核对实际像素尺寸。 |
| PDF | 出单页版面，可以用毫米指定尺寸。出血、CMYK、专色和 PDF/X 按印厂要求另行处理。 |
| PSD | 背景、主视觉、文字组和标识可作为独立像素图层移动、隐藏或调整透明度。改文字内容从 HTML 操作，保存后再导出 PSD。 |

## 已有 PNG/JPG 直接转 PSD

把图片交给工作台并说「用 `$yf-image` 转成分层 PSD，保留主体的细边，标题和活动信息分开放。」照片默认用本地模型提取主体。透明 PNG 沿用已有透明度。复杂海报可通过命名区域和蒙版细分，原图上的中文、数字与标识作为像素保留。生成文件包含隐藏的原图备份，导出后会回读叠合和中文层名。

```sh
python -X utf8 "<技能目录>/scripts/image_to_psd.py" "原稿.jpg" --out "原稿-分层.psd" --review-dir "边缘核验"
```

自动抠图需要额外的本地模型依赖。遮罩输入、分层方案与安装命令见[位图转分层 PSD](yf-image/references/image-to-psd.md)。

需要进 Photoshop 继续画蒙版时，在转换命令上加 `--editable-masks`。前景层的透明度存为独立蒙版，像素仍留在选区里。需要这个开关的环境可安装已验证的 `psd-tools>=1.27,<2`。

已有 16 位灰度蒙版可直接导入，软边按灰度比例保留。手头有去字或无主体的对齐底图时，可在分层方案里填 `background_image`。移动或隐藏主体后，遮挡区域便可显示底图的纹理。 [蒙版和底图示例](yf-image/references/image-to-psd.md#按版式精拆)

## 本地导出和复现样例

Python 3.10 或更新版本即可编译独立 HTML。出图片和 PDF 需要 Playwright 与可运行的 Chromium，导出 PSD 再加 `psd-tools`。用现有素材排版和本地导出无需生图服务。需要生成新素材时，使用当前工作台已接入的工具。

```sh
python -m pip install playwright "psd-tools>=1.27,<2"
python -m playwright install chromium
python -X utf8 "<技能目录>/scripts/poster.py" --doctor --formats psd
```

解压演示包，进入其中的 `yf-image-demo` 目录。使用解压后的技能目录里的脚本，输入 `poster.html` 即可重新导出。

```sh
python -X utf8 "<技能目录>/scripts/extract_palette.py" ref.jpg --out theme.json --compact
python -X utf8 "<技能目录>/scripts/poster.py" poster.html --size 1080x1350 --scale 2 --formats html,png,psd --strict-aesthetic --json
python -X utf8 "<技能目录>/scripts/poster.py" poster.html --size a4 --theme theme.json --formats pdf
python -X utf8 "<技能目录>/scripts/aesthetic_audit.py" dist --compact
```

维护者可运行 `python tests/run_all.py` 按依赖智能路由并并发执行全部自动化测试。

默认结果在源稿旁的 `dist/`。留历史版本可加 `--out-dir`。在工作台终端无法启动浏览器时，可先构建 HTML，再用允许启动浏览器的本机终端出图。更完整的排版标记、分层方式和故障处理见[构建与导出](yf-image/references/build.md)与[工作台安装说明](yf-image/references/install.md)。

## 验证范围

- **v2.0.0** 实测跑通 7 套策展色板零 Tailwind 校验、`extract_palette.py` 对《入夜见花》实拍图视觉 DNA 抽色、`poster.py --scale 2` 输出 `2160×2700` 真 2K 海报与 2K 局部截图分层 PSD（叠合通道最大差值 <= 2）、`--strict-aesthetic` 实测像素 WCAG 对比度与反 AI 味拦截、`aesthetic_audit.py` 全彩+黑白灰度对照拼图与 `P99-P01` 分层量化，并通过全量并发自动化测试与独立视觉 QA 审查。
- v1.2.0 在全新 Windows 项目里用新版安装包完成依赖初始化，重新跑通五种海报输出、JPG 自动抠图、PNG 语义分层和透明 PSD 回读。透明样例的内嵌预览和按层重算保留相同 Alpha，蒙版可另存并回读。
- v1.1.0 实测由 JPG 自动提取主体与修补背景，以及从一张 PNG 海报精拆 8 层。PSD 回读验证了原画布、中文层名、隐藏的原图备份及逐层叠合，两份样例的最大通道差值均为 1。透明 PNG 另测了镂空和软边。

- Windows 实测离线改字、保存及重新导出，检查了 1080×1350、1080×1080 和 1080×1920 PNG。
- 演示 PSD 包含 7 个中文命名图层，读回后重叠合，与同尺寸 PNG 的最大通道差值为 1。单页 PDF 可提取中文正文，毫米版回读约为 209.89×297.01 mm。
- DeepSeek Harness 在本地模拟模型与默认工作区权限下完成了技能加载和离线 HTML 构建。WorkBuddy 使用客户端随附工具核验了安装包。
- Photoshop 界面实开、WorkBuddy 登录任务及云电脑仍待验证。

## 许可与依赖

技能代码和文档采用 [MIT 许可](LICENSE)。本地渲染使用 [Playwright](https://github.com/microsoft/playwright)，分层 PSD 使用 [psd-tools](https://github.com/psd-tools/psd-tools)。排版工作流参考 [Poster Maker](https://github.com/dabodamjan/poster-maker) 与 [Any2Poster](https://github.com/Any2Poster/Any2Poster)。

分层蒙版借鉴了 image-to-psd 的角色插画拆分流程，以 Photoshop 像素蒙版保留后续修边空间。 [image-to-psd](https://github.com/link-ding/image-to-psd)
