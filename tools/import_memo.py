"""Convert the CCA-F "Host memos" quiz pages into one bank for the cca-f exam.

Usage: python3 tools/import_memo.py <out.json> <page.html> [<page.html> ...]
       e.g. python3 tools/import_memo.py local/host-memos.json <saved quiz pages>.html

Each page carries its questions in <script id="memo-data" type="application/json">.
Domains are matched by name against banks/cca-f/exam.json; task groups are left
untagged, since the pages record none.
"""

import json
import re
import sys
from pathlib import Path

from bank import STUDY

DATA = re.compile(r'<script id="memo-data" type="application/json">(.*?)</script>', re.S)
CARRIED = ("why", "analysis", "concept", "readingTip", "aside", "keyNote", "difficulty")


def question(q, domain_of):
    answer = q["answer"]
    out = {
        "id": q["id"],
        "domain": domain_of[q["domain"]],
        "select": len(answer) if isinstance(answer, list) else 1,
        "situation": q["situation"],
        "text": q["text"],
        "options": [{"label": o["label"], "text": o["text"]} for o in q["options"]],
        "answer": answer,
        "keyStatus": q.get("keyStatus", "unverified"),
    }
    out.update({k: q[k] for k in CARRIED if q.get(k)})
    if q.get("suppliedKey") not in (None, answer):
        out["suppliedKey"] = q["suppliedKey"]
    return out


def main(out_path, pages):
    sys.stdout.reconfigure(encoding="utf-8")
    exam = json.loads((STUDY / "banks" / "cca-f" / "exam.json").read_text(encoding="utf-8"))
    domain_of = {d["name"]: d["n"] for d in exam["domains"]}
    batches, questions = [], []
    for page in pages:
        memo = json.loads(DATA.search(Path(page).read_text(encoding="utf-8")).group(1))
        batches.append(memo["title"])
        questions += [question(q, domain_of) for q in memo["questions"]]
    bank = {
        "id": "host-memos",
        "exam": "cca-f",
        "title": "Host memos (CCA-F quiz pages)",
        "source": {
            "author": "Not recorded",
            "license": "Not stated: the source pages credit no author or licence",
            "note": "Imported from the quiz pages " + "; ".join(batches) + ". keyStatus is carried from those pages, not re-checked here. Explanations are in English and Ukrainian.",
            "changes": "Each question keeps its own situation; a supplied key equal to the key is dropped.",
        },
        "scenarios": {},
        "questions": questions,
    }
    Path(out_path).write_text(json.dumps(bank, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(questions)} questions from {len(pages)} pages -> {out_path}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
