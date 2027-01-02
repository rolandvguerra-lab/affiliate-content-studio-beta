# Affiliate Content Studio — Free Beta (v0.1.8)

A Streamlit app for Filipino TikTok and Shopee affiliate creators. Enter verified product details to generate editable hooks, three short-form scripts, practical shot/B-roll directions, captions, calls to action, and hashtag ideas.

## What's new in v0.1.8

- Added a visible `FREE BETA v0.1.8` build marker so the deployed build can be distinguished from v0.1.7.
- Added fail-closed Creator Notes filtering: sentences/clauses containing explicitly prohibited phrases are removed from generated copy and re-sanitized before JSON/Markdown export.
- Rejects a supplied product feature when it directly conflicts with a Creator Notes restriction, rather than treating a prohibited/unverified claim as a verified fact.
- Made the supplied `Price / promo` appear verbatim in Script 3 and Caption 2 when non-empty; the price line is more conversational and remains omitted when the field is blank.
- Retained all verified features in all three script BODY sections and normalizes ordinary feature-name casing while preserving acronyms such as `USB-C` and `LED`.
- Reworked per-feature shot instructions to use product B-roll/close-ups and supplied on-screen spec labels, without suggesting unverified hardware or functionality.
- Preserved the caveat in at least one script BODY and one caption; raw Creator Notes remain excluded from the exported brief.
- Added an optional Streamlit `AppTest` reset check to the automated test suite.

## What the controls do

- **Language** changes the wording language: Taglish, Filipino, or English.
- **Content style** changes the content approach: Honest Product Review, Problem-Solution, Product Showcase, Feature Breakdown, or Budget Finds / Budol Finds.
- **Content angle** changes the narrative and shot direction: honest overview, product demonstration, problem-to-solution, comparison, or gift idea.
- **Writing tone** changes the wording: friendly, practical, playful-but-honest, or calm. It does not generate audio or voiceovers.
- **Creator notes** accepts product caveats/limitations and claims to avoid. Caveats are surfaced in at least one script BODY and caption; negative constraints are filtered from all creator-facing sections and exports.

## Generation architecture

The hosted beta uses deterministic Python templates. It does **not** call an LLM or Ollama. `build_generation_prompt()` defines an instruction contract for a future model-backed implementation; it is not invoked by the current hosted template engine.

## Features

- Five hooks and three alternative short-form scripts.
- Every generated script BODY includes the complete verified feature list supplied by the creator.
- Timestamped shot list with practical product B-roll/close-ups and on-screen labels.
- Three captions and three calls to action.
- Hashtag ideas.
- Editable generated content.
- JSON and Markdown exports; exports re-apply Creator Notes restrictions to edited text.
- Reset / New product control clears form inputs, Creator notes, generated content, and output widget keys.
- Fresh output widget keys on each generation, so a new pack replaces the previous one without requiring Reset.

## Repository layout

```text
app.py
requirements.txt
.streamlit/config.toml
src/
  __init__.py
  generator.py
  exporting.py
  ui_state.py
tests/
  test_generator.py
```

All application files must be at the repository root or inside the documented subfolders. Do not upload an enclosing `affiliate-content-studio-v0.1.6-clean/` directory.

## Deploy on Streamlit Community Cloud

- Repository: `rolandvguerra-lab/affiliate-content-studio-beta`
- Branch: `main`
- Main file path: `app.py`
- Do not change the existing app URL or create a second app for routine code updates.

A commit to the configured GitHub branch should update the deployed app automatically. If the live app remains on an older build, inspect the Cloud logs and configured branch/entrypoint, then reboot the app from the workspace or Cloud logs.

## Run locally

Python 3.10+ is recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
streamlit run app.py
```

## Run tests

```bash
python -m compileall -q app.py src tests
python -m pytest -v
```

The Streamlit `AppTest` reset test requires Streamlit to be installed. If Streamlit is not installed in the test environment, pytest marks that one test as skipped; the pure state-reset helper test still runs.

## Important limitations and assumptions

- The app does not browse or verify TikTok / Shopee listings.
- Users must enter accurate product facts and independently verify prices, discounts, seller details, claims, and platform rules.
- Generated content is a draft. Do not imply personal use or experience unless it is true.
- The hosted beta is public to anyone with the URL. Do not enter private, confidential, or sensitive information.
- This beta has no sign-in, usage quota, feedback database, or tester analytics.
- Creator Notes are parsed using deterministic text patterns and prohibited-phrase matching. This can remove matching sentences, but it cannot detect every semantic equivalent, implication, or novel paraphrase.
- If a supplied feature directly conflicts with a Creator Notes restriction, generation stops and asks the user to resolve the conflict.
- Shot lists include up to five individual feature callouts to keep the output concise; all supplied features are included in each script BODY.
- The exact supplied price/promo string is treated as user-provided text and is not independently verified.
