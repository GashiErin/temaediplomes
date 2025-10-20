from __future__ import annotations

from pathlib import Path
from typing import Optional, Tuple

import cv2
import numpy as np

from .config import PROCESSED_DIR, DEFAULT_SAVE_FORMAT
from .utils import ensure_extension


def load_image_from_bytes(data: bytes) -> np.ndarray:
    arr = np.frombuffer(data, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_UNCHANGED)
    if img is None:
        raise ValueError("Failed to decode image bytes")
    return img


def load_image_from_path(path: str) -> np.ndarray:
    img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if img is None:
        raise FileNotFoundError(f"Image not found or unreadable: {path}")
    return img


def save_image(img: np.ndarray, filename: str, *, format: Optional[str] = None) -> str:
    fmt = (format or DEFAULT_SAVE_FORMAT).lower()
    out_name = ensure_extension(Path(filename).name, fmt)
    out_path = PROCESSED_DIR / out_name
    success = cv2.imwrite(str(out_path), img)
    if not success:
        raise ValueError("Failed to save image with OpenCV")
    return str(out_path)


def resize(img: np.ndarray, size: Tuple[int, int]) -> np.ndarray:
    width, height = size
    return cv2.resize(img, (width, height), interpolation=cv2.INTER_LANCZOS4)


def rotate(img: np.ndarray, angle_deg: float) -> np.ndarray:
    (h, w) = img.shape[:2]
    center = (w // 2, h // 2)
    mat = cv2.getRotationMatrix2D(center, angle_deg, 1.0)
    cos = np.abs(mat[0, 0])
    sin = np.abs(mat[0, 1])
    nW = int((h * sin) + (w * cos))
    nH = int((h * cos) + (w * sin))
    mat[0, 2] += (nW / 2) - center[0]
    mat[1, 2] += (nH / 2) - center[1]
    return cv2.warpAffine(img, mat, (nW, nH))


def convert_format(img: np.ndarray, fmt: str) -> np.ndarray:
    # For OpenCV, format conversion is applied on save. No-op here.
    return img


def blur(img: np.ndarray, ksize: int = 5) -> np.ndarray:
    k = max(3, ksize | 1)
    return cv2.GaussianBlur(img, (k, k), 0)


def sharpen(img: np.ndarray) -> np.ndarray:
    kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
    return cv2.filter2D(img, -1, kernel)


def grayscale(img: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)


def edge_detection(img: np.ndarray) -> np.ndarray:
    gray = img
    if len(img.shape) == 3 and img.shape[2] >= 3:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return cv2.Canny(gray, 100, 200)


