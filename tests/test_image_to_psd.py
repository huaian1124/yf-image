from io import BytesIO
from pathlib import Path
import json
import sys
import tempfile
import unittest

from PIL import Image, ImageChops, ImageDraw
from psd_tools import PSDImage
from psd_tools.constants import Tag

SCRIPTS = Path(__file__).resolve().parents[1] / "yf-image" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from image_to_psd import convert_image


class ImageToPsdTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def plan(self, layers):
        path = self.root / "分层.json"
        path.write_text(json.dumps(layers, ensure_ascii=False), encoding="utf-8")
        return path

    def test_transparent_png_preserves_holes_and_soft_edges(self):
        source = self.root / "透明素材.png"
        original = Image.new("RGBA", (100, 80))
        draw = ImageDraw.Draw(original)
        draw.ellipse((16, 10, 81, 69), fill=(150, 50, 90, 255))
        draw.ellipse((36, 25, 60, 51), fill=(0, 0, 0, 0))
        original.putpixel((15, 40), (150, 50, 90, 73))
        original.save(source)
        psd = PSDImage.open(BytesIO(convert_image(source)))
        self.assertEqual(psd.size, original.size)
        self.assertEqual([layer.name for layer in psd], ["原图备份", "主体"])
        self.assertFalse(psd[0].visible)
        composed = psd.composite(force=True).convert("RGBA")
        self.assertEqual(composed.getpixel((15, 40)), (150, 50, 90, 73))
        self.assertEqual(composed.getpixel((42, 37))[3], 0)
        self.assertTrue(psd[1].tagged_blocks.get_data(Tag.UNICODE_LAYER_NAME))

    def test_transparent_composite_preview_retains_alpha_with_or_without_mask(self):
        source = self.root / "透明预览.png"
        original = Image.new("RGBA", (30, 20), (150, 50, 90, 0))
        original.putpixel((9, 7), (150, 50, 90, 73))
        original.putpixel((15, 12), (35, 20, 105, 255))
        original.save(source)

        for editable_masks in (False, True):
            with self.subTest(editable_masks=editable_masks):
                result = PSDImage.open(BytesIO(convert_image(source, editable_masks=editable_masks)))
                preview = result.composite()
                self.assertEqual(preview.mode, "RGBA")
                self.assertEqual(preview.getchannel("A").tobytes(), original.getchannel("A").tobytes())
                self.assertEqual(preview.getpixel((15, 12)), original.getpixel((15, 12)))

    def test_named_rectangles_and_ink_keep_original_jpeg_appearance(self):
        source = self.root / "宣传海报.jpg"
        original = Image.new("RGB", (160, 116), "#172a24")
        draw = ImageDraw.Draw(original)
        draw.rectangle((20, 53, 140, 105), fill="#abc25a")
        draw.rectangle((36, 15, 54, 32), fill="#fdf5df")
        draw.rectangle((63, 15, 72, 32), fill="#fdf5df")
        original.save(source, quality=98, subsampling=0)
        plan = self.plan([
            {"name": "主视觉", "box": [20, 53, 141, 106], "background": "#172a24"},
            {"name": "标题𠮷", "box": [28, 8, 82, 43], "background": "#172a24", "ink": "#fdf5df"},
        ])
        psd = PSDImage.open(BytesIO(convert_image(source, plan=plan)))
        self.assertEqual([layer.name for layer in psd], ["原图备份", "背景", "主视觉", "标题𠮷"])
        self.assertEqual(psd[-1].tagged_blocks.get_data(Tag.UNICODE_LAYER_NAME), "标题𠮷")
        with Image.open(source) as decoded:
            diff = ImageChops.difference(decoded.convert("RGB"), psd.composite(force=True).convert("RGB"))
        self.assertLessEqual(max(high for _, high in diff.getextrema()), 2)
        self.assertLess(psd[-1].width, 54)

    def test_empty_and_misaligned_masks_are_rejected(self):
        source = self.root / "原图.png"
        Image.new("RGB", (80, 50), "red").save(source)
        for size in ((80, 50), (78, 50)):
            with self.subTest(size=size):
                mask = self.root / "遮罩.png"
                Image.new("L", size).save(mask)
                with self.assertRaises(ValueError):
                    convert_image(source, mask_path=mask)

    def test_editable_mask_preserves_position_soft_edges_and_composite(self):
        source = self.root / "带软边的标识.png"
        alpha = Image.new("L", (64, 48))
        ImageDraw.Draw(alpha).rectangle((22, 17, 37, 29), fill=255)
        alpha.putpixel((21, 20), 96)
        mask = self.root / "标识蒙版.png"
        alpha.save(mask)
        foreground = Image.new("RGBA", alpha.size, (190, 88, 60))
        foreground.putalpha(alpha)
        original = Image.alpha_composite(Image.new("RGBA", alpha.size, "black"), foreground)
        original.save(source)
        plan = self.plan([
            {"name": "标识", "box": [12, 8, 52, 38], "mask": mask.name, "background": "#000000"},
        ])

        psd = PSDImage.open(BytesIO(convert_image(source, plan=plan, editable_masks=True)))
        layer = psd[-1]
        self.assertEqual(layer.name, "标识")
        self.assertTrue(layer.has_mask())
        self.assertEqual(layer.mask.bbox, (12, 8, 52, 38))
        self.assertEqual(layer.mask.topil().getpixel((9, 12)), 96)
        composed = psd.composite(force=True).convert("RGB")
        diff = ImageChops.difference(original.convert("RGB"), composed)
        self.assertLessEqual(max(high for _, high in diff.getextrema()), 2)
        layer.mask.disabled = True
        self.assertGreater(psd.composite(force=True).getpixel((21, 20))[0], composed.getpixel((21, 20))[0])


if __name__ == "__main__":
    unittest.main()
