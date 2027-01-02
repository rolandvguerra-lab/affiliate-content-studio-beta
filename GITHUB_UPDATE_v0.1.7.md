# GitHub update — Affiliate Content Studio v0.1.7

Repository: `rolandvguerra-lab/affiliate-content-studio-beta`
Branch: `main`

This release ZIP is **flattened**: `app.py`, `requirements.txt`, `README.md`, `.gitignore`, `CHANGELOG.md`, `PROMPT_TEMPLATE.md`, `.streamlit/`, `src/`, and `tests/` are at the ZIP root. Upload the ZIP contents to the repository root; do not create an extra enclosing project folder.

Replace the existing files with the matching paths in this release. Add `src/ui_state.py`, `src/exporting.py`, and `GITHUB_UPDATE_v0.1.7.md` if not already present. Remove the obsolete `UPLOAD_TO_GITHUB.md`; its v0.1.6 upload instructions are stale and superseded by this file.

Suggested commit message:

`Release v0.1.7: improve feature coverage, price handling, and creator notes`

After committing, wait for Streamlit Community Cloud to rebuild, then verify the app and run the GripLock example from the release QA checklist.

Do not upload `.env`, secrets, local virtual environments, `__pycache__`, or `.pytest_cache`.
