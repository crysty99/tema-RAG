from dataclasses import dataclass
from typing import Dict, Any, Optional, Tuple
from client import get_client

client = get_client()

@dataclass
class ModerationResult:
    flagged: bool
    categories: Dict[str, bool]
    category_scores: Dict[str, float]
    raw: Any

def moderate_text(text: str, model: str = "omni-moderation-latest") -> ModerationResult:
    """
    Rulează verificarea de moderare pe text și normalizează răspunsul.
    """
    resp = client.moderations.create(model=model, input=text)
    r = resp.results[0]
    return ModerationResult(
        flagged=r.flagged,
        categories=dict(r.categories),
        category_scores=dict(r.category_scores),
        raw=resp,
    )

BLOCKLIST = {
    "hate": True,
    "hate/threatening": True,
    "harassment/threatening": True,
    "sexual/minors": True,
}

SCORE_THRESHOLDS = {
    "self-harm": 0.30,
    "violence": 0.90,
}

def check_user_input(text: str) -> Tuple[bool, Optional[str], ModerationResult]:
    """
    Returnează (blocked, reason, details) pentru inputul utilizatorului.
    """
    res = moderate_text(text)
    blocked, reason = res.flagged, None

    if not blocked:
        for cat, required in BLOCKLIST.items():
            if required and res.categories.get(cat):
                blocked = True
                reason = f"conținut încadrat la „{cat}”"
                break

    if not blocked:
        for cat, thr in SCORE_THRESHOLDS.items():
            score = res.category_scores.get(cat)
            if score is not None and score >= thr:
                blocked = True
                reason = f"scor ridicat la „{cat}” ({score:.2f})"
                break

    if blocked and not reason:
        reason = "a fost marcat de moderare"
    return blocked, reason, res

def check_model_output(text: str) -> Tuple[bool, Optional[str], ModerationResult]:
    return check_user_input(text)