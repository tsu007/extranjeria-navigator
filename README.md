# Extranjería Navigator

[![CI](https://github.com/tsu007/extranjeria-navigator/actions/workflows/ci.yml/badge.svg)](https://github.com/tsu007/extranjeria-navigator/actions/workflows/ci.yml)

A Claude Code skill that guides people through Spanish immigration paperwork, step by step and from official sources. It starts with Granada, and explains procedures in Spanish and English.

> **Not legal advice, and independent review is still needed.** No qualified immigration professional has reviewed this project. Rules, fees and forms change, so confirm everything with the competent authority or an *abogado/a de extranjería* before acting. Reviews and corrections are welcome.

## Example

> **You:** I am Moroccan. I started university in Madrid but now live in Granada. My student stay authorization is close to expiry and I need to extend it. Where do I apply?
>
> **Claude:** Probably not in Granada. A student stay extension is addressed to the Oficina de Extranjería of the **province that granted your initial authorization**, even if you have since moved.
>
> **Which province appears on your original favourable resolution?** You only need to read the province on it. Please don't share your NIE, passport number or the full document.
>
> *It then gives the filing window, explains that the TIE card is a separate step where you live, and lists its official sources.*

Shortened from a [test run on 21 December 2026](docs/test-run-v1.3.md), which has the full replies.

## What it covers

| Topic | Status |
|---|---|
| Student stay extension, NIE/TIE, arraigo sociolaboral (Granada) | Checked against official sources, with scenario runs |
| Answering a requerimiento, after filing, proof of studies and funds, student work, after graduation, travel during an extension, denials (orientation only) | Checked against official sources where possible. Points not confirmed in the BOE are marked. No scenario runs yet |
| Other procedures and provinces | Placeholders marked `needs_review`. Do not rely on them |

French and Arabic are planned, not verified.

## Install

```bash
git clone https://github.com/tsu007/extranjeria-navigator.git ~/.claude/skills/extranjeria-navigator
```

For a single project, put it in `.claude/skills/extranjeria-navigator/` instead. Then ask for it by name in Claude Code.

## What it won't do

- Promise that you qualify, or predict an outcome.
- Invent deadlines, fees, forms or appointment availability.
- Submit applications or contact authorities for you.
- Replace a lawyer. It refers you to one for denials, appeals, asylum, expulsion, detention, criminal records, minors, family separation, imminent deadlines or a disputed status.

## Command-line helper

Python 3.9+, no other packages. It works from any folder:

```bash
N=~/.claude/skills/extranjeria-navigator
python3 $N/src/navigator.py checklist $N/examples/sample_case.json
```

| Command | What it does |
|---|---|
| `validate-case FILE` | Checks a case file against the schema |
| `checklist FILE` | Prints the document checklist for the case's `procedure` |
| `case-log FILE --event "…" --task "…"` | Adds a dated event and an optional task to your case file |
| `document-triage FILE` | Finds notification, denial or appeal keywords and dates in **redacted plain text**. It does not read PDFs, check deadlines or identify legal remedies |
| `source-audit` | Flags dossiers older than 90 days and URLs outside the official domains. `--strict` exits with status 1 |

To get a specific checklist, set `procedure` in the case file to one of: `student_extension`, `tie_card`, `arraigo_sociolaboral`, `job_search_residence`, `return_authorization`.

**Keep your case private.** Copy `examples/sample_case.json` to a folder outside the skill, such as `~/extranjeria-cases/`. Never commit passport numbers, NIEs, addresses or personal documents to a public repository.

## Tests

```bash
python3 -m unittest discover -s tests
```

They check the tool and its files, **not legal correctness**. The scenario reviews in [`tests/`](tests/) are done by hand.

## Contributing

Corrections from people who work with these procedures help most. Open an issue or pull request naming the official source (BOE, Ministry sheet, Policía Nacional or Sede Electrónica) and the date you checked it. Never include personal case details.

See [SPECIFICATION.md](SPECIFICATION.md) for the design, [sources/](sources/) for the source register and [CHANGELOG.md](CHANGELOG.md) for changes.

## License

[MIT](LICENSE)
