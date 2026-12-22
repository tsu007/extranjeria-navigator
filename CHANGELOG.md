# Changelog

## V1.5 — 2026-12-22
- Added modules: after filing, studies and funds, student work, after graduation, travel during an extension.
- Rewrote `references/denials-appeals.md` as sourced orientation; lawyer referral stays mandatory.
- Added checklists and case types for job-search residence and return authorization.
- Recorded the 10-calendar-day rule for unopened electronic notices.

## V1.4 — 2026-12-22
- Added requerimiento triage, `references/requerimiento-response.md` and `templates/requerimiento-reply.md`; a document request is no longer handled as a denial.
- Added section 4a (public cover through work, private insurance) to the student-extension dossier and a matching checklist item.
- Added Social Security and time-limit guidance sources to the register and domain list; `source-audit` covers the new module.

## V1.3 — 2026-12-21
No new procedure, province or language. Legal content of the dossiers is unchanged except where noted.

### Fixed
- `data/case.schema.json` was invalid JSON (a literal `\n` after the closing brace).
- The schema allowed only `es`/`en` while the CLI and SKILL.md accepted four languages; all now accept `es`, `en`, `fr`, `ar`.
- `case-log` added a `case_log` field the schema forbade, so a logged case no longer matched its own schema. The field is now in the schema and entries are validated.
- `document-triage` missed unaccented or verb forms ("Resolucion", "DENEGAR", "se deniega") and written dates ("15 de marzo de 2026").
- Broken Markdown table in the `nie-tie-granada.md` verification log (rows with an extra column).
- Duplicate triage question in `student-extension-granada.md` (the initial-authorization province was asked twice); it is now asked first.
- The glossary and specification gave the same Arabic term for *estancia* and *residencia*, erasing a distinction the skill insists on.
- `sources/allowed-domains.txt` listed `fnmt.es` while the register uses `sede.fnmt.gob.es`, and omitted the EU portals the register cites.
- Removed shipped `__pycache__/*.pyc` files.

### Changed
- `validate-case` validates against the schema (types, enums, dates, unknown fields) instead of a hand-written subset.
- `checklist` prints the pilot dossier's evidence list for the case's `procedure` (new `data/checklists.json`, copied from the dossiers), the legal notice in the case language, a staleness warning, and a reminder when the initial-authorization province is missing. Other cases get the generic list, clearly labelled.
- `case-log` writes atomically and refuses to write inside the skill folder.
- `document-triage` warns about unredacted NIE/DNI/IBAN-like identifiers without printing them, and detects case-closure wording.
- `source-audit` now flags stale verification dates (default 90 days), URLs outside the official domain list, and placeholders without a status label, as the specification required; `--strict` for CI.
- The CLI runs from any folder (`python3 <skill>/src/navigator.py`).
- SKILL.md: language rule matches the pilot (FR/AR explained with a "not reviewed" note), a source-verification and freshness section, explicit behaviour for other provinces and procedures, first question per pilot procedure, references split into pilot dossiers, supporting files and unverified background, a note on free legal aid, and private case-file handling.
- New case fields: `procedure`, `initial_authorization_province`, `authorization_granted_before_2025_05_20`.

### Added
- Automated tests (`tests/test_navigator.py`, 22 tests, standard library).
- Operating principle 11: practical tips must come from a dossier or an opened official page, or be labelled as general experience. Added after the v1.3 test run found two unsourced tips; a matching negative test is in `tests/acceptance-cases.md`.

## V1.2 — 2026-12-21
- Added explicit student-extension intake question for the province that granted the initial authorization.
- Clarified that student-extension jurisdiction follows the initial-authorization province, even after a move; separated this from the subsequent TIE step at the competent police service for the applicant's place of residence.
- Added safe handling instructions for the one-month TIE deadline when appointment slots are unavailable; no claim that attempted booking suspends the deadline.
- Strengthened denial triage to request notification date and redacted operative/remedies sections before any further analysis.
- Added a manually scored three-case validation report plus TIE appointment-conflict regression case.
- No new procedure, language, or feature scope added.
