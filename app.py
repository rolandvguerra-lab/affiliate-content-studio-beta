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
st.caption("FREE BETA v0.1.6 · Turn verified product details into editable affiliate video content.")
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
    3. Choose your target buyer, language, content style, angle, and writing tone.
    4. Select **Generate content pack**.
    5. Review and edit every hook, script, shot suggestion, caption, and CTA.
    6. Download your content pack as JSON or Markdown.

    **Important:** This tool does not verify product listings or create personal-use reviews. Confirm all product details, prices, seller claims, and platform rules before publishing.
    """)

with st.form("product_brief"):
    c1, c2 = st.columns(2)
    with c1:
        product_name = st.text_input("Product name *", placeholder="e.g. Wireless earbuds", key="product_name")
        category = st.text_input("Category", placeholder="e.g. Tech accessories", key="category")
        st.caption("Enter only features confirmed by the product listing or packaging. Use one feature per line; the examples below are not pre-filled product facts.")
        features = st.text_area("Verified product features *", placeholder="One verified feature per line\nFeature 1\nFeature 2\nFeature 3", height=140, key="features")
        price = st.text_input("Price / promo (optional; enter verified details only)", placeholder="e.g. ₱499 as of today", key="price")
    with c2:
        audience = st.text_input("Target buyer", placeholder="e.g. Commuters who listen to music", key="audience")
        language = st.selectbox("Language", ["Taglish", "Filipino", "English"], key="language")
        content_style = st.selectbox("Content style", ["Honest Product Review", "Problem-Solution", "Product Showcase", "Feature Breakdown", "Budget Finds / Budol Finds"], key="content_style")
        angle = st.selectbox("Content angle", ["Honest product overview", "Product demonstration", "Problem → solution", "Comparison", "Gift idea"], key="angle")
        tone = st.selectbox("Writing tone", ["Friendly and natural", "Practical and informative", "Playful but honest", "Calm and straightforward"], key="tone", help="Controls how the wording sounds: friendly, informative, playful, or calm. It does not create audio or voiceovers.")
        st.caption("Add real product caveats or limits, then separate claims to avoid with a semicolon. Example: 'The strap may feel tight on larger wrists; do not claim medical benefits'.")
        creator_notes = st.text_area("Creator notes (optional)", placeholder="Product caveats, limitations, or claims to avoid...", height=95, key="creator_notes")
    submitted = st.form_submit_button("Generate content pack", type="primary", use_container_width=True)

if submitted:
    if not product_name.strip() or not features.strip():
        st.error("Please provide a product name and at least one verified feature.")
    else:
        brief = {
            "product_name": product_name.strip(),
            "category": category.strip(),
            "features": [x.strip() for x in features.splitlines() if x.strip()],
            "price": price.strip(),
            "audience": audience.strip(),
            "language": language,
            "content_style": content_style,
            "angle": angle,
            "tone": tone,
            "creator_notes": creator_notes.strip(),
        }
        with st.spinner("Preparing your content pack..."):
            try:
                # Use a fresh widget-key namespace for every generation.
                # Streamlit otherwise preserves old text_area values under the
                # same keys, making a new content style appear not to regenerate.
                st.session_state["generation_id"] = int(st.session_state.get("generation_id", 0)) + 1
                st.session_state.pop("last_pack", None)
                pack, source = generate_content_pack(brief, use_ollama=False)
                st.session_state["last_pack"] = pack
                st.session_state["last_source"] = source
                st.session_state["last_brief"] = brief
            except Exception as exc:
                st.session_state.pop("last_pack", None)
                st.error(f"Generation failed: {exc}")

if "last_pack" in st.session_state:
    pack = st.session_state["last_pack"]
    generation_id = st.session_state.get("generation_id", 1)
    st.success("Content pack ready — Free beta templates")
    st.warning("Review and edit every item. Do not present generated text as personal experience unless it reflects your real experience. Verify product claims, prices, availability, and platform rules.")
    tabs = st.tabs(["Hooks", "Scripts", "Shot list", "Captions & CTAs", "Export"])
    with tabs[0]:
        for i, item in enumerate(pack.get("hooks", [])):
            st.text_area(f"Hook {i+1}", value=item, key=f"hook_{generation_id}_{i}")
    with tabs[1]:
        for i, item in enumerate(pack.get("scripts", [])):
            st.markdown(f"**Script {i+1}**")
            st.text_area("Opening / body / closing", value=item, height=180, key=f"script_{generation_id}_{i}")
    with tabs[2]:
        st.text_area("Suggested shots", value="\n".join(pack.get("shot_list", [])), height=220, key=f"shots_{generation_id}")
    with tabs[3]:
        for i, item in enumerate(pack.get("captions", [])):
            st.text_area(f"Caption {i+1}", value=item, key=f"caption_{generation_id}_{i}")
        for i, item in enumerate(pack.get("calls_to_action", [])):
            st.text_area(f"CTA {i+1}", value=item, key=f"cta_{generation_id}_{i}")
        st.text_input("Optional hashtag ideas", value=" ".join(pack.get("hashtags", [])), key=f"hashtags_{generation_id}")
    with tabs[4]:
        edited_pack = dict(pack)
        edited_pack["hooks"] = [st.session_state.get(f"hook_{generation_id}_{i}", value) for i, value in enumerate(pack.get("hooks", []))]
        edited_pack["scripts"] = [st.session_state.get(f"script_{generation_id}_{i}", value) for i, value in enumerate(pack.get("scripts", []))]
        edited_pack["shot_list"] = [x for x in st.session_state.get(f"shots_{generation_id}", "\n".join(pack.get("shot_list", []))).splitlines() if x.strip()]
        edited_pack["captions"] = [st.session_state.get(f"caption_{generation_id}_{i}", value) for i, value in enumerate(pack.get("captions", []))]
        edited_pack["calls_to_action"] = [st.session_state.get(f"cta_{generation_id}_{i}", value) for i, value in enumerate(pack.get("calls_to_action", []))]
        edited_pack["hashtags"] = st.session_state.get(f"hashtags_{generation_id}", " ".join(pack.get("hashtags", []))).split()
        export_pack = {
            "brief": st.session_state.get("last_brief", {}),
            "content_pack": edited_pack,
            "generation_mode": st.session_state.get("last_source", ""),
            "review_reminder": "Verify all claims, prices, availability, and platform rules before publishing."
        }
        payload = json.dumps(export_pack, ensure_ascii=False, indent=2)
        st.download_button("Download JSON", payload, file_name="affiliate-content-pack.json", mime="application/json")
        st.download_button("Download Markdown", pack_to_markdown(edited_pack), file_name="affiliate-content-pack.md", mime="text/markdown")
        st.code(payload, language="json")

st.markdown("---")
st.caption("Affiliate Content Studio · Free Beta · AI Product Lab")
