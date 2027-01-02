"""Small, testable helpers for resetting Streamlit app state."""
from typing import MutableMapping, Any


_FORM_KEYS = {
    "product_name", "category", "features", "price", "audience", "language",
    "content_style", "angle", "tone", "creator_notes",
}
_GENERATION_KEYS = {
    "last_pack", "last_source", "last_brief", "shots", "hashtags", "generation_id",
}
_WIDGET_PREFIXES = (
    "hook_", "script_", "caption_", "cta_", "shots_", "hashtags_", "export_",
)


def reset_app_state(session_state: MutableMapping[str, Any]) -> None:
    """Clear all Affiliate Content Studio inputs and generated outputs in-place."""
    for key in list(session_state.keys()):
        if key in _FORM_KEYS or key in _GENERATION_KEYS or key.startswith(_WIDGET_PREFIXES):
            session_state.pop(key, None)
