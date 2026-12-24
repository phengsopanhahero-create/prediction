from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from supabase import Client

from app.db import get_db
from app.schemas import Category, Product, ProductPage, SimilarProduct

router = APIRouter(tags=["catalog"])

PRODUCT_COLS = "id,name,category,color,material,price,image_url,tags"


@router.get("/categories", response_model=list[Category])
def list_categories(db: Client = Depends(get_db)):
    cats = db.table("categories").select("*").order("label").execute().data
    counts = db.table("products").select("category").execute().data
    tally: dict[str, int] = {}
    for row in counts:
        tally[row["category"]] = tally.get(row["category"], 0) + 1
    return [Category(**c, product_count=tally.get(c["key"], 0)) for c in cats]


@router.get("/products", response_model=ProductPage)
def list_products(
    category: str | None = None,
    q: str | None = Query(None, description="Search name, colour, material, id"),
    sort: str = Query("name", pattern="^(name|price_asc|price_desc)$"),
    limit: int = Query(24, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Client = Depends(get_db),
):
    query = db.table("products").select(PRODUCT_COLS, count="exact")
    if category:
        query = query.eq("category", category)
    if q:
        term = q.replace(",", " ").replace("(", " ").replace(")", " ").strip()
        query = query.or_(
            f"name.ilike.%{term}%,color.ilike.%{term}%,material.ilike.%{term}%,id.ilike.%{term}%"
        )
    col, desc = {"name": ("name", False), "price_asc": ("price", False), "price_desc": ("price", True)}[sort]
    res = query.order(col, desc=desc).range(offset, offset + limit - 1).execute()
    return ProductPage(items=res.data, total=res.count or 0, limit=limit, offset=offset)


@router.get("/products/{product_id}", response_model=Product)
def get_product(product_id: str, db: Client = Depends(get_db)):
    rows = db.table("products").select(PRODUCT_COLS).eq("id", product_id).limit(1).execute().data
    if not rows:
        raise HTTPException(404, f"Product {product_id} not found")
    return rows[0]


@router.get("/products/{product_id}/similar", response_model=list[SimilarProduct])
def similar_products(product_id: str, k: int = Query(5, ge=1, le=50), db: Client = Depends(get_db)):
    """Cosine k-NN over stored embeddings (pgvector, see supabase/schema.sql)."""
    rows = db.rpc("match_products", {"query_id": product_id, "match_count": k}).execute().data
    if rows is None:
        rows = []
    return [
        SimilarProduct(
            product=Product(**{c: r[c] for c in PRODUCT_COLS.split(",") if c in r}),
            score=float(r["score"]),
            rank=i,
        )
        for i, r in enumerate(rows, start=1)
    ]
