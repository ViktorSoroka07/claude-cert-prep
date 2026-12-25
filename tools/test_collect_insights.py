"""Run: python3 -m unittest discover tools"""

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

COLLECT = Path(__file__).resolve().parent / "collect_insights.py"
NOW = "2026-03-10T12:00:00+00:00"
RULE = "─" * 45


def row(text, at="2026-03-09T10:00:00.000Z", project="bakery", kind="assistant"):
    body = f"Done.\n\n`★ Insight {RULE}`\n{text}\n`{RULE}`\n\nNext step."
    return {"type": kind, "timestamp": at, "cwd": f"/work/{project}",
            "message": {"content": [{"type": "text", "text": body}]}}


class CollectInsights(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.projects = Path(tmp.name) / "projects"
        self.digests = Path(tmp.name) / "digests"
        self.projects.mkdir()
        self.digests.mkdir()

    def add_session(self, name, *rows):
        path = self.projects / f"{name}.jsonl"
        path.parent.mkdir(exist_ok=True)
        path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        written = datetime.fromisoformat(NOW).timestamp()
        os.utime(path, (written, written))

    def collect(self, *args):
        return subprocess.run(
            [sys.executable, str(COLLECT), "--projects", str(self.projects), "--digests", str(self.digests),
             "--now", NOW, *args], capture_output=True, encoding="utf-8", timeout=60,
            env={**os.environ, "PYTHONIOENCODING": "cp1252"})

    def test_lists_the_lesson_without_the_reply_around_it(self):
        self.add_session("a", row("Let the dough rest before shaping it."))
        out = self.collect().stdout
        self.assertIn("bakery\nLet the dough rest before shaping it.", out)
        self.assertNotIn("Next step", out)

    def test_lists_a_lesson_once_when_a_resumed_session_repeats_it(self):
        self.add_session("a", row("Rest the dough."))
        self.add_session("b", row("Rest the dough."))
        self.assertEqual(self.collect().stdout.count("Rest the dough."), 1)

    def test_leaves_out_an_old_lesson_copied_into_a_session_of_this_week(self):
        self.add_session("a", row("Rest the dough."))
        self.add_session("b", row("Rest the dough.", at="2026-01-05T10:00:00.000Z"))
        self.assertNotIn("Rest the dough.", self.collect().stdout)

    def test_ignores_an_insight_a_tool_or_the_person_quoted(self):
        self.add_session("a", row("Quoted only.", kind="user"))
        self.assertIn("0 different insights", self.collect().stdout)

    def test_leaves_out_a_lesson_a_saved_digest_already_showed(self):
        self.add_session("a", row("Rest the dough."), row("Weigh the flour."))
        lesson = re.search(r"\[(\w+)\][^\n]*\nRest the dough", self.collect().stdout).group(1)
        (self.digests / "2026-03-03.md").write_text(f"## 1. Rest\n<!-- lesson {lesson} -->\n", encoding="utf-8")
        out = self.collect().stdout
        self.assertNotIn("Rest the dough.", out)
        self.assertIn("Weigh the flour.", out)
        self.assertIn("1 already shown", out)

    def test_gives_a_quiet_project_a_place_beside_a_busy_one(self):
        self.add_session("bakery/a", *[row(f"Busy lesson {word}.") for word in ("one", "two", "three", "four")])
        self.add_session("garden/a", row("Prune 12 roses in early spring.", project="garden"))
        self.assertIn("Prune 12 roses", self.collect("--limit", "2").stdout)

    def test_counts_the_folders_one_project_worked_in_as_one_project(self):
        self.add_session("bakery/a", *[row(f"Busy lesson {n}.", project=f"bakery-copy-{n}") for n in "abcd"])
        self.add_session("garden/a", row("Prune 12 roses in early spring.", project="garden"))
        self.assertIn("Prune 12 roses", self.collect("--limit", "2").stdout)

    def test_skips_an_insight_heading_with_nothing_under_it(self):
        self.add_session("a", row(""), row("Rest the dough."))
        self.assertIn("1 different insights", self.collect().stdout)

    def test_prefers_a_lesson_that_does_not_lean_on_the_projects_own_names(self):
        self.add_session("a", row("Set `oven_temp` in `src/oven.py` to 230."), row("Heat the oven before the dough."))
        out = self.collect("--limit", "1").stdout
        self.assertIn("Heat the oven", out)
        self.assertNotIn("oven_temp", out)

    def test_prints_any_script_where_the_console_encoding_cannot(self):
        self.add_session("a", row("Тісто має відпочити."))
        self.assertIn("Тісто має відпочити.", self.collect().stdout)

    def test_says_how_much_it_read_when_there_is_no_insight(self):
        self.add_session("a", {"type": "assistant", "message": {"content": []}})
        self.assertIn("1 session files, 0 different insights", self.collect().stdout)

    def test_says_where_it_looked_when_there_are_no_session_files(self):
        self.projects.rmdir()
        result = self.collect()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(str(self.projects), result.stderr)


if __name__ == "__main__":
    unittest.main()
