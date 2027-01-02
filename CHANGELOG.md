# Changelog

## v0.1.8 — Live-build verification and Creator Notes filter hotfix

- Added the visible `FREE BETA v0.1.8` fingerprint to distinguish the fixed deployment from the previous build.
- Added `sanitize_creator_pack()` to remove sentences/clauses matching prohibited Creator Notes phrases across hooks, scripts, shot list, captions, CTAs, and hashtags.
- Re-applies Creator Notes filtering to JSON and Markdown exports, including user-edited content; raw Creator Notes remain excluded from the exported brief.
- Rejects a supplied verified feature that directly conflicts with a Creator Notes restriction instead of silently generating around a prohibited/unverified claim.
- Made the supplied Price / promo text more natural while preserving the exact amount/string in Script 3 and Caption 2; blank price remains omitted.
- Kept complete feature coverage in all three script BODY sections with mid-sentence casing normalization.
- Kept practical B-roll/close-up directions and supplied-feature overlays; does not invent hardware or functionality.
- Added regression coverage for export sanitization and a Streamlit `AppTest` reset check.
- Added `.streamlit/config.toml` to the repository layout and deployment package.

## v0.1.7 — Feature coverage, price handling, Creator notes, and UI polish

- Replaced `I-frame` wording with clear B-roll, close-up, product-detail, packaging-callout, and spec-overlay instructions.
- Ensured all supplied verified features appear in Script 1, Script 2, and Script 3 BODY sections; added mid-sentence casing normalization while preserving acronyms.
- Included supplied Price / promo text in Script 3 and Caption 2 only when non-empty; preserved peso signs and quotation marks for JSON/Markdown export.
- Improved Creator notes classification for explicit caveat/limitation and claims-to-avoid labels, compound limitations, and contrastive prohibition clauses.
- Added prohibited-term validation across all generated sections, including hashtags, before display/export.
- Removed raw Creator notes from JSON Export so internal claim restrictions are not exposed in the downloaded brief. Caveats remain in creator-facing copy.
- Varied Taglish hooks, scripts, captions, and CTAs while keeping claims factual and non-promissory.
- Constrained desktop content width, improved responsive spacing, clarified the verified-feature placeholder, and made Reset / New product clear all app-owned fields and generated widget values.
- Retained the existing factual-review and publishing reminder.

## v0.1.6 — Creator-ready copy quality pass

- Added Creator notes classification: caveats are separated from strict negative constraints and no-personal-experience context.
- Added a prompt contract through `build_generation_prompt()` for a future LLM backend; hosted generation remains deterministic templates.
- Added text and item deduplication before output validation.
- Removed sequential transition openers and repeated tone prefixes.
- Rebuilt hooks, scripts, captions, and CTAs to be more standalone and conversational.
- Surfaced product caveats in at least one script body and one caption.
- Reworked shot lists to contain filming actions and optional on-screen text rather than internal compliance instructions.
- Added prohibited-claim conflict checks.
- Clarified the verified-feature textarea and Creator notes helper text.
