import json
from dataclasses import dataclass, field
from io import BytesIO
from typing import Sequence

from PIL import Image, ImageDraw, ImageFont

from app.domain.storage import StorageBackend


@dataclass
class RenderResult:
    width: int
    height: int
    output_format: str
    output_size_bytes: int
    operation_count: int
    encoding_count: int = 1
    warnings: list[str] = field(default_factory=list)


class RenderEngine:
    def __init__(self, storage: StorageBackend) -> None:
        self._storage = storage

    def render(
        self,
        original_data: bytes,
        operations: Sequence[dict],
        output_format: str = "PNG",
        *,
        jpeg_quality: int = 92,
    ) -> tuple[bytes, RenderResult]:
        img = Image.open(BytesIO(original_data)).convert("RGBA")
        w, h = img.size
        warnings: list[str] = []

        for op in operations:
            op_type = op["type"]
            if op_type == "text":
                img = self._render_text(img, op, w, h)
            elif op_type == "sticker":
                img = self._render_sticker(img, op, w, h)
            elif op_type == "stroke":
                img = self._render_stroke(img, op, w, h)
            elif op_type == "crop":
                left = int(op.get("crop_left_ratio", 0.0) * w)
                top = int(op.get("crop_top_ratio", 0.0) * h)
                right = int(op.get("crop_right_ratio", 1.0) * w)
                bottom = int(op.get("crop_bottom_ratio", 1.0) * h)
                img = img.crop((left, top, right, bottom))
                w, h = img.size
            elif op_type == "rotate":
                img = self._render_rotate(img, op)
                w, h = img.size

        output = Image.new("RGB", (w, h), (255, 255, 255))
        output.paste(img, (0, 0), img)

        buf = BytesIO()
        save_kwargs = {}
        if output_format.upper() == "JPEG":
            save_kwargs["quality"] = jpeg_quality
        elif output_format.upper() == "WEBP":
            save_kwargs["lossless"] = True
        output.save(buf, format=output_format, **save_kwargs)
        output_bytes = buf.getvalue()

        return output_bytes, RenderResult(
            width=w,
            height=h,
            output_format=output_format,
            output_size_bytes=len(output_bytes),
            operation_count=len(operations),
            encoding_count=1,
            warnings=warnings,
        )

    def _render_text(self, img: Image.Image, op: dict, w: int, h: int) -> Image.Image:
        x = int(op["x"] * w)
        y = int(op["y"] * h)
        font_size = int(op.get("font_size_ratio", 0.04) * h)
        color = op.get("color", "#000000")
        rotation = op.get("rotation", 0)
        text = op["text"]

        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except OSError:
            font = ImageFont.load_default()

        bbox = font.getbbox(text)
        text_w = max(1, bbox[2] - bbox[0])
        text_h = max(1, bbox[3] - bbox[1])
        text_layer = Image.new("RGBA", (text_w, text_h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(text_layer)
        draw.text((-bbox[0], -bbox[1]), text, fill=color, font=font)

        if rotation != 0:
            text_layer = text_layer.rotate(rotation, expand=True, resample=Image.BICUBIC)

        overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        paste_x = max(0, min(img.width - text_layer.width, x))
        paste_y = max(0, min(img.height - text_layer.height, y))
        overlay.paste(text_layer, (paste_x, paste_y), text_layer)
        return Image.alpha_composite(img, overlay)

    def _render_sticker(self, img: Image.Image, op: dict, w: int, h: int) -> Image.Image:
        sticker_data = self._storage.load(op["asset_key"])
        sticker = Image.open(BytesIO(sticker_data)).convert("RGBA")

        target_w = int(op.get("width_ratio", 0.1) * w)
        scale = target_w / sticker.width
        target_h = int(sticker.height * scale)
        sticker = sticker.resize((target_w, target_h), Image.LANCZOS)

        x = int(op["x"] * w)
        y = int(op["y"] * h)

        if op.get("rotation", 0) != 0:
            sticker = sticker.rotate(op["rotation"], expand=True)

        img.paste(sticker, (x, y), sticker)
        return img

    def _render_stroke(self, img: Image.Image, op: dict, w: int, h: int) -> Image.Image:
        points_data = json.loads(self._storage.load(op["points_asset_key"]).decode())

        overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        width_px = max(1, int(op.get("width_ratio", 0.005) * w))
        color = op.get("color", "#FF0000")

        pts = [(p["x"] * w, p["y"] * h) for p in points_data["points"]]
        if len(pts) >= 2:
            draw.line(pts, fill=color, width=width_px, joint="round")

        return Image.alpha_composite(img, overlay)

    def _render_rotate(self, img: Image.Image, op: dict) -> Image.Image:
        angle = op.get("angle", 0)
        return img.rotate(angle, expand=True, resample=Image.BICUBIC)
