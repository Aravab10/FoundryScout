from fastapi import FastAPI, Depends, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select
from .db import SessionLocal, init_db
from . import models, schemas
from .search import fts_search, vector_search
from .embeddings import embed
from .research import synthesize_brief

app = FastAPI(title="FoundryScout API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.on_event("startup")
def on_startup():
    init_db()

@app.get("/health")
def health():
    return {"ok": True}

@app.get("/search")
def search(q: str = Query(..., min_length=1), limit: int = 25, offset: int = 0, db: Session = Depends(get_db)):
    events, total = fts_search(db, q, limit=limit, offset=offset)
    def to_dict(e: models.CompanyEvent) -> dict:
        return {
            "id": str(e.id),
            "title": e.title,
            "url": e.url,
            "snippet": e.snippet,
            "source": e.source,
            "source_type": e.source_type,
            "company_name": e.company_name,
            "domain": e.domain,
            "event_type": e.event_type,
            "published_at": e.published_at.isoformat() if e.published_at else None,
            "industry_tags": e.industry_tags,
            "geo": e.geo,
            "hiring_signal": e.hiring_signal,
            "product_keywords": e.product_keywords,
            "rationale": e.rationale,
            "hints": e.hints,
            "created_at": e.created_at.isoformat() if e.created_at else None,
        }
    return {"total": total, "items": [to_dict(e) for e in events]}

@app.get("/similar/{event_id}")
def similar(event_id: str, limit: int = 10, db: Session = Depends(get_db)):
    e = db.get(models.CompanyEvent, event_id)
    if not e or not e.embedding:
        raise HTTPException(404, "Event not found or missing embedding")
    items = vector_search(db, e.embedding, limit=limit)
    return {"items": [str(x.id) for x in items if x]}

@app.get("/research")
def research(q: str, k: int = 10, db: Session = Depends(get_db)):
    return synthesize_brief(db, q, k=k)

@app.post("/events")
def upsert_event(ev: schemas.CompanyEventIn, db: Session = Depends(get_db)):
    existing = db.execute(select(models.CompanyEvent).where(models.CompanyEvent.url == str(ev.url))).scalar_one_or_none()
    if existing:
        for field, value in ev.model_dump().items():
            if field == "embedding" and value is None:
                continue
            setattr(existing, field, value)
        db.commit()
        db.refresh(existing)
        return {"id": str(existing.id), "updated": True}
    obj = models.CompanyEvent(**ev.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return {"id": str(obj.id), "created": True}

@app.get("/events/{event_id}")
def get_event(event_id: str, db: Session = Depends(get_db)):
    e = db.get(models.CompanyEvent, event_id)
    if not e:
        raise HTTPException(404, "Not found")
    return {
        "id": str(e.id),
        "title": e.title,
        "url": e.url,
        "snippet": e.snippet,
        "source": e.source,
        "source_type": e.source_type,
        "company_name": e.company_name,
        "domain": e.domain,
        "event_type": e.event_type,
        "published_at": e.published_at.isoformat() if e.published_at else None,
        "industry_tags": e.industry_tags,
        "geo": e.geo,
        "hiring_signal": e.hiring_signal,
        "product_keywords": e.product_keywords,
        "rationale": e.rationale,
        "hints": e.hints,
        "created_at": e.created_at.isoformat() if e.created_at else None,
    }
