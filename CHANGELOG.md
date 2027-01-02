# Changelog

## v0.1.6 — Creator-ready copy quality pass

- Added Creator Notes classification: caveats are separated from strict negative constraints and no-personal-experience context.
- Added a prompt contract through `build_generation_prompt()` for a future LLM backend; hosted generation remains deterministic templates.
- Added text and item deduplication before output validation.
- Removed sequential transition openers and repeated tone prefixes.
- Rebuilt hooks, scripts, captions, and CTAs to be more standalone and conversational.
- Surfaced product caveats in at least one script body and one caption.
- Reworked shot lists to contain filming actions and optional on-screen text rather than internal compliance instructions.
- Added prohibited-claim conflict checks.
- Clarified the verified-feature textarea and Creator Notes helper text.
