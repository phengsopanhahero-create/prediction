from __future__ import annotations

import io
import time

from fastapi import APIRouter, File, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError

from app.config import get_settings
from app.schemas import DetectionResponse
from app.services import detector

router = APIRouter(tags=["detection"])


@router.post("/detect", response_model=DetectionResponse)
async def detect_items(file: UploadFile = File(...)):
    """Locate fashion items in an uploaded JPG/PNG with the YOLO model."""
    s = get_settings()
    data = await file.read()
    if len(data) > s.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, f"File larger than {s.max_upload_mb} MB")
    try:
        image = Image.open(io.BytesIO(data)).convert("RGB")
    except (UnidentifiedImageError, OSError) as exc:
        raise HTTPException(400, "Not a valid image") from exc

    started = time.perf_counter()
    try:
        boxes = detector.detect(image)
    except FileNotFoundError as exc:
        raise HTTPException(503, str(exc)) from exc
    return DetectionResponse(
        width=image.width, height=image.height, detections=boxes,
        elapsed_ms=(time.perf_counter() - started) * 1000,
    )
