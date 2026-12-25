"""Run: python3 -m unittest discover tools"""

import ast
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from textkit import pdf_lines

TOOLS = Path(__file__).resolve().parent
UKRAINIAN = "Черга зберігає порядок."
# A parser run on lines given here, so its own output is tested without a source PDF.
PARSE = """import sys, {module}
{module}.pdf_lines = lambda pdf: {lines}
{module}.main("source.pdf", sys.argv[1])"""
PARSERS = {
    "parse_purcell": ["Scenario 1: T", "Questions 1.1", "Question 1.1 · Multiple choice · select ONE", "Domain 1 · X",
                      UKRAINIAN, "A. a", "B. b", "C. c", "D. d", "Answer Key & Rationales", "1.1 — Correct: A"],
    "parse_field_guide": ["Part 2 · Practice test", "Question 1 · T", UKRAINIAN, "A  a", "B  b",
                          "Part 3 · Answer key", "Question 1 Answer A · x"],
}


def left_to_the_system(path):
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if not isinstance(node, ast.Call):
            continue
        name = getattr(node.func, "attr", getattr(node.func, "id", None))
        keywords = {k.arg for k in node.keywords}
        if "encoding" not in keywords and (name in {"open", "read_text", "write_text"} or "text" in keywords):
            yield f"{path.name}:{node.lineno}"


def one_page_pdf():
    """One line: a Cyrillic letter, a middle dot and an em dash."""
    cmap = (b"begincmap 1 begincodespacerange <00> <FF> endcodespacerange "
            b"1 beginbfchar <41> <0416> endbfchar endcmap")
    text = b"BT /F1 12 Tf 72 720 Td (A \xb7 \x97) Tj ET"
    objects = [b"<</Type/Catalog/Pages 2 0 R>>", b"<</Type/Pages/Kids[3 0 R]/Count 1>>",
               b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]/Contents 4 0 R/Resources<</Font<</F1 5 0 R>>>>>>",
               b"<</Length %d>>stream\n%s\nendstream" % (len(text), text),
               b"<</Type/Font/Subtype/Type1/BaseFont/Helvetica/Encoding/WinAnsiEncoding/ToUnicode 6 0 R>>",
               b"<</Length %d>>stream\n%s\nendstream" % (len(cmap), cmap)]
    pdf, offsets = b"%PDF-1.4\n", []
    for n, body in enumerate(objects, 1):
        offsets.append(len(pdf))
        pdf += b"%d 0 obj\n%s\nendobj\n" % (n, body)
    table = b"".join(b"%010d 00000 n \n" % offset for offset in offsets)
    return pdf + b"xref\n0 %d\n0000000000 65535 f \n%strailer\n<</Size %d/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF\n" % (
        len(objects) + 1, table, len(objects) + 1, len(pdf))


class Encoding(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "Навчання"
        self.folder.mkdir()

    def write(self, name, text):
        path = self.folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def run_python(self, *args):
        result = subprocess.run([sys.executable, *map(str, args)], cwd=self.folder,
                                capture_output=True, encoding="utf-8", timeout=60,
                                env={**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONPATH": str(TOOLS)})
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_no_tool_leaves_the_encoding_to_the_system(self):
        self.assertEqual([at for path in sorted(TOOLS.glob("*.py")) for at in left_to_the_system(path)], [])

    def test_shuffles_a_ukrainian_bank_under_a_ukrainian_path(self):
        question = {"id": "q-1", "options": [{"label": x, "text": UKRAINIAN} for x in "ABCD"], "answer": "A"}
        bank = self.write("bank.json", json.dumps({"questions": [question]}, ensure_ascii=False))
        self.assertIn("Навчання", self.run_python(TOOLS / "shuffle_options.py", bank))
        self.assertIn(UKRAINIAN, bank.read_text(encoding="utf-8"))

    def test_imports_a_ukrainian_quiz_page_under_a_ukrainian_path(self):
        self.write("banks/cca-f/exam.json", json.dumps({"domains": [{"n": 1, "name": "Graphs"}]}))
        question = {"id": "q-1", "domain": "Graphs", "situation": UKRAINIAN, "text": "?",
                    "options": [{"label": "A", "text": "BFS"}], "answer": "A"}
        memo = json.dumps({"title": "Граф", "questions": [question]}, ensure_ascii=False)
        page = self.write("page.html", f'<script id="memo-data" type="application/json">{memo}</script>')
        out = self.folder / "host.json"
        self.assertIn("Навчання", self.run_python(TOOLS / "import_memo.py", out, page))
        self.assertIn(UKRAINIAN, out.read_text(encoding="utf-8"))

    def test_parses_ukrainian_to_a_ukrainian_path(self):
        for module, lines in PARSERS.items():
            with self.subTest(module):
                out = self.folder / f"{module}.json"
                self.assertIn("Навчання", self.run_python("-c", PARSE.format(module=module, lines=ascii(lines)), out))
                self.assertIn(UKRAINIAN, out.read_text(encoding="utf-8"))

    @unittest.skipUnless(shutil.which("pdftotext"), "needs pdftotext")
    def test_keeps_the_text_of_a_pdf(self):
        pdf = self.folder / "page.pdf"
        pdf.write_bytes(one_page_pdf())
        self.assertEqual("".join("".join(pdf_lines(pdf)).split()), "Ж·—")


if __name__ == "__main__":
    unittest.main()
