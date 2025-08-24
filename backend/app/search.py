from sqlalchemy import text, select
from sqlalchemy.orm import Session
from .models import CompanyEvent
from typing import List, Tuple

def fts_search(db: Session, query: str, limit: int = 25, offset: int = 0) -> Tuple[List[CompanyEvent], int]:
    """
    Basic Postgres FTS over title+snippet+rationale with ranking.
    """
    sql = text("""
        WITH q AS (
          SELECT plainto_tsquery('english', :q) AS query
        )
        SELECT ce.*, ts_rank(
          to_tsvector('english', coalesce(ce.title,'') || ' ' || coalesce(ce.snippet,'') || ' ' || coalesce(ce.rationale,'')),
          (SELECT query FROM q)
        ) AS rank
        FROM company_events ce, q
        WHERE to_tsvector('english', coalesce(ce.title,'') || ' ' || coalesce(ce.snippet,'') || ' ' || coalesce(ce.rationale,'')) @@ (SELECT query FROM q)
        ORDER BY rank DESC
        LIMIT :limit OFFSET :offset;
    """)
    rows = db.execute(sql, {"q": query, "limit": limit, "offset": offset}).mappings().all()
    events = []
    for r in rows:
        # Map to ORM via identity map
        events.append(db.get(CompanyEvent, r["id"]))
    # Count (approximate with simple count where match)
    count_sql = text("""
        WITH q AS (SELECT plainto_tsquery('english', :q) AS query)
        SELECT COUNT(*) FROM company_events ce, q
        WHERE to_tsvector('english', coalesce(ce.title,'') || ' ' || coalesce(ce.snippet,'') || ' ' || coalesce(ce.rationale,'')) @@ (SELECT query FROM q);
    """)
    total = db.execute(count_sql, {"q": query}).scalar_one()
    return events, total

def vector_search(db: Session, embedding: List[float], limit: int = 10) -> List[CompanyEvent]:
    sql = text("""
        SELECT id FROM company_events
        WHERE embedding IS NOT NULL
        ORDER BY embedding <-> :emb
        LIMIT :limit;
    """)
    ids = [r[0] for r in db.execute(sql, {"emb": embedding, "limit": limit}).all()]
    return [db.get(CompanyEvent, i) for i in ids if i]
