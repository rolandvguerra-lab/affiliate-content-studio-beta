# Changelog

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
