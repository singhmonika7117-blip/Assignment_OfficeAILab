
from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from .database import init_db
from .processing import parse_json_orders, parse_xml_shipments, parse_csv_products
from .services import (
    seed_sample_data, ingest_orders, ingest_products, ingest_shipments,
    analytics_summary
)

app = FastAPI(
    title="Order Analytics API",
    version="1.0.0",
    description="REST APIs for the company exercise assignment."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    init_db()
    seed_sample_data()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/ingest/json")
async def ingest_json(file: UploadFile = File(...)):
    try:
        rows = parse_json_orders(await file.read())
        if not rows:
            raise ValueError("No valid order/item records found.")
        ingest_orders(rows)
        return {"message": "JSON orders ingested successfully", "records": len(rows)}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@app.post("/ingest/xml")
async def ingest_xml(file: UploadFile = File(...)):
    try:
        rows = parse_xml_shipments(await file.read())
        if not rows:
            raise ValueError("No valid shipment records found.")
        ingest_shipments(rows)
        return {"message": "XML shipments ingested successfully", "records": len(rows)}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@app.post("/ingest/csv")
async def ingest_csv(file: UploadFile = File(...)):
    try:
        rows = parse_csv_products(await file.read())
        if not rows:
            raise ValueError("No valid product records found.")
        ingest_products(rows)
        return {"message": "CSV products ingested successfully", "records": len(rows)}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@app.get("/analytics/summary")
def summary(
    start_date: str | None = Query(None),
    end_date: str | None = Query(None),
    category: str | None = Query(None),
    delivery_status: str | None = Query(None),
    currency: str = Query("INR", min_length=3, max_length=3)
):
    try:
        return analytics_summary(start_date, end_date, category, delivery_status, currency.upper())
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
