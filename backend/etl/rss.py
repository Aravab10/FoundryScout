import feedparser
from datetime import datetime, timezone
from urllib.parse import urlparse
from typing import Iterable
from ..app.schemas import CompanyEventIn

def parse_datetime(dt):
    try:
        if hasattr(dt, "tm_year"):
            return datetime(*dt[:6], tzinfo=timezone.utc)
    except Exception:
        pass
    return None

def source_from_url(u: str) -> str:
    try:
        return urlparse(u).netloc or "rss"
    except Exception:
        return "rss"

def iter_feed(url: str):
    d = feedparser.parse(url)
    for e in d.entries:
        link = e.get("link")
        title = e.get("title", "").strip() or "Untitled"
        snippet = (e.get("summary") or e.get("description") or "").strip()
        published = parse_datetime(e.get("published_parsed"))
        yield CompanyEventIn(
            url=link,
            title=title,
            snippet=snippet,
            source=source_from_url(url),
            source_type="rss",
            event_type=None,
            published_at=published,
        )
