# 构建与导出

## 准备源稿

在项目里维护 `poster.html` 和 `assets/`。可从 [starter.html](../assets/starter.html) 起步，再按设计重写排版。源稿采用完整的 UTF-8 HTML、内联 CSS 和本地相对素材路径。把唯一的海报根元素标为 `data-yf-poster`。将需要浏览器改字的纯文本元素标为 `data-yf-edit="字段名"`。设计稿链接可用普通超链接，图片和字体随项目保存。自行编写可核对的版面，已有外部页面可当作参考图。

输出 HTML 内嵌本地图片和字体，在桌面浏览器打开后可以点「改文字」并点选字段。点「保存改稿 HTML」会下载独立源稿。把下载的 HTML 用作下一次导出的输入。字重与文字换行受浏览器和字体影响，跨设备要复核。

## 命令示例

Windows 可以把 `python` 换为虚拟环境的 `Scripts/python.exe`，`<技能目录>` 指当前已加载的 `SKILL.md` 所在位置。只生成 HTML 时可以直接编译，出图先做自检。

```powershell
python -X utf8 "<技能目录>/scripts/poster.py" --doctor
python -X utf8 "<技能目录>/scripts/poster.py" "poster.html" --size 1080x1350 --formats html,png,jpg
python -X utf8 "<技能目录>/scripts/poster.py" "poster.html" --size 1080x1080 --formats html,png,psd
python -X utf8 "<技能目录>/scripts/poster.py" "poster.html" --size 210x297mm --formats pdf
python -X utf8 "<技能目录>/scripts/poster.py" "poster.html" --sizes 1080x1350,1080x1080 --formats html,png
```

PNG、JPG 与 PSD 使用像素尺寸，PDF 可用毫米指定页面。输出到源稿旁的 `dist/`，使用 `--out-dir` 可指定目录。文件按尺寸命名。需要留旧版时指定新目录再重编译。画布尺寸由脚本管理，CSS 用相对排版适应画幅。同一份响应式源稿用逗号分隔的 --sizes 复用 Chromium 进程，每个尺寸独立验收和写入。需要分别设计的尺寸采用各自源稿。浏览器导出 PDF 使用屏幕版式和背景，印厂要求的出血、CMYK、专色或 PDF/X 另按其要求处理。

## 分层 PSD

需要独立移动的对象或组放在画布的直接子元素，用 `data-yf-layer="主标题"` 取名。背景可放画布自身，照片、标题、活动信息和标识各自单独放置。导出时从同一个视口逐层捕获，检查重新叠合结果。混合模式、跨层遮罩和叠在其他内容之上的根元素伪元素可能改变层叠效果，遇到叠合差异时把依赖彼此的元素组成同一图层再测。

PSD 中各层为独立像素图层，可分别移动、隐藏和调整透明度。需要改文字内容时打开 HTML，保存改稿后重新导出 PSD。两种文件一起交付，便于继续改图和改字。导出和读取用 [psd-tools](https://github.com/psd-tools/psd-tools)，图片与 PDF 由 [Playwright](https://playwright.dev/python/docs/screenshots) 渲染。

## 机器验收

导出加 --json 会输出产物路径、尺寸、问题定位和 PSD 图层信息。可加 --report verify/poster.json 保存完整证据。摘要最多列 20 个问题，truncated 给出剩余数。输出码为 1 时查看问题，成功导出的早期尺寸仍在产物清单中。

PSD 优先截取能确定边界的图层。阴影、滤镜、伪元素和其他可能跨边界绘制的图层走整幅截图。局部结果在叠合差异超过更严格的局部门槛时自动回退旧流程。遇到复杂合成可用 --full-psd-capture 做逐层对照。保留原有叠合门槛与记录回读，合成预览复用已经验证过的像素。

### broken-image

按字段或替代文字找图片，核对相对路径、格式与图片是否损坏。

### text-outside

用报告的 bbox 定位文字。检查画布定位、字体回退、换行和容器裁切。

### hidden-text

核对相应 data-yf-edit 的可见文本与所在容器显示状态。

### canvas-size

核对目标宽高和画布节点的 CSS。打印用毫米尺寸，PSD 用像素尺寸。

### export-error

先看报告的具体信息。核对输入、输出目录权限、浏览器及 PSD 依赖。叠合差异较大时把依赖彼此的视觉归到同一层。
