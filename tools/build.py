"""Validate every exam's banks and build one page that holds them all.

Usage: python3 <plugin>/tools/build.py, from the folder that holds banks/

Writes
  dist/site/index.html + data.json   the page for the artifact
  dist/local.html                    the same page in one file; open it straight from disk
Both carry every bank found, local/ included. Exits non-zero, building nothing,
if any bank breaks a rule in tools/bank.py.
"""

import json
import sys
from collections import Counter
from pathlib import Path

from bank import STUDY, check, load, too_short_to_compare

TEMPLATE = Path(__file__).resolve().parent.parent / "app" / "index.html"
SLOT = '<script id="inline-data" type="application/json"></script>'


def inline(data) -> str:
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return f'<script id="inline-data" type="application/json">{text}</script>'


def summary(banks):
    for b in banks:
        qs = b["questions"]
        status = Counter(q.get("keyStatus", "unverified") for q in qs)
        untagged = sum(1 for q in qs if not q.get("group"))
        single = [q for q in qs if q.get("select", 1) == 1 and not too_short_to_compare(q["options"])]
        longest = sum(max(q["options"], key=lambda o: len(o["text"]))["label"] == q["answer"] for q in single)
        tell = f"  key is longest option {100 * longest // len(single)}%" if single else ""
        print(f"  {b['id']:<12} {len(qs):>3} questions  keys {dict(status)}  untagged {untagged}{tell}")


def coverage(exam, banks, below=4):
    counts = Counter(q.get("group") for b in banks for q in b["questions"])
    if not any(g for g in counts if g):
        print("  no question is tagged to a task group yet")
        return
    thin = [f"{g['id']} {g['name']} ({counts[g['id']]})"
            for d in exam["domains"] for g in d["groups"] if counts[g["id"]] < below]
    print(f"  task groups with fewer than {below} questions: " + ("; ".join(thin) or "none"))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    template = TEMPLATE.read_text(encoding="utf-8")
    if template.count(SLOT) != 1:
        sys.exit(f"{TEMPLATE} must contain the data slot exactly once")

    exams, errors = [], []
    for blueprint in sorted((STUDY / "banks").glob("*/exam.json")):
        exam, banks = load(blueprint.parent.name, include_local=True)
        errors += [f"{exam['id']}: {e}" for e in check(exam, banks)]
        exams.append({"exam": exam, "banks": banks})
    if not exams:
        sys.exit(f"no banks/<exam>/exam.json in {STUDY}")
    if errors:
        print("\n".join(errors))
        sys.exit(f"{len(errors)} problems; nothing built")
    exams.sort(key=lambda x: -sum(len(b["questions"]) for b in x["banks"]))
    data = {"exams": exams}

    site = STUDY / "dist" / "site"
    site.mkdir(parents=True, exist_ok=True)
    (site / "index.html").write_text(template, encoding="utf-8")
    (site / "data.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (STUDY / "dist" / "local.html").write_text(template.replace(SLOT, inline(data)), encoding="utf-8")

    for x in exams:
        print(f"{x['exam']['code']}: {sum(len(b['questions']) for b in x['banks'])} questions")
        summary(x["banks"])
        coverage(x["exam"], x["banks"])
    print(f"site  -> {site}\nlocal -> {STUDY / 'dist' / 'local.html'}")


if __name__ == "__main__":
    main()
