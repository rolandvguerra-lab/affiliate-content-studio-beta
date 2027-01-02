# GitHub update — Affiliate Content Studio v0.1.8

Repository: `rolandvguerra-lab/affiliate-content-studio-beta`
Branch: `main`
Streamlit main file: `app.py`

## Upload/replace these root paths

Replace:
- `app.py`
- `src/generator.py`
- `src/exporting.py`
- `tests/test_generator.py`
- `README.md`
- `CHANGELOG.md`
- `PROMPT_TEMPLATE.md`

Add:
- `.streamlit/config.toml`

Delete obsolete upload guides:
- `UPLOAD_TO_GITHUB.md`
- `GITHUB_UPDATE_v0.1.7.md`

## Important layout rule

Upload the contents of the release folder at repository root. Do not create an enclosing `affiliate-content-studio-v0.1.6-clean/` directory. `app.py` must remain at the repository root; `generator.py` must be at `src/generator.py`.

## Commit message

`Release v0.1.8: fix stale live build and Creator Notes claim filtering`

## Local verification

```bash
git status --short --branch
git diff --check
git diff --stat
git diff -- app.py src/generator.py src/exporting.py src/ui_state.py tests/test_generator.py .streamlit/config.toml README.md CHANGELOG.md PROMPT_TEMPLATE.md
python -m compileall -q app.py src tests
python -m pytest -v
```

The Streamlit AppTest reset check requires the `streamlit` package in the test environment. It is skipped by pytest if Streamlit is unavailable; run after `python -m pip install -r requirements.txt` for the UI-level check.

## Streamlit Community Cloud verification

- Repository: `rolandvguerra-lab/affiliate-content-studio-beta`
- Branch: `main`
- Main file path: `app.py`
- Confirm the deployed app shows `FREE BETA v0.1.8` near the title.
- Open Manage app → Cloud logs and verify the latest commit/build activity.
- If the app still shows v0.1.7 or old output after the commit, use the workspace overflow menu → Reboot, or Manage app → overflow menu → Reboot app.
- After reboot, refresh the browser with Ctrl+F5 and run the regression product test (price, all features, shot list, and Creator Notes).
