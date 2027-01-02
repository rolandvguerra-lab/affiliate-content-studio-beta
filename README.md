# Affiliate Content Studio — Free Beta (v0.1.7)

A Streamlit app for Filipino TikTok and Shopee affiliate creators. Enter verified product details to generate editable hooks, three short-form scripts, practical shot/B-roll directions, captions, calls to action, and hashtag ideas.

## What's new in v0.1.7

- Replaced the `I-frame` shot-list wording with clear B-roll, close-up, packaging callout, and on-screen spec-overlay directions.
- Ensured all verified product features are carried into each of the three script BODY sections. Ordinary feature names are lowercased when interpolated mid-sentence; acronyms such as `USB-C` and `LED` remain uppercase.
- Added the supplied Price / promo text to Script 3 and Caption 2 when present. The exact input is preserved, including the `₱` symbol and quotation marks. No price value is generated when the field is blank.
- Improved Creator notes parsing for labelled `Caveats:` / `Claims to avoid:` content, semicolon/newline separation, and common compound-caveat wording.
- Checks prohibited terms across hooks, scripts, shot list, captions, CTAs, and hashtags before rendering.
- Excludes raw Creator notes from JSON Export because they may contain internal negative constraints. Product caveats remain surfaced in creator-ready copy.
- Made hooks, scripts, captions, and CTAs more varied and conversational in Taglish.
- Tightened wide-screen content width and spacing, clarified the Verified product features placeholder, and moved reset behavior into a small testable helper.
- Preserved the existing user-facing reminder to review claims, prices, availability, and platform rules.

## What the controls do

- **Language** changes the wording language: Taglish, Filipino, or English.
- **Content style** changes the content approach: Honest Product Review, Problem-Solution, Product Showcase, Feature Breakdown, or Budget Finds / Budol Finds.
- **Content angle** changes the narrative and shot direction: honest overview, product demonstration, problem-to-solution, comparison, or gift idea.
- **Writing tone** changes the wording: friendly, practical, playful-but-honest, or calm. It does not generate audio or voiceovers.
- **Creator notes** accepts product caveats/limitations and claims to avoid. Caveats are surfaced in at least one script BODY and caption; restrictions are checked against all visible generated sections.

## Generation architecture

The hosted beta uses deterministic Python templates. It does **not** call an LLM or Ollama. `build_generation_prompt()` defines a matching instruction contract for a future model-backed implementation; it is not invoked by the current hosted template engine.

## Features

- Five hooks and three alternative short-form scripts.
- Every generated script BODY includes the verified feature list supplied by the creator.
- Timestamped shot list with practical filming/B-roll directions and on-screen labels.
- Three captions and three calls to action.
- Hashtag ideas.
- Editable generated content.
- JSON and Markdown exports.
- Reset / New product control clears form inputs, Creator notes, generated content, and output widget keys.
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

## Important limitations and assumptions

- The app does not browse or verify TikTok / Shopee listings.
- Users must enter accurate product facts and independently verify prices, discounts, seller details, claims, and platform rules.
- Generated content is a draft. Do not imply personal use or experience unless it is true.
- The hosted beta is public to anyone with the URL. Do not enter private, confidential, or sensitive information.
- This beta has no sign-in, usage quota, feedback database, or tester analytics.
- Creator notes are parsed using deterministic text patterns. Review the output to confirm that caveats and claim restrictions were interpreted correctly; this is not a semantic classifier or a guarantee against every possible paraphrase.
- Shot list includes up to five individual feature callouts to keep the output concise; all supplied features are included in each script BODY.
- The exact supplied price/promo string is treated as user-provided text and is not independently verified.
