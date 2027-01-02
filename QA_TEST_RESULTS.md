# Affiliate Content Studio v0.1.8 — QA results

## Repository audit before patching

- Repository: `rolandvguerra-lab/affiliate-content-studio-beta`
- Default branch: `main`
- Application files were at the repository root / expected subfolders. No `affiliate-content-studio-v0.1.6-clean/` nested source directory was found.
- Root `app.py` and `src/generator.py` were fetched from GitHub. Their pre-patch blob SHAs were respectively `f088d309f8090dea16a03d76c2a7cdf8ef974e06` and `25ccfb397bf8333805d49550fc215720aedbeca8`.
- The pre-patch generator source did not contain `I-frame`, `listing check`, `kung kino-consider mo`, or `Sunod,` strings. Those strings appeared in historical docs/regression assertions only. The live screenshot's old `I-frame` output was therefore inconsistent with the current GitHub generator source and indicated a stale/wrong deployed build or deployment settings.
- `.streamlit/config.toml` was absent from the GitHub root and is included in this release.
- The old `UPLOAD_TO_GITHUB.md` and `GITHUB_UPDATE_v0.1.7.md` are obsolete and should be deleted from the repository after v0.1.8 is uploaded.

## Automated results

Commands run:

```bash
python -m compileall -q app.py src tests
python -m pytest -v
```

Result:

- Python compilation: passed.
- Pytest: **23 passed, 1 skipped**.
- 300 language/style/angle/tone combinations: passed.
- Price (`₱649 as of today`) appears in Script 3 and Caption 2 when supplied; blank price remains omitted.
- Every supplied feature appears in each script BODY.
- Prohibited Creator Notes phrases are removed from generated sections and re-sanitized in JSON/Markdown exports.
- Creator caveats appear in at least one script BODY and one caption.
- Feature-conflict cases are rejected with a clear error rather than emitted as a claim.
- Reset helper unit test passed.
- Streamlit `AppTest` reset check is included but was skipped in this environment because Streamlit is not installed in the test runner. Install `requirements-dev.txt` and rerun to execute it.

## Remaining validation

- Browser-level Streamlit AppTest has not yet been run in this environment.
- Streamlit Community Cloud's live runtime cannot be queried directly from this test run. Verify the `FREE BETA v0.1.8` fingerprint and Cloud logs after pushing the release.
- Creator Notes filtering is phrase-based, not semantic AI moderation. It cannot guarantee removal of every paraphrase or implied claim.
