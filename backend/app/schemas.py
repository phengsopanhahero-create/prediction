"""API response shapes. Mirrors the frontend's services/types.py contract."""
from __future__ import annotations

from pydantic import BaseModel


class Category(BaseModel):
    key: str
    label: str
    singular: str
    code: str
    description: str = ""
    cover_product_id: str | None = None
    product_count: int | None = None


class Product(BaseModel):
    id: str
    name: str
    category: str
    color: str = ""
    material: str = ""
    price: float = 0
    image_url: str | None = None
    tags: list[str] = []


class SimilarProduct(BaseModel):
    product: Product
    score: float
    rank: int


class Box(BaseModel):
    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float


class DetectionResponse(BaseModel):
    width: int
    height: int
    detections: list[Box]
    elapsed_ms: float


class ProductPage(BaseModel):
    items: list[Product]
    total: int
    limit: int
    offset: int
