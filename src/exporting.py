"""Safe JSON and Markdown export helpers for creator content packs."""
from __future__ import annotations

import json
from typing import Any, Dict

from src.generator import sanitize_creator_pack


_EXPORT_BRIEF_KEYS = (
    "product_name", "category", "features", "price", "audience",
    "language", "content_style", "angle", "tone",
)


def prepare_export_brief(brief: Dict[str, Any]) -> Dict[str, Any]:
    """Copy approved brief fields but never export raw Creator notes/restrictions."""
    safe = {key: brief.get(key) for key in _EXPORT_BRIEF_KEYS if key in brief}
    # Do not include creator_notes_raw: it can contain claim restrictions that should
    # remain internal. Product caveats are already included in generated copy.
    return safe


def build_export_json(brief: Dict[str, Any], pack: Dict[str, Any], generation_mode: str = "") -> str:
    safe_pack = sanitize_creator_pack(pack, str(brief.get("creator_notes", "")))
    payload = {
        "brief": prepare_export_brief(brief),
        "content_pack": safe_pack,
        "generation_mode": generation_mode,
        "review_reminder": "Review product facts, prices, availability, and platform rules before publishing.",
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def pack_to_markdown(pack: Dict[str, Any], creator_notes: str = "") -> str:
    safe_pack = sanitize_creator_pack(pack, creator_notes)
    sections = ["# Affiliate Content Pack"]
    for key, title in (
        ("hooks", "Hooks"),
        ("scripts", "Scripts"),
        ("shot_list", "Shot list"),
        ("captions", "Captions"),
        ("calls_to_action", "Calls to action"),
        ("hashtags", "Hashtags"),
    ):
        sections.append(f"## {title}")
        for item in safe_pack.get(key, []):
            sections.append(f"- {item}")
    sections.append("\n> Review product claims, price details, availability, and platform rules before publishing.")
    return "\n\n".join(sections)
