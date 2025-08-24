from sqlalchemy.orm import Session
from sqlalchemy import select
from ..app.db import SessionLocal, init_db
from ..app import models
from ..etl.rss import iter_feed
from ..etl.sec import iter_sec_rss
from ..app.llm import enrich_with_llm
from ..app.embeddings import embed

RSS_SOURCES = [
    "https://techcrunch.com/feed/",
    "https://www.producthunt.com/feed",
    "https://feeds.feedburner.com/venturebeat/SZYF",
]

SEC_SOURCES = [
    "https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&CIK=&type=D&company=&dateb=&owner=include&start=0&count=100&output=atom",
    "https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&type=8-K&company=&dateb=&owner=include&start=0&count=100&output=atom",
]

def upsert(db: Session, ev):
    existing = db.execute(select(models.CompanyEvent).where(models.CompanyEvent.url == str(ev.url))).scalar_one_or_none()
    if existing:
        return existing
    data = ev.model_dump()
    enrich = enrich_with_llm((ev.title or "") + " " + (ev.snippet or ""))
    data["industry_tags"] = enrich.get("industry_tags")
    data["rationale"] = enrich.get("rationale")
    data["hints"] = enrich.get("hints")
    text = (ev.title or "") + " " + (ev.snippet or "")
    try:
        data["embedding"] = embed(text)
    except Exception:
        data["embedding"] = None
    obj = models.CompanyEvent(**data)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj

def main():
    init_db()
    db = SessionLocal()
    try:
        count = 0
        for src in RSS_SOURCES:
            for ev in iter_feed(src):
                upsert(db, ev); count += 1
        for src in SEC_SOURCES:
            for ev in iter_sec_rss(src):
                upsert(db, ev); count += 1
        print(f"Ingested (upserted) items: {count}")
    finally:
        db.close()

if __name__ == "__main__":
    main()
