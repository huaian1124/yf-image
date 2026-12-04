from io import BytesIO

from PIL import Image, ImageChops
from psd_tools import PSDImage
from psd_tools.constants import Tag


def read_rgba(data: bytes) -> Image.Image:
    with Image.open(BytesIO(data)) as image:
        return image.convert("RGBA")


def add_pixel_layer(psd: PSDImage, pixels: Image.Image, name: str, *,
                    origin: tuple[int, int] = (0, 0), visible: bool = True, trim: bool = True):
    left, top = origin
    if trim and "A" in pixels.getbands():
        bounds = pixels.getchannel("A").getbbox()
        if bounds is None:
            return None
        pixels = pixels.crop(bounds)
        left += bounds[0]
        top += bounds[1]
    # 现代软件读 Unicode 名称，旧软件仍有可读的 ASCII 名称。
    name = name[:255]
    legacy_name = name if name.isascii() and name.isprintable() else f"Layer {len(psd) + 1:02d}"
    layer = psd.create_pixel_layer(pixels, name=legacy_name, left=left, top=top)
    layer.tagged_blocks.set_data(Tag.UNICODE_LAYER_NAME, name)
    layer.visible = visible
    return layer


def encode_psd(psd: PSDImage, *, transparent_preview: Image.Image | None = None) -> bytes:
    output = BytesIO()
    if transparent_preview is None:
        psd.save(output)
    else:
        record = psd._record
        info = record.layer_and_mask_information.layer_info
        # PSD 的负图层计数标记合成预览的 Alpha，RGB 按白底混合后存储。
        info.layer_count = -abs(info.layer_count)
        white = Image.new("RGBA", transparent_preview.size, "white")
        matted = Image.alpha_composite(white, transparent_preview).convert("RGB")
        channels = (*matted.split(), transparent_preview.getchannel("A"))
        record.image_data.set_data([channel.tobytes() for channel in channels], record.header)
        record.write(output)
    return output.getvalue()


def export_layers(page, poster, flattened: bytes | None) -> bytes:
    # 改变可见性保留原排版，再从同一视口提取每个图层。
    layers = poster.evaluate("""root => Array.from(root.children, (layer, index) => ({
        index,
        name: layer.dataset.yfLayer || layer.dataset.yfEdit || '内容 ' + (index + 1),
        z: parseInt(getComputedStyle(layer).zIndex, 10) || 0
    })).sort((a, b) => a.z - b.z || a.index - b.index)""")
    if not layers:
        raise ValueError("分层 PSD 需要把主视觉、文字等元素放在画布的直接子层。")

    snapshot = {"type": "png", "animations": "disabled"}
    reference = read_rgba(flattened or poster.screenshot(**snapshot))
    page.add_style_tag(content="""
        [data-yf-solo-hidden], [data-yf-solo-hidden] * { visibility:hidden !important; }
        html[data-yf-solo], html[data-yf-solo] body,
        html[data-yf-solo] [data-yf-poster] {
            background:transparent !important; border-color:transparent !important; box-shadow:none !important;
        }
        html[data-yf-solo] [data-yf-poster]::before, html[data-yf-solo] [data-yf-poster]::after {
            visibility:hidden !important;
        }
    """)
    solo_script = """(root, index) => {
        document.documentElement.toggleAttribute('data-yf-solo', index >= 0);
        Array.from(root.children).forEach((child, i) => child.toggleAttribute('data-yf-solo-hidden', i !== index));
    }"""
    poster.evaluate(solo_script, -1)
    background = read_rgba(poster.screenshot(**snapshot))
    psd = PSDImage.new(mode="RGB", size=reference.size)
    add_pixel_layer(psd, background.convert("RGB"), "背景")
    composite = background
    for layer in layers:
        poster.evaluate(solo_script, layer["index"])
        pixels = read_rgba(poster.screenshot(**snapshot, omit_background=True))
        if add_pixel_layer(psd, pixels, layer["name"]) is not None:
            composite = Image.alpha_composite(composite, pixels)

    if len(psd) < 2:
        raise ValueError("未捕获可用内容图层，请检查画布子元素是否可见。")
    diff = ImageChops.difference(reference.convert("RGB"), composite.convert("RGB"))
    red, green, blue = diff.split()
    extreme = ImageChops.lighter(red, ImageChops.lighter(green, blue))
    large_diff = sum(extreme.histogram()[13:])
    if large_diff > reference.width * reference.height * 0.003:
        raise ValueError("PSD 图层叠合与预览偏差过大。请将有混合模式或跨层遮罩的内容归到同一层。")
    return encode_psd(psd)
