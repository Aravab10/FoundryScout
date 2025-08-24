import feedparser
from datetime import datetime, timezone
from ..app.schemas import CompanyEventIn

FORM_KEYWORDS = ("form d", "8-k", "8k", "form 8-k", "form 8k")

def parse_datetime(dt):
    try:
        if hasattr(dt, "tm_year"):
            return datetime(*dt[:6], tzinfo=timezone.utc)
    except Exception:
        pass
    return None

def iter_sec_rss(url: str):
    d = feedparser.parse(url)
    for e in d.entries:
        title = e.get("title", "")
        link = e.get("link", "")
        snippet = (e.get("summary") or "").strip()
        lower = title.lower() + " " + snippet.lower()
        event_type = "sec_signal" if any(k in lower for k in FORM_KEYWORDS) else "sec_other"
        yield CompanyEventIn(
            url=link, title=title, snippet=snippet,
            source="sec.gov", source_type="sec",
            event_type=event_type, published_at=parse_datetime(e.get("published_parsed"))
        )
