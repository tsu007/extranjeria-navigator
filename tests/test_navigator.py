"""Automated checks for the navigator CLI and the skill's files.

Run from the skill folder:  python3 -m unittest discover -s tests
These test structure and safety behaviour, not legal correctness: the legal
content still needs review against official sources (see tests/*.md).
"""
from __future__ import annotations

import datetime as dt
import io
import json
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src import navigator as nav  # noqa: E402

SAMPLE = ROOT / "examples" / "sample_case.json"


def case(**changes) -> dict:
    data = json.loads(SAMPLE.read_text(encoding="utf-8"))
    data.update(changes)
    return data


class FileIntegrityTests(unittest.TestCase):
    def test_all_json_files_parse(self):
        for path in ROOT.rglob("*.json"):
            with self.subTest(path=path.name):
                json.loads(path.read_text(encoding="utf-8"))

    def test_files_named_in_skill_md_exist(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        names = set(re.findall(r"`((?:references|locations|sources|templates|locales|data)/[\w./-]+)`", text))
        names |= {f"references/{n}" for n in re.findall(r"`([\w-]+\.md)`", text) if not n.startswith(("action", "document-checklist", "denial-triage"))}
        self.assertTrue(names)
        for name in sorted(names):
            with self.subTest(name=name):
                self.assertTrue((ROOT / name).is_file(), f"SKILL.md names a missing file: {name}")

    def test_markdown_tables_have_consistent_columns(self):
        for path in ROOT.rglob("*.md"):
            rows: list[tuple[int, int]] = []
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if line.startswith("|"):
                    rows.append((n, len(re.findall(r"(?<!\\)\|", line)) - 1))
                elif rows:
                    self._check_table(path, rows)
                    rows = []
            if rows:
                self._check_table(path, rows)

    def _check_table(self, path, rows):
        expected = rows[0][1]
        for n, cols in rows:
            self.assertEqual(cols, expected, f"{path.relative_to(ROOT)}:{n} has {cols} columns, header has {expected}")

    def test_no_stray_compiled_files(self):
        # Python's own __pycache__ is fine locally (and git-ignored); a .pyc anywhere else was shipped by hand.
        self.assertEqual([p for p in ROOT.rglob("*.pyc") if "__pycache__" not in p.parts], [])

    def test_locales_have_the_same_keys(self):
        messages = json.loads((ROOT / "locales" / "messages.json").read_text(encoding="utf-8"))
        keys = {lang: set(v) for lang, v in messages.items()}
        self.assertEqual(set(keys), {"es", "en", "fr", "ar"})
        self.assertEqual(len({frozenset(k) for k in keys.values()}), 1)

    def test_schema_languages_match_locales(self):
        schema = json.loads(nav.SCHEMA_PATH.read_text(encoding="utf-8"))
        messages = json.loads(nav.MESSAGES_PATH.read_text(encoding="utf-8"))
        self.assertEqual(set(schema["properties"]["language"]["enum"]), set(messages))

    def test_checklists_match_their_dossiers(self):
        lists = json.loads(nav.CHECKLISTS_PATH.read_text(encoding="utf-8"))
        procedures = set(json.loads(nav.SCHEMA_PATH.read_text(encoding="utf-8"))["properties"]["procedure"]["enum"])
        for key, spec in lists.items():
            if key.startswith("_"):
                continue
            with self.subTest(checklist=key):
                self.assertIn(key, procedures)
                module = ROOT / spec["module"]
                self.assertTrue(module.is_file())
                m = nav.DATE_MARKER.search(module.read_text(encoding="utf-8"))
                self.assertIsNotNone(m)
                self.assertEqual(spec["verified"], m.group(1), "checklist date differs from the dossier's verification date")


class ValidationTests(unittest.TestCase):
    def test_sample_is_valid(self):
        self.assertEqual(nav.validate(case()), [])

    def test_errors(self):
        errors = nav.validate({"language": "de", "objective": "", "minor_involved": "no",
                               "expiry_date": "21/12/2026", "surprise": 1})
        joined = "\n".join(errors)
        for expected in ("language must be one of", "objective must not be empty", "minor_involved must be boolean",
                         "expiry_date must use YYYY-MM-DD", "Unknown field: surprise"):
            self.assertIn(expected, joined)
        self.assertEqual(sum("objective" in e for e in errors), 1)
        self.assertIn("Missing required field: language", nav.validate({"objective": "x"}))

    def test_all_four_languages_accepted(self):
        for lang in ("es", "en", "fr", "ar"):
            self.assertEqual(nav.validate(case(language=lang)), [])


class ChecklistTests(unittest.TestCase):
    TODAY = dt.date(2026, 12, 22)

    def test_procedure_checklist_and_missing_province(self):
        out = nav.render_checklist(case(procedure="student_extension"), today=self.TODAY)
        self.assertIn("at least one year of validity", out)
        self.assertIn("province that granted the initial authorization", out)
        self.assertIn("Missing fact", out)
        out = nav.render_checklist(case(procedure="student_extension", initial_authorization_province="Madrid"), today=self.TODAY)
        self.assertNotIn("Missing fact", out)

    def test_generic_fallback_and_stale_warning(self):
        self.assertIn("generic categories only", nav.render_checklist(case(), today=self.TODAY))
        stale = nav.render_checklist(case(procedure="tie_card"), today=dt.date(2027, 6, 1))
        self.assertIn("Re-check the official source", stale)
        self.assertNotIn("Re-check", nav.render_checklist(case(procedure="tie_card"), today=self.TODAY))

    def test_notice_in_case_language_and_denial_escalation(self):
        out = nav.render_checklist(case(language="ar", application_state="denied"), today=self.TODAY)
        messages = json.loads(nav.MESSAGES_PATH.read_text(encoding="utf-8"))
        self.assertIn(messages["ar"]["legal_notice"], out)
        self.assertIn(messages["ar"]["escalation"], out)
        self.assertIn("maintained in English and Spanish only", out)


class CaseLogTests(unittest.TestCase):
    def test_appends_and_stays_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "case.json"
            path.write_text(SAMPLE.read_text(encoding="utf-8"), encoding="utf-8")
            with redirect_stdout(io.StringIO()):
                nav.case_log(path, "Submitted application", "Check receipt", today=dt.date(2026, 12, 21))
                nav.case_log(path, "Paid fee", today=dt.date(2026, 12, 22))
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(nav.validate(data), [])
            self.assertEqual([e["status"] for e in data["case_log"]], ["open", "logged"])
            self.assertEqual([p.name for p in Path(tmp).iterdir()], ["case.json"])  # no temp files left

    def test_refuses_inside_skill_and_invalid_case(self):
        with self.assertRaises(SystemExit):
            nav.case_log(SAMPLE, "x")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text('{"language": "de", "objective": "x"}', encoding="utf-8")
            with redirect_stdout(io.StringIO()), self.assertRaises(SystemExit):
                nav.case_log(path, "x")
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), {"language": "de", "objective": "x"})


