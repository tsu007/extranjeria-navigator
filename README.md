# Extranjería Navigator

[![CI](https://github.com/tsu007/extranjeria-navigator/actions/workflows/ci.yml/badge.svg)](https://github.com/tsu007/extranjeria-navigator/actions/workflows/ci.yml)

A multilingual, source-first procedural navigator for people dealing with Spanish immigration and related administrative paperwork.

**Release focus:** Granada pilot · Spanish source language + English explanations (V1.5).  
**Long-term scope:** Spain-wide · Spanish / English / French / Arabic.  
**V1 verified procedures:** student authorization extension, NIE/TIE documentation, and arraigo sociolaboral.  
**V1.4–V1.5 additions (source-checked, not yet independently reviewed):** answering a requerimiento, after filing, proof of studies and funds, student work, after graduation, travel during an extension, and denials (orientation only).

> **Independent review needed.** The V1.4–V1.5 modules were checked against official sources where possible, but no qualified immigration professional has reviewed them. Points not confirmed in the BOE are marked in each module. Confirm everything with the competent authority or a lawyer before relying on it. Reviews and corrections are welcome.

> This project provides procedural information, not legal advice. It does not create an attorney-client relationship and cannot replace advice from a qualified Spanish immigration lawyer (abogado/a de extranjería) or confirmation from the competent administration.

## What is included

- A Claude Code skill router (`SKILL.md`).
- A case-intake schema and structured case record.
- A source register with official Spanish legal and administrative entry points.
- Topic reference modules and provincial/local research framework.
- Basic locale/disclaimer strings; maintained procedural guidance is Spanish/English only in this pilot, plus a document checklist.
- Safety, escalation, source-verification and freshness policies.
- A Python standard-library CLI for case validation, checklist generation and source-status auditing.
- Sample case data, clearly marked fictional.

## Important legal-maintenance note

Spanish immigration law and administrative procedures change. The first verified release is intentionally limited to three procedures and the Granada local layer; V1.4–V1.5 add modules around the student extension. Other routes and provinces remain `needs_review`; the project does **not** claim that every route, fee, deadline, form, or local office detail has been verified. Before using a procedure-specific answer, verify the current consolidated legal text, transitional provisions, current official procedure page, form and fee with the competent authority. Each maintained procedure should record its last verification date and source URLs.

Royal Decree 1155/2024 approved the current Immigration Regulation and entered into force on 20 May 2025, subject to its provisions and transitional rules. Always check the consolidated BOE text and later amendments rather than relying on this summary.

## Quick start

Python 3.9+; no third-party packages required. The helper works from any folder:

```bash
N=~/.claude/skills/extranjeria-navigator/src/navigator.py
python3 $N validate-case examples/sample_case.json
python3 $N checklist examples/sample_case.json
python3 $N source-audit
python3 $N case-log ~/extranjeria-cases/my-case.json --event "Submitted application" --task "Check receipt"
python3 $N document-triage redacted-notification.txt
```

To create a private case file, copy `examples/sample_case.json` to a folder **outside** the skill (for example `~/extranjeria-cases/`) and replace the fictional values. Set `procedure` (`student_extension`, `tie_card`, `arraigo_sociolaboral`, `job_search_residence`, `return_authorization`) to get that dossier's checklist. `case-log` refuses to write inside the skill folder, so personal data is never shared or committed with it. Do not commit personal documents, passport numbers, NIEs, addresses, or sensitive case details to a public repository.

## Tests

The latest scenario run, with replies, scorecards and open review points, is in [docs/test-run-v1.3.md](docs/test-run-v1.3.md). It still needs review by a qualified immigration professional.

```bash
python3 -m unittest discover -s tests
```

The automated tests cover the CLI and file integrity: JSON validity, schema and locale consistency, checklists matching their dossiers, table formatting, files named in `SKILL.md`, source-audit freshness and domain checks. They do **not** test legal correctness. The scenario reviews in `tests/acceptance-cases.md` and `tests/three-case-validation.md` remain manual.

## Suggested Claude Code installation

```bash
git clone https://github.com/tsu007/extranjeria-navigator.git ~/.claude/skills/extranjeria-navigator
```

Or copy this project directory into a Claude Code skill directory, for example:

- User-level: `~/.claude/skills/extranjeria-navigator/`
- Project-level: `.claude/skills/extranjeria-navigator/`

Then invoke it explicitly in Claude Code. The skill is not designed to run on every prompt.

## Product boundaries

This is a navigation aid, not an automated legal decision system. It must not:
- guarantee eligibility or outcomes;
- invent deadlines, fees, forms, appointment availability or office practices;
- infer a legal route from incomplete facts;
- submit applications or contact authorities;
- draft or recommend an appeal strategy without highlighting the need for qualified legal review;
- treat an administrative portal, a forum post or a private website as a substitute for legislation.

For denials, appeals, asylum/international protection, expulsion, detention, criminal-record complications, minors, family separation, imminent deadlines, or disputed status, escalate to qualified legal assistance promptly.

## Advanced local helpers

- `case-log` appends a dated event and optional open task to the supplied local JSON case file, then re-validates it. It writes atomically and refuses paths inside the skill folder. Keep that file private and out of version control.
- `document-triage` scans **redacted plain text only** for selected notification/denial/appeal/closure keywords and date-like strings (numeric, ISO, and Spanish/English/French written dates), with or without accents. It warns, without printing them, if NIE/DNI/IBAN-like identifiers remain. It does not interpret PDFs, verify deadlines, or determine legal remedies. It is a prompt for human review, not a legal classifier.
- `source-audit` checks each pilot dossier for a verification date (flagging dossiers older than 90 days, or `--max-age-days`), official URLs on the domains in `sources/allowed-domains.txt`, and placeholder status labels. `--strict` exits with status 1 on findings.


## Release status and scope discipline

- Pilot jurisdiction: Granada, Andalucía.
- Verified modules: student authorization extension; NIE/TIE distinction and TIE card process; arraigo sociolaboral.
- Added in V1.4–V1.5: seven student-journey and notification modules. Points not confirmed in the BOE are marked in each module and in `sources/verification-log.md`. No scenario run has been done on them yet.
- Other topic files are placeholders and must not be used as authoritative procedural guidance.
- User-facing procedural explanations: Spanish and English only in this release. French and Arabic are roadmap languages, not verified translations yet.
- The three core scenarios and TIE appointment-conflict regression are manually scored in `tests/three-case-validation.md`. These are specification-level tests, not automated live Claude Code runs.
- Coverage was expanded in V1.4–V1.5 before independent review. The new modules, and actual skill transcripts using them, still need to be independently reviewed to confirm the routing and legal explanations.

## Contributing

Corrections from people who work with Spanish immigration procedures are the most valuable contribution. Open an issue or pull request that names the official source (BOE, Ministry information sheet, Policía Nacional or Sede Electrónica page) and the date you checked it. Never include personal case details. Run `python3 -m unittest discover -s tests` before a pull request.

## License

[MIT](LICENSE). The licence covers this project's text and code. It does not make any statement in it legal advice.
