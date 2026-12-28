import json
import streamlit as st
from src.generator import generate_content_pack


def pack_to_markdown(pack):
    sections = ["# Affiliate Content Pack"]
    for key, title in [
        ("hooks", "Hooks"), ("scripts", "Scripts"), ("shot_list", "Shot list"),
        ("captions", "Captions"), ("calls_to_action", "Calls to action"), ("hashtags", "Hashtags")
    ]:
        sections.append(f"## {title}")
        for item in pack.get(key, []):
            sections.append(f"- {item}")
    sections.append("\n> Review all claims and details before publishing.")
    return "\n\n".join(sections)


st.set_page_config(page_title="Affiliate Content Studio | Free Beta", page_icon="🛍️", layout="wide")
st.title("🛍️ Affiliate Content Studio")
st.caption("FREE BETA v0.1.4 · Turn verified product details into editable affiliate video content.")
st.info("Beta version: content is generated using built-in templates. Your entries are used to generate this session's content and are not saved to a personal account.")


def reset_app():
    fixed_keys = [
        "product_name", "category", "features", "price", "audience", "language",
        "content_style", "angle", "tone", "creator_notes", "last_pack", "last_source",
        "last_brief", "shots", "hashtags", "generation_id"
    ]
    dynamic_keys = [key for key in list(st.session_state.keys()) if key.startswith(("hook_", "script_", "caption_", "cta_"))]
    for key in fixed_keys + dynamic_keys:
        st.session_state.pop(key, None)


st.button("↻ Reset / New product", on_click=reset_app, help="Clear the form and generated content to start a new product.")

with st.expander("How to use Affiliate Content Studio", expanded=False):
    st.markdown("""
    1. Enter the product name and category.
    2. Add only verified product features, one per line.
    3. Choose your target buyer, language, content style, angle, and voice.
    4. Select **Generate content pack**.
    5. Review and edit every hook, script, shot suggestion, caption, and CTA.
    6. Download your content pack as JSON or Markdown.

    **Important:** This tool does not verify product listings or create personal-use reviews. Confirm all product details, prices, seller claims, and platform rules before publishing.
    """)
