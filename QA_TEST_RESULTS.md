# v0.1.7 QA test results

Date: 2027-01-02

## Automated checks

- `python -m compileall -q app.py src tests` — passed.
- `python -m pytest -q` — 17 passed.
- 300 language/style/angle/tone combinations — included in the pytest run.
- Reset helper — verified to clear all app-owned form fields, Creator notes, generated outputs, and dynamic output widget keys while preserving unrelated session state.
- JSON export — verified to preserve `₱` and quoted price/promo text and to omit raw Creator notes/restrictions.

## Environment limitation

The container used to run the code checks does not have Streamlit installed, so a Streamlit `AppTest` browser/UI smoke test could not be executed here. The deployed Streamlit Community Cloud instance should be smoke-tested after the v0.1.7 files are committed and rebuilt.
