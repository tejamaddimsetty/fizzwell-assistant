"""Search the analytics notes in data/docs.

There are 14 notes, about 6 KB in total, so a keyword score over whole notes is enough: no embeddings,
no chunking. Each hit returns the full note so the model reads the definition in context.
Superseded notes are flagged so the model doesn't report from them.
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

DOCS = Path(__file__).resolve().parents[2] / "data" / "docs"
_STOP = set("the a an of in on for to and or is was what which how did does by per with from it its this that "
            "were be are as at vs our we".split())
SYNONYMS = {
    "cac": ["acquisition", "cost"], "roas": ["return", "spend", "revenue"], "aov": ["average", "order", "value"],
    "promo": ["promotion", "promotions", "code"], "promotion": ["promotions", "code", "calendar"],
    "creative": ["ad", "ad-level", "creative-level"], "ad": ["campaign", "account"],
    "new": ["customer", "first"], "repeat": ["second", "60-day"], "subscription": ["subscriptions", "is_subscription"],
    "spend": ["paid", "media"], "currency": ["gbp", "usd", "fx"], "missing": ["known", "issues"],
}


@lru_cache(maxsize=1)
def load() -> dict[str, str]:
    return {p.name: p.read_text() for p in sorted(DOCS.glob("*.md"))}


def _tokens(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9_\-]+", text.lower()) if t not in _STOP and len(t) > 1]


def is_superseded(name: str, text: str) -> bool:
    return "superseded" in text.lower()[:300]


def search(query: str, limit: int = 4) -> list[dict]:
    q = _tokens(query)
    q += [s for t in q for s in SYNONYMS.get(t, [])]
    hits = []
    for name, text in load().items():
        body = _tokens(text)
        title = _tokens(name.replace(".md", "") + " " + text.splitlines()[0])
        score = sum(body.count(t) for t in set(q)) + 3 * sum(t in title for t in set(q))
        if score:
            hits.append((score, name, text))
    hits.sort(key=lambda h: (-h[0], h[1]))
    out = []
    for score, name, text in hits[:limit]:
        out.append({"note": name, "score": score, "superseded": is_superseded(name, text), "text": text})
    return out


def listing() -> list[dict]:
    return [{"note": n, "title": t.splitlines()[0].lstrip("# ").strip(), "superseded": is_superseded(n, t)}
            for n, t in load().items()]


def all_notes_text() -> str:
    """Every note, concatenated: small enough to sit in the (cached) system prompt."""
    return "\n\n".join(f"<note file=\"{n}\">\n{t.strip()}\n</note>" for n, t in load().items())
