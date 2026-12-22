"""Local helper for Extranjería Navigator. No network access; no legal decisions.

Run from anywhere:
    python3 <skill-dir>/src/navigator.py <command> ...
or, from the skill folder:
    python3 -m src.navigator <command> ...
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import tempfile
import unicodedata
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "data" / "case.schema.json"
CHECKLISTS_PATH = ROOT / "data" / "checklists.json"
MESSAGES_PATH = ROOT / "locales" / "messages.json"
DOMAINS_PATH = ROOT / "sources" / "allowed-domains.txt"
DEFAULT_MAX_AGE_DAYS = 90

ACTIVE_MODULES = (
    "references/student-extension-granada.md",
    "references/nie-tie-granada.md",
    "references/arraigo-sociolaboral-granada.md",
    "locations/granada.md",
    "references/requerimiento-response.md",
    "references/student-after-filing.md",
    "references/student-studies-funds.md",
    "references/student-work.md",
    "references/after-graduation.md",
    "references/travel-during-extension.md",
    "references/denials-appeals.md",
)
# Background files that are not procedure placeholders.
SUPPORT_MODULES = ("references/README.md", "references/glossary.md", "references/current-regulatory-context.md")

GENERIC_CHECKLIST = [
    ["Identity document", "Confirm with authority"],
    ["Current status / visa / entry evidence", "Conditional"],
    ["Current official application form", "Confirm with authority"],
    ["Current fee and payment receipt", "Confirm with authority"],
    ["Procedure-specific supporting evidence", "Confirm with authority"],
    ["Translation / apostille / legalization", "Conditional; verify issuing country and document type"],
]


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def load_case(path: str | Path) -> dict:
    try:
        data = _load_json(Path(path))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"{path} is not valid JSON: {exc}")
    if not isinstance(data, dict):
        raise SystemExit(f"{path} must contain a JSON object")
    return data


# --------------------------------------------------------------------------
# Validation (a small JSON Schema subset, standard library only)
# --------------------------------------------------------------------------

_TYPES = {"string": str, "boolean": bool, "array": list, "object": dict, "null": type(None)}


def _check(schema: dict, value, where: str, errors: list[str]) -> None:
    types = schema.get("type")
    if types:
        allowed = [types] if isinstance(types, str) else types
        if not any(isinstance(value, _TYPES[t]) for t in allowed):
            errors.append(f"{where} must be {' or '.join(allowed)}")
            return
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{where} must be one of: {', '.join(map(str, schema['enum']))}")
    if isinstance(value, str):
        if len(value.strip()) < schema.get("minLength", 0):
            errors.append(f"{where} must not be empty")
        if schema.get("format") == "date":
            try:
                dt.date.fromisoformat(value)
            except ValueError:
                errors.append(f"{where} must use YYYY-MM-DD")
    if isinstance(value, dict):
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value or value[key] is None:
                errors.append(f"Missing required field: {where + '.' if where != 'case' else ''}{key}")
        for key, sub in value.items():
            if key in props:
                _check(props[key], sub, key if where == "case" else f"{where}.{key}", errors)
            elif schema.get("additionalProperties") is False:
                errors.append(f"Unknown field: {key}")
    if isinstance(value, list) and "items" in schema:
        for i, item in enumerate(value):
            _check(schema["items"], item, f"{where}[{i}]", errors)


def validate(case: dict) -> list[str]:
    errors: list[str] = []
    _check(_load_json(SCHEMA_PATH), case, "case", errors)
    return errors


def _require_valid(case: dict) -> None:
    errors = validate(case)
    if errors:
        print("Case validation failed:")
        for e in errors:
            print("- " + e)
        raise SystemExit(2)


# --------------------------------------------------------------------------
# Checklist
# --------------------------------------------------------------------------

def _age_days(date_text: str, today: dt.date | None = None) -> int | None:
    try:
        return ((today or dt.date.today()) - dt.date.fromisoformat(date_text)).days
    except ValueError:
        return None


def render_checklist(case: dict, today: dt.date | None = None, max_age_days: int = DEFAULT_MAX_AGE_DAYS) -> str:
    messages = _load_json(MESSAGES_PATH)
    lang = case.get("language", "en")
    notice = messages.get(lang, messages["en"])["legal_notice"]
    lists = _load_json(CHECKLISTS_PATH)
    procedure = case.get("procedure")
    spec = lists.get(procedure) if procedure else None

    out = ["# Working document checklist", "", f"> {notice}", ""]
    if lang in ("fr", "ar"):
        out += ["> The checklist below is maintained in English and Spanish only in this pilot.", ""]
    if spec:
        age = _age_days(spec["verified"], today)
        out += [f"**Procedure:** {spec['title']}  ",
                f"**Source:** {spec['source']} (via `{spec['module']}`), recorded as verified on {spec['verified']}.", ""]
        if age is None or age > max_age_days:
            out += [f"> ⚠️ This list was last verified {age if age is not None else '?'} days ago. "
                    "Re-check the official source before relying on it.", ""]
        items = spec["items"]
    else:
        out += ["> No maintained pilot checklist for this case"
                + (f" (procedure: {procedure})" if procedure else " (set `procedure` once it is identified)")
                + ". These are generic categories only; verify against the current official procedure.", ""]
        items = GENERIC_CHECKLIST
    out += [f"- [ ] **{name}** — {status}" for name, status in items]
    if spec and spec.get("reminders"):
        out += ["", "**Reminders from the dossier:**"] + [f"- {r}" for r in spec["reminders"]]
    out += ["", f"**Case objective:** {case.get('objective', '')}"]
    if procedure == "student_extension" and not case.get("initial_authorization_province"):
        out += ["", "**Missing fact:** which province granted the initial authorization? It decides where the extension is filed."]
    if case.get("application_state") == "denied" or procedure == "denial_or_notification":
        out += ["", "**Urgent:** " + messages.get(lang, messages["en"])["escalation"]]
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------
# Case log
# --------------------------------------------------------------------------

def _inside(path: Path, folder: Path) -> bool:
    try:
        path.resolve().relative_to(folder.resolve())
        return True
    except ValueError:
        return False


def case_log(path: str | Path, event: str, task: str | None = None, today: dt.date | None = None) -> None:
    """Append a dated event/task to a private local case JSON file."""
    p = Path(path)
    if _inside(p, ROOT):
        raise SystemExit("Refusing to write a case file inside the skill folder: keep private case files elsewhere "
                         "(for example ~/extranjeria-cases/), so they are never shared or committed with the skill.")
    if not event.strip():
        raise SystemExit("--event must not be empty")
    case = load_case(p)
    _require_valid(case)
    case.setdefault("case_log", []).append({
        "date": (today or dt.date.today()).isoformat(),
        "event": event.strip(),
        "task": task.strip() if task else None,
        "status": "open" if task else "logged",
    })
    _require_valid(case)
    # Write to a temporary file first so an interrupted write cannot corrupt the case file.
    fd, tmp = tempfile.mkstemp(dir=str(p.resolve().parent), prefix=".case-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(case, ensure_ascii=False, indent=2) + "\n")
        os.replace(tmp, p)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    print(f"Added case log entry to {p}. Keep this file private.")


# --------------------------------------------------------------------------
# Redacted document triage
# --------------------------------------------------------------------------

def fold(text: str) -> str:
    """Lower-case and remove accents/diacritics so 'Resolución' and 'RESOLUCION' match alike."""
    decomposed = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in decomposed if not unicodedata.combining(c))


TRIAGE_PATTERNS = {
    "possible_denial_or_refusal": r"\bdeneg\w*|\bdenieg\w*|desestim\w*|inadmi\w*|\brefus\w*|\breject\w*|رفض|مرفوض",
    "possible_appeal_or_remedy": r"\brecurso|\balzada|reposicion|contencioso|\bappeal|\brecours|طعن|استئناف|تظلم",
    "possible_request_for_documents": r"requerimiento|subsanacion|subsanar|aportar documentacion|additional documents|pieces complementaires|استكمال",
    "possible_case_closure": r"archivo del expediente|\barchiv\w*|desistimiento|caducidad|\bclosed\b|\bclassement\b",
    "possible_expulsion_or_removal": r"expulsion|devolucion|\bremoval\b|eloignement|ترحيل|طرد",
    "possible_formal_decision": r"resolucion|notificacion|\bdecision\b|notification|\bresuelvo\b|\bacuerda\b|اشعار|قرار",
}
MONTHS = (r"enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|setiembre|octubre|noviembre|diciembre|"
          r"january|february|march|april|may|june|july|august|september|october|november|december|"
          r"janvier|fevrier|mars|avril|mai|juin|juillet|aout|septembre|octobre|novembre|decembre")
DATE_PATTERNS = (
    r"\b\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}\b",
    r"\b(?:19|20)\d{2}-\d{2}-\d{2}\b",
    rf"\b\d{{1,2}}(?:\s+de)?\s+(?:{MONTHS})(?:\s+de)?\s+(?:19|20)\d{{2}}\b",
    rf"\b(?:{MONTHS})\s+\d{{1,2}},?\s+(?:19|20)\d{{2}}\b",
)
IDENTIFIER_PATTERNS = {
    "NIE": r"\b[XYZ][-\s]?\d{7}[-\s]?[A-Z]\b",
    "DNI": r"\b\d{8}[-\s]?[A-Z]\b",
    "IBAN": r"\bES\d{2}(?:\s?\d{4}){5}\b",
}


def triage(text: str) -> dict:
    folded = fold(text)
    found = [label for label, pat in TRIAGE_PATTERNS.items() if re.search(pat, folded)]
    dates = sorted({m.group(0) for pat in DATE_PATTERNS for m in re.finditer(pat, folded)})
    identifiers = {name: len(re.findall(pat, text.upper())) for name, pat in IDENTIFIER_PATTERNS.items()}
    return {"indicators": found, "dates": dates, "identifiers": {k: v for k, v in identifiers.items() if v}}


def document_triage(path: str | Path) -> None:
    """Lightweight triage of user-redacted text; no legal interpretation."""
    result = triage(Path(path).read_text(encoding="utf-8", errors="replace"))
    print("# Redacted document triage")
    print("> This is keyword-based triage, not document interpretation or legal advice.")
    if result["identifiers"]:
        kinds = ", ".join(f"{n} ({c})" for n, c in result["identifiers"].items())
        print(f"\n**Privacy warning:** the text appears to contain unredacted identifiers: {kinds}. "
              "They are not shown here. Redact them before sharing this text with anyone.")
    found = result["indicators"]
    print(f"\nPossible indicators: {', '.join(found) if found else 'No listed indicators detected.'}")
    print(f"Date-like strings found: {', '.join(result['dates']) if result['dates'] else 'None detected.'}")
    if found:
        print("\n**Action:** If this is an official notification, denial, request, appeal or removal-related document, "
              "seek prompt review by a qualified immigration lawyer. Do not rely on keyword detection to calculate a deadline.")
    print("\nDo not share unredacted passport numbers, NIEs, addresses, barcodes, signatures or third-party personal data.")


# --------------------------------------------------------------------------
# Source audit
# --------------------------------------------------------------------------

DATE_MARKER = re.compile(r"\*\*(?:Verification date|Last checked|Last verified):\*\*\s*(\d{4}-\d{2}-\d{2})")
URL_RE = re.compile(r"https?://[^\s)>\]|]+")


def allowed_domains(path: Path = DOMAINS_PATH) -> list[str]:
    return [line.strip().lower() for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")]


def _host_allowed(url: str, domains: list[str]) -> bool:
    host = (urlparse(url).hostname or "").lower()
    return any(host == d or host.endswith("." + d) for d in domains)


def audit(root: Path = ROOT, today: dt.date | None = None, max_age_days: int = DEFAULT_MAX_AGE_DAYS) -> tuple[list[str], int, int]:
    findings: list[str] = []
    domains = allowed_domains(root / "sources" / "allowed-domains.txt")
    for rel in ACTIVE_MODULES:
        p = root / rel
        if not p.is_file():
            findings.append(f"{rel}: active module is missing")
            continue
        text = p.read_text(encoding="utf-8")
        m = DATE_MARKER.search(text)
        if not m:
            findings.append(f"{rel}: missing verification-date metadata")
        else:
            age = _age_days(m.group(1), today)
            if age is None:
                findings.append(f"{rel}: verification date {m.group(1)} is not a valid date")
            elif age < 0:
                findings.append(f"{rel}: verification date {m.group(1)} is in the future")
            elif age > max_age_days:
                findings.append(f"{rel}: last verified {age} days ago (limit {max_age_days}); re-verify before use")
        urls = URL_RE.findall(text)
        if not urls:
            findings.append(f"{rel}: no official URL found")
        for url in urls:
            if not _host_allowed(url.rstrip(".,;"), domains):
                findings.append(f"{rel}: URL not on an allowed official domain: {url}")
        if "not yet verified" in text.lower():
            findings.append(f"{rel}: procedure content explicitly unverified")
    placeholders = [p for p in sorted((root / "references").glob("*.md"))
                    if f"references/{p.name}" not in ACTIVE_MODULES + SUPPORT_MODULES]
    for p in placeholders:
        head = p.read_text(encoding="utf-8")[:400].lower()
        if not any(marker in head for marker in ("needs_review", "not verified", "high-risk")):
            findings.append(f"references/{p.name}: placeholder module lacks a needs_review / not verified status")
    return findings, len(ACTIVE_MODULES), len(placeholders)


def source_audit(max_age_days: int = DEFAULT_MAX_AGE_DAYS, strict: bool = False) -> int:
    findings, active, placeholders = audit(max_age_days=max_age_days)
    print(f"Audited {active} active pilot reference/location files.")
    print(f"Placeholder modules checked for status labels: {placeholders}.")
    if findings:
        print("Review findings:")
        for f in findings:
            print("- " + f)
    else:
        print("No metadata issues found.")
    print("Note: this is a local metadata check; it does not fetch or validate URLs or legal content.")
    return 1 if (strict and findings) else 0


# --------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("validate-case", help="Check a case file against data/case.schema.json").add_argument("case")
    q = sub.add_parser("checklist", help="Print the working document checklist for a case")
    q.add_argument("case")
    q.add_argument("--max-age-days", type=int, default=DEFAULT_MAX_AGE_DAYS)
    q = sub.add_parser("case-log", help="Append a dated event (and optional task) to a private case file")
    q.add_argument("case")
    q.add_argument("--event", required=True)
    q.add_argument("--task")
    sub.add_parser("document-triage", help="Keyword triage of redacted plain text").add_argument("redacted_text")
    q = sub.add_parser("source-audit", help="Check pilot modules for dates, URLs and status labels")
    q.add_argument("--max-age-days", type=int, default=DEFAULT_MAX_AGE_DAYS)
    q.add_argument("--strict", action="store_true", help="Exit with status 1 if there are findings")
    args = p.parse_args(argv)

    if args.command == "source-audit":
        return source_audit(args.max_age_days, args.strict)
    if args.command == "document-triage":
        document_triage(args.redacted_text)
        return 0
    if args.command == "case-log":
        case_log(args.case, args.event, args.task)
        return 0
    case = load_case(args.case)
    _require_valid(case)
    if args.command == "validate-case":
        print("Case structure valid. This does not validate legal eligibility.")
    else:
        sys.stdout.write(render_checklist(case, max_age_days=args.max_age_days))
    return 0


if __name__ == "__main__":
    sys.exit(main())
