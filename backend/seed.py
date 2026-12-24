"""Load the demo catalogue (data/mock_products.py) into Supabase.

    cd backend && python seed.py
Embeddings are not seeded: fill products.embedding from the real feature extractor.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.db import get_db  # noqa: E402
from data.mock_products import CATEGORIES, PRODUCTS  # noqa: E402


def main() -> None:
    db = get_db()
    db.table("categories").upsert([
        {"key": c.key, "label": c.label, "singular": c.singular, "code": c.code,
         "description": c.description, "cover_product_id": c.cover_product_id}
        for c in CATEGORIES
    ]).execute()
    db.table("products").upsert([
        {"id": p.id, "name": p.name, "category": p.category, "color": p.color,
         "material": p.material, "price": p.price, "image_url": p.image_url,
         "tags": list(p.tags)}
        for p in PRODUCTS
    ]).execute()
    print(f"Seeded {len(CATEGORIES)} categories, {len(PRODUCTS)} products")


if __name__ == "__main__":
    main()
