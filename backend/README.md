# FashionVision AI - backend (FastAPI + Supabase)

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env          # fill SUPABASE_URL and SUPABASE_SERVICE_KEY
# run supabase/schema.sql in the Supabase SQL editor, then:
python seed.py
uvicorn app.main:app --reload  # http://localhost:8000/docs
```

| Endpoint | Purpose |
|---|---|
| `GET /health` | Config check |
| `GET /categories` | Categories + product counts |
| `GET /products?category=&q=&sort=&limit=&offset=` | Filter / search / paginate |
| `GET /products/{id}` | One product |
| `GET /products/{id}/similar?k=5` | pgvector cosine k-NN (needs `products.embedding`) |
| `POST /detect` (multipart `file`) | YOLO `model/best.pt` bounding boxes |

`model/best.pt` is a single-class YOLO detector (`fashion_item`), so it locates items but does not
classify them. Classification and the 1,280-d embedding extractor are still to be added; until
`products.embedding` is filled, `/similar` returns an empty list.
