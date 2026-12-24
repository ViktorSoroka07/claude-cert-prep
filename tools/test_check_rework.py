"""Run: python3 -m unittest discover tools"""

import json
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


def check(*option_sets):
    questions = [question(f"q-{n}", options) for n, options in enumerate(option_sets)]
    with tempfile.TemporaryDirectory() as folder:
        part = Path(folder) / "part.json"
        part.write_text(json.dumps({"questions": questions}))
        return subprocess.run([sys.executable, str(CHECK), str(part)],
                              capture_output=True, text=True, check=True, timeout=60).stdout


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


if __name__ == "__main__":
    unittest.main()
