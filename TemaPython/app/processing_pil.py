from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Optional, Tuple

from PIL import Image, ImageFilter

from .config import PROCESSED_DIR, DEFAULT_SAVE_FORMAT
from .utils import ensure_extension


def load_image_from_bytes(data: bytes) -> Image.Image:
    return Image.open(BytesIO(data)).convert("RGBA")


def load_image_from_path(path: str) -> Image.Image:
    return Image.open(path).convert("RGBA")


def save_image(img: Image.Image, filename: str, *, format: Optional[str] = None) -> str:
    fmt = (format or DEFAULT_SAVE_FORMAT).upper()
    out_name = ensure_extension(Path(filename).name, fmt.lower())
    out_path = PROCESSED_DIR / out_name
    img.save(out_path, format=fmt)
    return str(out_path)


def resize(img: Image.Image, size: Tuple[int, int]) -> Image.Image:
    return img.resize(size, Image.Resampling.LANCZOS)


def rotate(img: Image.Image, angle_deg: float) -> Image.Image:
    return img.rotate(angle_deg, expand=True)


def convert_format(img: Image.Image, fmt: str) -> Image.Image:
    # Conversion materializes on save; here we can ensure mode compatibility
    if fmt.upper() in {"JPEG", "JPG"} and img.mode == "RGBA":
        return img.convert("RGB")
    return img


def blur(img: Image.Image, radius: float = 2.0) -> Image.Image:
    return img.filter(ImageFilter.GaussianBlur(radius))


def sharpen(img: Image.Image) -> Image.Image:
    return img.filter(ImageFilter.SHARPEN)


def grayscale(img: Image.Image) -> Image.Image:
    return img.convert("L").convert("RGBA")


def edge_detection(img: Image.Image) -> Image.Image:
    return img.filter(ImageFilter.FIND_EDGES)


