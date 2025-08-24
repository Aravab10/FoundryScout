from difflib import SequenceMatcher

def similar(a: str, b: str) -> float:
    return SequenceMatcher(None, a or "", b or "").ratio()

def is_duplicate(existing_titles: list[str], title: str, threshold: float = 0.92) -> bool:
    return any(similar(t, title) >= threshold for t in existing_titles if t)
