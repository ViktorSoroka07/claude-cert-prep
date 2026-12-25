"""Parse a community "CCDV-P Field Guide" practice-test PDF into a local bank JSON.

The guide carries no licence that allows redistribution, so the output belongs
in local/, which git ignores and the published build never reads.

The author is read from the guide's own page footer, so the bank credits whoever
wrote the copy being parsed.

Usage: python3 tools/parse_field_guide.py <field-guide.pdf> <out.json>
"""

import json
import re
import sys
from pathlib import Path

from textkit import drop, join, pdf_lines

NOISE = [
    r"^CCDV-P Field Guide · ",
    r"^Fresh practice questions written for study utilising AI",
    r"^\s*Check answer →\s*$",
]
SCENARIO = re.compile(r"^\s*SCENARIO · QUESTIONS? \d+")
QUESTION = re.compile(r"^Question (\d+) · (.+?)\s*$")
OPTION = re.compile(r"^([A-E]) {2,}(\S.*)$")
KEY = re.compile(r"^Question (\d+) Answer ([A-E]) · ")
RATIONALE = re.compile(r"^([A-E]) {2,}(\S.*)$")
# The guide sets em dashes closed up; a line break after one leaves a stray space.
UNSPACED_DASH = re.compile(r"(?<=\S)— (?=\S)")
FOOTER = re.compile(r"^CCDV-P Field Guide · (.+?)(?:\s{2,}|\s*$)")


def slug(name):
    return "tom-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def parse_test(lines):
    scenarios, questions = {}, []
    i = 0
    while i < len(lines):
        ln = lines[i]
        if SCENARIO.match(ln):
            i += 1
            while not lines[i].strip():
                i += 1
            title = lines[i].strip()
            body, i = [], i + 1
            while not QUESTION.match(lines[i]):
                body.append(lines[i])
                i += 1
            scenarios.setdefault(slug(title), {"title": title, "text": join(body)})
            continue
        if m := QUESTION.match(ln):
            n, scen = int(m[1]), slug(m[2])
            stem, i = [], i + 1
            while not OPTION.match(lines[i]):
                stem.append(lines[i])
                i += 1
            options = []
            while i < len(lines):
                if SCENARIO.match(lines[i]):
                    break
                if om := OPTION.match(lines[i]):
                    options.append([om[1], [om[2]]])
                elif lines[i].startswith("   ") and lines[i].strip() and options:
                    options[-1][1].append(lines[i])
                elif lines[i].strip():
                    break
                i += 1
            questions.append({
                "id": f"tom-{n:02d}",
                "n": n,
                "scenario": scen,
                "select": 1,
                "text": join(stem),
                "options": [{"label": L, "text": join(t)} for L, t in options],
            })
            continue
        i += 1
    return scenarios, questions


def parse_key(lines):
    out, cur = {}, None
    for ln in lines:
        if m := KEY.match(ln):
            cur = {"answer": m[2], "head": [], "opts": {}, "last": None}
            out[int(m[1])] = cur
        elif cur is None:
            continue
        elif rm := RATIONALE.match(ln):
            cur["opts"][rm[1]] = [rm[2]]
            cur["last"] = rm[1]
        elif cur["last"] and ln.startswith("  ") and ln.strip():
            cur["opts"][cur["last"]].append(ln)
        elif cur["last"] is None:
            cur["head"].append(ln)
    return out


def main(pdf, dest):
    sys.stdout.reconfigure(encoding="utf-8")
    raw = pdf_lines(Path(pdf))
    author = next((m.group(1) for m in map(FOOTER.match, raw) if m), "not found in the footer")
    lines = drop(raw, NOISE)
    start = max(i for i, ln in enumerate(lines) if ln.startswith("Part 2 · Practice test"))
    cut = max(i for i, ln in enumerate(lines) if ln.startswith("Part 3 · Answer key"))
    scenarios, questions = parse_test(lines[start:cut])
    keys = parse_key(lines[cut:])

    for q in questions:
        k = keys[q["n"]]
        q["answer"] = k["answer"]
        for o in q["options"]:
            o["text"] = UNSPACED_DASH.sub("—", o["text"])
        head = UNSPACED_DASH.sub("—", join(k["head"]))
        correct = next(o["text"] for o in q["options"] if o["label"] == k["answer"])
        q["why"] = {"en": head.removeprefix(f"{k['answer']}. {correct}").strip()}
        q["analysis"] = {L: {"en": UNSPACED_DASH.sub("—", join(t))} for L, t in k["opts"].items()}
        q["keyStatus"] = "unverified"
        del q["n"]

    bank = {
        "id": "field-guide",
        "exam": "ccdv-p",
        "title": "Community field guide",
        "local": True,
        "source": {
            "author": author,
            "license": "none stated: personal study copy, not for redistribution",
            "note": "Questions written for study with AI help, per the guide itself. Not exam content.",
        },
        "scenarios": scenarios,
        "questions": questions,
    }
    Path(dest).write_text(json.dumps(bank, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(questions)} questions, {len(scenarios)} scenarios -> {dest}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
