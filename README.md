# Affiliate Content Studio — Free Beta (v0.1.6)

A Streamlit app for Filipino TikTok and Shopee affiliate creators. Enter verified product details to generate editable hooks, scripts, shot suggestions, captions, calls to action, and hashtag ideas.

## What changed in v0.1.6

- Removed sequential openers such as `Sunod,` / `Next,` from standalone hooks and CTAs.
- Added sentence- and item-level deduplication while preserving script paragraph labels.
- Separated Creator Notes into caveats, strict negative constraints, and context such as no personal experience.
- Surfaces product caveats naturally in at least one script BODY and one caption.
- Checks that explicitly prohibited phrases do not appear in generated copy.
- Reworked scripts to be spoken narration rather than instructions to the creator.
- Shot-list entries are concise filming actions and optional on-screen text; internal compliance instructions stay out of the visible copy.
- Added clearer helper text for verified product features and Creator Notes.
- Added `build_generation_prompt()` and `PROMPT_TEMPLATE.md` as the instruction contract for a future LLM backend.

## What the controls do

- **Language** changes wording language: Taglish, Filipino, or English.
- **Content style** changes the content approach: Honest Product Review, Problem-Solution, Product Showcase, Feature Breakdown, or Budget Finds / Budol Finds.
- **Content angle** changes narration, captions, shots, and CTAs: honest overview, product demonstration, problem-to-solution, comparison, or gift idea.
- **Writing tone** changes the wording: friendly, practical, playful-but-honest, or calm. It does not generate audio or voiceovers.

## Generation architecture

The hosted beta currently uses deterministic Python templates. It does **not** call an LLM or Ollama. `build_generation_prompt()` defines the matching prompt contract for a future model backend; it is not invoked by the current hosted template engine.

## Features

- Five hooks and three alternative short-form scripts.
- Timestamped shot list.
- Three captions and three calls to action.
- Hashtag ideas.
- Editable generated content.
- JSON and Markdown exports.
- Reset / New Product control.
- Fresh output widget keys on each generation, so a new pack replaces the previous one without requiring Reset.

## Deploy on Streamlit Community Cloud

1. Keep this repository public for the public beta.
2. In Streamlit Community Cloud, select this repository, branch `main`, and main file `app.py`.
3. Deploy. No secrets or API keys are needed for the template-based hosted beta.

## Run locally

Python 3.10+ is recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Run tests

```bash
pip install pytest
python -m pytest -q
```

## Important limitations

- The app does not browse or verify TikTok / Shopee listings.
- Users must enter accurate product facts and independently verify prices, discounts, seller details, claims, and platform rules.
- Generated content is a draft. Do not imply personal use or experience unless it is true.
- The hosted beta is public to anyone with the URL. Do not enter private, confidential, or sensitive information.
- This beta has no sign-in, usage quota, feedback database, or tester analytics.
- Creator Notes are parsed using simple wording patterns. Review the output to ensure caveats and restrictions were interpreted correctly.
