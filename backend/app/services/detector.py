"""YOLO fashion-item detector (model/best.pt, single class 'fashion_item')."""
from __future__ import annotations

import threading
from typing import Any

from PIL import Image

from app.config import get_settings

_lock = threading.Lock()
_model: Any = None


def get_model() -> Any:
    global _model
    if _model is None:
        with _lock:
            if _model is None:
                from ultralytics import YOLO  # heavy import, keep lazy

                path = get_settings().weights_path
                if not path.exists():
                    raise FileNotFoundError(f"Detector weights not found: {path}")
                _model = YOLO(str(path))
    return _model


def detect(image: Image.Image, conf: float | None = None) -> list[dict]:
    s = get_settings()
    result = get_model().predict(image, conf=conf or s.detector_conf, verbose=False)[0]
    boxes = []
    for b in result.boxes:
        x1, y1, x2, y2 = (float(v) for v in b.xyxy[0].tolist())
        boxes.append({"x1": x1, "y1": y1, "x2": x2, "y2": y2, "confidence": float(b.conf[0])})
    boxes.sort(key=lambda d: -d["confidence"])
    return boxes
