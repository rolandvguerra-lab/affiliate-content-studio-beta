# Affiliate Content Studio — Free Beta

A Streamlit app for Filipino TikTok and Shopee affiliate creators. It turns verified product details into editable hooks, short-form scripts, shot suggestions, captions, calls to action, and hashtag ideas.

## Beta scope

- Template-based generation; no API key or Ollama installation required.
- Taglish, Filipino, and English output options.
- Five content styles: Honest Product Review, Problem-Solution, Product Showcase, Feature Breakdown, and Budget Finds / Budol Finds.
- Editable outputs and JSON / Markdown export.
- No account system, database, or intentional persistent storage of submitted product briefs in this beta. Streamlit session state is used while the session is active.

## Run locally

Python 3.10+ is recommended.

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Create a **public** GitHub repository for this beta.
2. Upload all files in this folder to the repository root (so `app.py` is at the root).
3. In Streamlit Community Cloud, choose **Deploy an app**.
4. Select the repository, branch `main`, and main file path `app.py`.
5. Deploy. No secrets or API keys are required for this template-only beta.

## Important limitations and user guidance

- The app does not browse or verify TikTok / Shopee listings.
- Users must enter accurate product facts and independently verify prices, discounts, seller details, product claims, and platform rules.
- Generated content is a draft. Users must not imply personal use or experience they do not have.
- The hosted beta is public to anyone with its URL. Do not enter private, confidential, or sensitive information.
- The app does not currently collect feedback or maintain tester analytics. Add a separate feedback form and disclose its data handling before inviting testers.

## Project structure

```text
app.py
requirements.txt
src/
  __init__.py
  generator.py
.streamlit/
  config.toml
```