class TriageTests(unittest.TestCase):
    def test_accents_and_case_do_not_matter(self):
        for text in ("Se acuerda DENEGAR la solicitud. Resolucion.", "Resolución: se deniega la autorización",
                     "Su solicitud ha sido desestimada"):
            with self.subTest(text=text):
                self.assertIn("possible_denial_or_refusal", nav.triage(text)["indicators"])

    def test_other_indicators(self):
        found = nav.triage("Requerimiento de subsanación. Contra esta resolución cabe recurso de reposición. "
                           "Se acuerda el archivo del expediente. Orden de expulsión.")["indicators"]
        for label in ("possible_request_for_documents", "possible_appeal_or_remedy", "possible_case_closure",
                      "possible_expulsion_or_removal", "possible_formal_decision"):
            self.assertIn(label, found)
        self.assertIn("possible_denial_or_refusal", nav.triage("تم رفض الطلب")["indicators"])
        self.assertEqual(nav.triage("Hello, see you tomorrow.")["indicators"], [])

    def test_dates(self):
        dates = nav.triage("Notificada el 15 de marzo de 2026 (15/03/2026), efectos 2026-04-01; reçu le 3 avril 2026.")["dates"]
        for d in ("15 de marzo de 2026", "15/03/2026", "2026-04-01", "3 avril 2026"):
            self.assertIn(d, dates)

    def test_identifier_warning_without_echo(self):
        result = nav.triage("NIE X1234567L, DNI 12345678Z, IBAN ES91 2100 0418 4502 0005 1332")
        self.assertEqual(result["identifiers"], {"NIE": 1, "DNI": 1, "IBAN": 1})
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "t.txt"
            p.write_text("Denegada. NIE X1234567L", encoding="utf-8")
            buf = io.StringIO()
            with redirect_stdout(buf):
                nav.document_triage(p)
            self.assertIn("Privacy warning", buf.getvalue())
            self.assertNotIn("X1234567L", buf.getvalue())


class SourceAuditTests(unittest.TestCase):
    def test_repository_passes_on_its_verification_date(self):
        findings, active, _ = nav.audit(today=dt.date(2026, 12, 22))
        self.assertEqual(findings, [])
        self.assertEqual(active, 11)

    def test_flags_stale_and_bad_urls(self):
        findings, _, _ = nav.audit(today=dt.date(2027, 6, 1))
        self.assertTrue(any("days ago" in f for f in findings))
        with tempfile.TemporaryDirectory() as tmp:
            fake = Path(tmp)
            for rel in nav.ACTIVE_MODULES + ("sources/allowed-domains.txt",):
                (fake / rel).parent.mkdir(parents=True, exist_ok=True)
                (fake / rel).write_text((ROOT / rel).read_text(encoding="utf-8"), encoding="utf-8")
            (fake / "references" / "random.md").write_text("# Some route\nNo status here.\n", encoding="utf-8")
            dossier = fake / nav.ACTIVE_MODULES[0]
            dossier.write_text(dossier.read_text(encoding="utf-8") + "\nSee https://some-gestoria.example.com/tips\n", encoding="utf-8")
            findings, _, _ = nav.audit(root=fake, today=dt.date(2026, 12, 21))
            self.assertTrue(any("some-gestoria.example.com" in f for f in findings))
            self.assertTrue(any("random.md" in f for f in findings))

    def test_cli_exit_codes(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(nav.main(["validate-case", str(SAMPLE)]), 0)
            self.assertEqual(nav.main(["source-audit", "--max-age-days", "100000"]), 0)
            self.assertEqual(nav.main(["source-audit", "--max-age-days", "-1", "--strict"]), 1)


if __name__ == "__main__":
    unittest.main()
