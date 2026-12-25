"""Run: python3 -m unittest discover tools"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parent / "check_rework.py"


def question(qid, options):
    return {"id": qid, "domain": 1, "select": 1, "text": "How many?",
            "options": [{"label": x, "text": t} for x, t in zip("ABCD", options)],
            "answer": "A", "why": {"en": "It is."}, "analysis": {}, "keyStatus": "unverified"}


def run(*parts):
    with tempfile.TemporaryDirectory() as folder:
        paths = [Path(folder) / f"part-{n}.json" for n in range(len(parts))]
        for path, part in zip(paths, parts):
            path.write_text(json.dumps(part, ensure_ascii=False), encoding="utf-8")
        return subprocess.run([sys.executable, str(CHECK), *map(str, paths)],
                              capture_output=True, encoding="utf-8", check=True, timeout=60,
                              env={**os.environ, "PYTHONIOENCODING": "cp1252"}).stdout


def check(*option_sets):
    return run({"questions": [question(f"q-{n}", options) for n, options in enumerate(option_sets)]})


class CheckingOptionLengths(unittest.TestCase):
    def test_very_short_options_are_not_flagged(self):
        self.assertIn("no problems", check(["7", "4", "12", "3"]))

    def test_very_short_options_give_no_length_cue(self):
        self.assertNotIn("length cue", check(*[["7", "4", "12", "3"]] * 8))

    def test_a_long_option_beside_short_ones_is_flagged(self):
        self.assertIn("spread more than 1.35x", check(["A queue of the open nodes", "7", "4", "3"]))

    def test_a_short_phrase_beside_a_word_is_flagged(self):
        self.assertIn("spread more than 1.35x", check(["Only in CI runs", "No", "No.", "Yes"]))

    def test_uneven_long_options_are_flagged(self):
        options = ["It visits level by level", "It sorts the edges", "It hashes each node once", "It recurses"]
        self.assertIn("spread more than 1.35x", check(options))


class CheckingUkrainian(unittest.TestCase):
    def test_prints_a_ukrainian_finding_where_the_console_encoding_cannot(self):
        part = question("q-0", ["7", "4", "12", "3"])
        part["why"]["ua"] = "Варіант B хибний: список порожній."
        self.assertIn("Варіант B", run({"questions": [part]}))


class CheckingAgainstTheOriginal(unittest.TestCase):
    ORIGINAL = {"questions": [question("q-0", ["7", "4", "12", "3"])]}

    def test_reordered_options_are_not_replaced(self):
        reordered = {"questions": [question("q-0", ["3", "12", "4", "7"])]}
        self.assertIn("no problems", run(reordered, self.ORIGINAL))

    def test_an_unlisted_replacement_is_flagged(self):
        rewritten = {"questions": [question("q-0", ["7", "4", "12", "5"])]}
        self.assertIn("option replaced but not listed", run(rewritten, self.ORIGINAL))

    def test_a_listed_replacement_passes(self):
        rewritten = {"questions": [question("q-0", ["7", "4", "12", "5"])],
                     "replaced": [{"id": "q-0", "from": "3", "to": "5"}]}
        self.assertIn("no problems", run(rewritten, self.ORIGINAL))


if __name__ == "__main__":
    unittest.main()
