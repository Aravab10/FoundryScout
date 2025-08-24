from .config import settings
from typing import List, Optional, Dict

def enrich_with_llm(text: str) -> Dict:
    """
    Dummy LLM enrichment with deterministic heuristics if no API is configured.
    If LLM_API_BASE + LLM_API_KEY present, you can plug your OpenAI-compatible client here.
    """
    base = settings.llm_api_base
    key = settings.llm_api_key
    model = settings.llm_model or "gpt-4o-mini"

    # Heuristic fallback (no external calls here)
    lowered = text.lower()
    tags = []
    if "ai" in lowered or "ml" in lowered or "model" in lowered:
        tags.append("AI/ML")
    if "seed" in lowered or "series" in lowered or "fund" in lowered:
        tags.append("Funding")
    if "hiring" in lowered or "job" in lowered or "roles" in lowered:
        tags.append("Hiring")
    if "launch" in lowered:
        tags.append("Launch")

    rationale = "This item appears relevant for sourcing due to recent activity and public signals."
    hints = {
        "funding_hint": "Possible financing activity" if "fund" in lowered or "series" in lowered else None,
        "traction_hint": "Press/blog coverage suggests momentum" if "blog" in lowered or "press" in lowered else None,
        "hiring_hint": "Mentions hiring or roles" if "hiring" in lowered or "role" in lowered else None,
        "product_stage": "Early (launch/announcement)" if "launch" in lowered else None,
    }

    return {"industry_tags": tags or None, "rationale": rationale, "hints": hints}
