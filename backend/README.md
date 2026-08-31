# Backend — Order Analytics API

## Stack
- FastAPI
- SQLite
- Python
- Pandas-compatible data-processing approach
- External exchange-rate API for currency conversion

## Run

```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend: http://localhost:8000

Swagger docs: http://localhost:8000/docs

## Endpoints

- `GET /health`
- `POST /ingest/json`
- `POST /ingest/xml`
- `POST /ingest/csv`
- `GET /analytics/summary`

## Sample ingestion

Use the files in `data/`:
- `orders.json` → `/ingest/json`
- `shipments.xml` → `/ingest/xml`
- `products.csv` → `/ingest/csv`

The application seeds a small dataset on first startup so the dashboard works immediately.

## Important assignment decision

The assignment allows in-memory storage, SQLite, or PostgreSQL. This implementation uses SQLite because it gives persistent relational storage while keeping setup simple for a coding exercise.
