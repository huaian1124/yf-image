---
name: yf-image
description: 制作、翻新和改字活动海报、产品宣传图、招募图、社媒封面和学术海报。默认支持 7 套非 Tailwind 策展色板、参考图视觉 DNA 抽色、出版级光学排版与同心圆角、2K/4K 超清 PNG/JPG/PDF 与分层 PSD、反 AI 味与实测像素 WCAG 门禁，以及已有 PNG/JPG 的主体抠图、语义分层和可编辑蒙版。
license: MIT
metadata:
  version: "2.0.0"
---

# yf-image v2.0.0

- 已有 PNG/JPG 要抠图、语义分层或保留蒙版，读[位图转 PSD](references/image-to-psd.md)。检查细边、半透明、原文字和中文层名。
- 概念图用工作台生图工具。正式海报、参考图还原、局部改字或需交源稿时，分离主视觉和可编辑文字；有标杆参考图/主图时可用 `scripts/extract_palette.py` 一键抽取零 Tailwind 视觉 DNA 生成 `theme.json`。已有 PSD 且要保留对象时，在副本用原生工具。
- 核对尺寸、文案、评审要求和素材。[视觉与文案](references/design.md)含策展色板、同心圆角、反 AI 味规范、学术海报与多画幅指引。
- 用 [poster.py](references/build.md)导出离线 HTML、PNG/JPG、PDF 或分层 PSD：支持 `--palette`/`--theme`/`--font-style`、`--scale 2`（真 2K 超清图与 PSD）、`--sizes` 批量导出、`--strict-aesthetic`（Tailwind/紫蓝/Emoji/假名/文字墙/低清图/WCAG 对比度门禁），出图后跑 `aesthetic_audit.py` 复核全彩与黑白灰度层次。改稿读取 `poster.html` 与素材。
- [首次初始化](references/install.md)按能力选 `poster`、`psd` 或 `cutout`。HTML 与调色板引擎仅需 Python 标准库。保存源稿、素材和用户要求的成品在项目内。
