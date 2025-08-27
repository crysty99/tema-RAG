import json

class SummaryNotFound(Exception):
    pass

def load_summaries(path="../data/book_summaries.json"):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    by_title = {b["title"]: b for b in data}
    return by_title

_SUMMARY_MAP = load_summaries()

def get_summary_by_title(title: str) -> str:
    """Returnează rezumatul COMPLET pentru titlul exact."""
    b = _SUMMARY_MAP.get(title)
    if not b:
        raise SummaryNotFound(f"Titlul nu există în setul local: {title}")
    return b["full_summary"]