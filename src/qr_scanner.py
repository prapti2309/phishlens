"""Safe QR code image validation and decoding for PhishLens."""

import io
from typing import List

import cv2
import numpy as np
from PIL import Image

MAX_QR_BYTES = 5 * 1024 * 1024  # 5 MB
MAX_QR_DIM = 4096


def decode_qr_bytes(raw_bytes: bytes) -> List[str]:
    """Validate image bytes and extract any QR code payloads.

    Supports PNG, JPG, JPEG, WEBP. Never opens decoded URLs.
    """
    if not raw_bytes:
        raise ValueError("Empty image file.")
    if len(raw_bytes) > MAX_QR_BYTES:
        raise ValueError(f"Image exceeds maximum size of {MAX_QR_BYTES // (1024 * 1024)} MB.")

    try:
        with Image.open(io.BytesIO(raw_bytes)) as img:
            if img.format not in {"PNG", "JPEG", "WEBP"}:
                raise ValueError(f"Unsupported image format: {img.format}")
            w, h = img.size
            if w > MAX_QR_DIM or h > MAX_QR_DIM:
                raise ValueError(f"Image dimensions ({w}x{h}) exceed {MAX_QR_DIM}x{MAX_QR_DIM}.")
            rgb = img.convert("RGB")
            arr = np.array(rgb)
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(f"Invalid or corrupted image file: {exc}") from exc

    bgr = cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)
    detector = cv2.QRCodeDetector()
    ok, decoded_info, _, _ = detector.detectAndDecodeMulti(bgr)
    if ok and decoded_info:
        payloads = [p.strip() for p in decoded_info if p and p.strip()]
        if payloads:
            return payloads

    single, _, _ = detector.detectAndDecode(bgr)
    if single and single.strip():
        return [single.strip()]
    return []
