import streamlit as st

from src.exporting import build_export_json, pack_to_markdown
from src.generator import generate_content_pack
from src.ui_state import reset_app_state


st.set_page_config(
    page_title="Affiliate Content Studio | Free Beta",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
      .block-container {
        max-width: 1180px;
        padding-top: 1.35rem;
        padding-bottom: 3rem;
        padding-left: clamp(1rem, 3vw, 2.25rem);
        padding-right: clamp(1rem, 3vw, 2.25rem);
      }
      div[data-testid="stForm"] {
        padding: 1rem 1rem 0.5rem 1rem;
        border-radius: 0.75rem;
      }
      div[data-testid="stTextArea"] textarea,
      div[data-testid="stTextInput"] input {
        line-height: 1.45;
      }
      div[data-testid="stTabs"] button {
        padding-left: 0.8rem;
        padding-right: 0.8rem;
      }
      @media (max-width: 700px) {
        .block-container {
          padding-left: 0.85rem;
          padding-right: 0.85rem;
          padding-top: 0.9rem;
        }
        div[data-testid="stForm"] { padding: 0.5rem 0.25rem; }
      }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🛍️ Affiliate Content Studio")
st.caption("FREE BETA v0.1.8 · Turn verified product details into editable affiliate video content.")
st.info(
    "Beta version: content is generated using built-in templates. Your entries are used to generate "
    "this session's content and are not saved to a personal account."
)


def reset_app():
    """Callback for the Reset / New product control."""
    reset_app_state(st.session_state)


st.button(
    "↻ Reset / New product",
    on_click=reset_app,
    help="Clear all product inputs, Creator notes, and generated content.",
)

with st.expander("How to use Affiliate Content Studio", expanded=False):
    st.markdown(
        """
        1. Enter the product name and category.
        2. Add verified product features, one per line. Replace every example line with your own facts.
        3. Add a price/promo only when you have checked it.
        4. Choose your target buyer, language, content style, content angle, and writing tone.
        5. Add genuine product caveats and any claims to avoid in Creator notes.
        6. Generate, review, and edit the hooks, scripts, shot suggestions, captions, and CTAs.
        7. Download the content pack as JSON or Markdown.

        **Important:** This tool does not verify product listings. Confirm product details, prices, seller claims,
        and platform rules before publishing. Do not present generated text as personal-use experience unless it is true.
        """
    )

with st.form("product_brief"):
    c1, c2 = st.columns(2)
    with c1:
        product_name = st.text_input(
            "Product name *",
            placeholder="e.g. Wireless earbuds",
            key="product_name",
        )
        category = st.text_input(
            "Category",
            placeholder="e.g. Tech accessories",
            key="category",
        )
        st.caption(
            "Enter only features confirmed by the product listing or packaging. Use one feature per line. "
            "The placeholders below are examples only—not pre-loaded product facts."
        )
        features = st.text_area(
            "Verified product features *",
            placeholder="Feature 1 (replace with a verified detail)\nFeature 2 (replace with a verified detail)\nFeature 3 (replace with a verified detail)",
            height=150,
            key="features",
        )
        price = st.text_input(
            "Price / promo (optional; enter verified details only)",
            placeholder='e.g. ₱649 or ₱649 "bundle promo"',
            key="price",
        )

    with c2:
        audience = st.text_input(
            "Target buyer",
            placeholder="e.g. Home workout beginners and busy commuters",
            key="audience",
        )
        language = st.selectbox(
            "Language", ["Taglish", "Filipino", "English"], key="language"
        )
        content_style = st.selectbox(
            "Content style",
            [
                "Honest Product Review",
                "Problem-Solution",
                "Product Showcase",
                "Feature Breakdown",
                "Budget Finds / Budol Finds",
            ],
            key="content_style",
        )
        angle = st.selectbox(
            "Content angle",
            ["Honest product overview", "Product demonstration", "Problem → solution", "Comparison", "Gift idea"],
            key="angle",
        )
        tone = st.selectbox(
            "Writing tone",
            ["Friendly and natural", "Practical and informative", "Playful but honest", "Calm and straightforward"],
            key="tone",
            help="Controls the writing style. It does not create audio or voiceovers.",
        )
        st.caption(
            "Add product caveats/limitations and separate any claims to avoid with a semicolon. "
            "Example: 'The strap may feel tight on larger ankles; do not claim medical benefits'."
        )
        creator_notes = st.text_area(
            "Creator notes (optional)",
            placeholder="Product caveats, limitations, or claims to avoid...",
            height=105,
            key="creator_notes",
        )

    submitted = st.form_submit_button(
        "Generate content pack", type="primary", use_container_width=True
    )

if submitted:
    if not product_name.strip() or not features.strip():
        st.error("Please provide a product name and at least one verified product feature.")
    else:
        brief = {
            "product_name": product_name.strip(),
            "category": category.strip(),
            "features": [line.strip() for line in features.splitlines() if line.strip()],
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
                # Use a fresh widget-key namespace so new settings regenerate outputs
                # without requiring users to press Reset first.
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
    st.warning(
        "Review and edit every item. Do not present generated text as personal experience unless it reflects your real experience. "
        "Verify product claims, prices, availability, and platform rules."
    )

    tabs = st.tabs(["Hooks", "Scripts", "Shot list", "Captions & CTAs", "Export"])
    with tabs[0]:
        for index, item in enumerate(pack.get("hooks", [])):
            st.text_area(f"Hook {index + 1}", value=item, key=f"hook_{generation_id}_{index}")

    with tabs[1]:
        for index, item in enumerate(pack.get("scripts", [])):
            st.markdown(f"**Script {index + 1}**")
            st.text_area(
                "Opening / body / closing",
                value=item,
                height=190,
                key=f"script_{generation_id}_{index}",
            )

    with tabs[2]:
        st.text_area(
            "Suggested shots",
            value="\n".join(pack.get("shot_list", [])),
            height=250,
            key=f"shots_{generation_id}",
        )

    with tabs[3]:
        for index, item in enumerate(pack.get("captions", [])):
            st.text_area(f"Caption {index + 1}", value=item, key=f"caption_{generation_id}_{index}")
        for index, item in enumerate(pack.get("calls_to_action", [])):
            st.text_area(f"CTA {index + 1}", value=item, key=f"cta_{generation_id}_{index}")
        st.text_input(
            "Optional hashtag ideas",
            value=" ".join(pack.get("hashtags", [])),
            key=f"hashtags_{generation_id}",
        )

    with tabs[4]:
        edited_pack = dict(pack)
        edited_pack["hooks"] = [
            st.session_state.get(f"hook_{generation_id}_{index}", value)
            for index, value in enumerate(pack.get("hooks", []))
        ]
        edited_pack["scripts"] = [
            st.session_state.get(f"script_{generation_id}_{index}", value)
            for index, value in enumerate(pack.get("scripts", []))
        ]
        edited_pack["shot_list"] = [
            line for line in st.session_state.get(
                f"shots_{generation_id}", "\n".join(pack.get("shot_list", []))
            ).splitlines() if line.strip()
        ]
        edited_pack["captions"] = [
            st.session_state.get(f"caption_{generation_id}_{index}", value)
            for index, value in enumerate(pack.get("captions", []))
        ]
        edited_pack["calls_to_action"] = [
            st.session_state.get(f"cta_{generation_id}_{index}", value)
            for index, value in enumerate(pack.get("calls_to_action", []))
        ]
        edited_pack["hashtags"] = st.session_state.get(
            f"hashtags_{generation_id}", " ".join(pack.get("hashtags", []))
        ).split()

        brief_for_export = st.session_state.get("last_brief", {})
        payload = build_export_json(brief_for_export, edited_pack, st.session_state.get("last_source", ""))
        st.download_button(
            "Download JSON", payload,
            file_name="affiliate-content-pack.json", mime="application/json",
        )
        st.download_button(
            "Download Markdown",
            pack_to_markdown(edited_pack, creator_notes=str(brief_for_export.get("creator_notes", ""))),
            file_name="affiliate-content-pack.md", mime="text/markdown",
        )
        st.code(payload, language="json")

st.markdown("---")
st.caption("Affiliate Content Studio · Free Beta · AI Product Lab")
