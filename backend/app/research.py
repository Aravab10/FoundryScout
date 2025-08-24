from sqlalchemy.orm import Session
from .search import fts_search

def synthesize_brief(db: Session, q: str, k: int = 10) -> dict:
    items, total = fts_search(db, q, limit=k)
    bullets = []
    cites = []
    for it in items:
        why = (it.rationale or "Relevant signal for sourcing.")
        bullets.append(f"- **{it.title}** — {why}")
        cites.append({"title": it.title, "url": it.url, "source": it.source, "published_at": it.published_at.isoformat() if it.published_at else None})
    followups = [f"{q} hiring", f"{q} traction", f"{q} competitors", f"similar to: {q}"]
    return {"query": q, "total": total, "bulleted_brief": bullets, "citations": cites, "suggested_next": followups}
