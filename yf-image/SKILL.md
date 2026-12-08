---
name: yf-image
description: 制作、翻新和改字活动海报、产品宣传图、招募图、社媒封面和学术海报。支持 AI 生图、离线可编辑 HTML、PNG、JPG、PDF 和分层 PSD，以及已有 PNG/JPG 的主体抠图、语义分层和可编辑蒙版。
license: MIT
metadata:
  version: "1.6.0"
---

# yf-image

- 已有 PNG/JPG 要抠图、语义分层或保留蒙版，读[位图转 PSD](references/image-to-psd.md)。检查细边、半透明、原文字和中文层名。
- 概念图用工作台生图工具。正式海报、参考图还原、局部改字或需交源稿时，分离主视觉和可编辑文字。已有 PSD 且要保留对象时，在副本用原生工具。
- 核对尺寸、文案、评审要求和素材。[视觉与文案](references/design.md)含学术海报、参考图还原和多画幅指引。
- 用 [poster.py](references/build.md)导出离线 HTML、PNG/JPG、PDF 或 PSD。同一响应式源稿可用 --sizes 批量导出，逐个检查裁切、字和二维码。先读 --json 验收摘要，再检查问题区和印刷等关键细节。改稿读取 poster.html 与素材，内嵌图片和字体的 dist HTML 用浏览器预览。
- [首次初始化](references/install.md)按能力选 poster、psd 或 cutout。HTML 仅需 Python 标准库。保存源稿、素材和用户要求的成品在项目内。
