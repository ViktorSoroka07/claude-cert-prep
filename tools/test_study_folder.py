"""Run: python3 -m unittest discover tools"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BUILD = Path(__file__).resolve().parent / "build.py"
EXAM = {"id": "algo", "code": "ALGO", "title": "Algorithms", "format": {"items": 10, "minutes": 20},
        "domains": [{"n": 1, "name": "Graphs", "weight": 100, "groups": [{"id": "1.1", "name": "Traversal"}]}]}
BANK = {"id": "mine", "exam": "algo", "title": "Mine", "scenarios": {},
        "source": {"author": "me", "license": "own work"},
        "questions": [{"id": "m-1", "domain": 1, "group": "1.1", "text": "Which visits level by level?",
                       "options": [{"label": x, "text": t} for x, t in zip("ABCD", ["BFS", "DFS", "Sort", "Hash"])],
                       "answer": "A", "why": {"en": "A queue keeps the order of discovery."}}]}


def build(folder):
    return subprocess.run([sys.executable, str(BUILD)], cwd=folder, capture_output=True, encoding="utf-8", timeout=60,
                          env={**os.environ, "PYTHONIOENCODING": "cp1252"})


class BuildInAStudyFolder(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def add_bank(self, bank, exam=EXAM):
        exam_dir = self.folder / "banks" / "algo"
        exam_dir.mkdir(parents=True)
        (exam_dir / "exam.json").write_text(json.dumps(exam), encoding="utf-8")
        (exam_dir / "mine.json").write_text(json.dumps(bank), encoding="utf-8")

    def add_ukrainian(self, texts):
        (self.folder / "banks" / "algo" / "mine.ua.json").write_text(json.dumps(texts, ensure_ascii=False), encoding="utf-8")

    def test_counts_no_longest_key_among_very_short_options(self):
        self.add_bank(BANK)
        self.assertNotIn("longest option", build(self.folder).stdout)

    def test_builds_the_page_from_the_banks_in_the_current_folder(self):
        self.add_bank(BANK)
        result = build(self.folder)
        self.assertEqual(result.returncode, 0, result.stderr)
        exams = json.loads((self.folder / "dist" / "site" / "data.json").read_text(encoding="utf-8"))["exams"]
        self.assertEqual([x["exam"]["id"] for x in exams], ["algo"])

    def test_builds_a_bank_that_has_no_scenarios(self):
        self.add_bank({k: v for k, v in BANK.items() if k != "scenarios"})
        result = build(self.folder)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_refuses_a_question_naming_a_scenario_the_bank_does_not_have(self):
        question = {**BANK["questions"][0], "scenario": "s1"}
        self.add_bank({**{k: v for k, v in BANK.items() if k != "scenarios"}, "questions": [question]})
        result = build(self.folder)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("m-1: unknown scenario s1", result.stdout)

    def test_refuses_a_question_whose_text_the_page_could_not_show(self):
        question = {("question" if k == "text" else k): v for k, v in BANK["questions"][0].items()}
        self.add_bank({**BANK, "questions": [question]})
        result = build(self.folder)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("m-1: missing text", result.stdout)

    def test_refuses_a_blueprint_without_the_pace_the_page_needs(self):
        self.add_bank(BANK, {k: v for k, v in EXAM.items() if k != "format"})
        result = build(self.folder)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("exam.json: format needs items and minutes", result.stdout)

    def test_adds_the_ukrainian_kept_beside_a_bank(self):
        question = {**BANK["questions"][0], "analysis": {"B": {"en": "It goes deep first."}}}
        self.add_bank({**BANK, "questions": [question]})
        self.add_ukrainian({"m-1": {"why": "Черга зберігає порядок.", "analysis": {"B": "Іде спершу вглиб."}}})
        result = build(self.folder)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        exam = json.loads((self.folder / "dist" / "site" / "data.json").read_text(encoding="utf-8"))["exams"][0]
        built = exam["banks"][0]["questions"][0]
        self.assertEqual(built["why"], {"en": "A queue keeps the order of discovery.", "ua": "Черга зберігає порядок."})
        self.assertEqual(built["analysis"]["B"], {"en": "It goes deep first.", "ua": "Іде спершу вглиб."})

    def test_builds_ukrainian_in_a_folder_the_console_cannot_spell(self):
        self.folder = self.folder / "Навчання"
        self.add_bank(BANK)
        self.add_ukrainian({"m-1": {"why": "Черга зберігає порядок."}})
        result = build(self.folder)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Навчання", result.stdout)
        for page in "site/data.json", "local.html":
            self.assertIn("Черга зберігає порядок.", (self.folder / "dist" / page).read_text(encoding="utf-8"))

    def test_refuses_ukrainian_for_text_the_bank_does_not_have(self):
        self.add_bank(BANK)
        for unknown, name in ({"m-9": {"why": "Черга."}}, "m-9"), ({"m-1": {"concept": "Черга."}}, "m-1: concept"):
            with self.subTest(name):
                self.add_ukrainian(unknown)
                result = build(self.folder)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(f"mine.ua.json: {name}", result.stderr)

    def test_says_where_it_looked_when_the_folder_has_no_exam(self):
        result = build(self.folder)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no banks/<exam>/exam.json", result.stderr)


if __name__ == "__main__":
    unittest.main()
