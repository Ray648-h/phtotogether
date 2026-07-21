from io import BytesIO

from PIL import Image

from app.utils.hash import sha256_hex


_MIME_MAP = {"JPEG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp"}


def extract_metadata_from_bytes(data: bytes) -> dict:
    with Image.open(BytesIO(data)) as img:
        width = img.width
        height = img.height
        fmt = (img.format or "").upper()

    return {
        "width": width,
        "height": height,
        "mime": _MIME_MAP.get(fmt, "application/octet-stream"),
        "size_bytes": len(data),
        "sha256": sha256_hex(data),
        "format": fmt,
    }


def generate_preview_bytes(
    data: bytes,
    max_width: int = 800,
    max_height: int = 800,
) -> bytes:
    with Image.open(BytesIO(data)) as img:
        if img.mode == "RGBA":
            bg = Image.new("RGB", img.size, (255, 255, 255))
            bg.paste(img, mask=img.split()[3])
            img = bg
        elif img.mode != "RGB":
            img = img.convert("RGB")

        img.thumbnail((max_width, max_height), Image.LANCZOS)
        buf = BytesIO()
        img.save(buf, format="JPEG", quality=85)
        return buf.getvalue()
