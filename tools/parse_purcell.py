"""Parse Matthew Purcell's CCDV-P practice set (CC BY-NC 4.0) into a bank JSON.

Usage: python3 tools/parse_purcell.py <purcell.pdf> <out.json>
"""

import json
import re
import sys
from pathlib import Path

from textkit import drop, join, pdf_lines, split_by_letters

FOOTER = [r"CCDV-P Practice Questions · CC BY-NC 4\.0 · Matthew Purcell"]
SCENARIO = re.compile(r"^Scenario (\d+): (.+?)\s*$")
QUESTION = re.compile(r"^Question (\d+\.\d+) · (Multiple choice|Multiple response) · (select ONE|choose TWO)\s*$")
DOMAIN = re.compile(r"^Domain (\d) · ")
OPTION = re.compile(r"^ ?([A-E])\. (.*)$")
KEY = re.compile(r"^(\d+\.\d+) — Correct: ([A-E](?:, [A-E])*)\s*$")
BOILERPLATE = {"Each correct answer presents part of the solution."}


def parse_questions(lines):
    scenarios, questions = {}, []
    i, scen = 0, None
    while i < len(lines):
        ln = lines[i]
        if m := SCENARIO.match(ln):
            scen = f"pur-s{m[1]}"
            body, i = [], i + 1
            while not lines[i].startswith("Questions "):
                body.append(lines[i])
                i += 1
            text = join(body).removeprefix("Scenario. ")
            scenarios[scen] = {"title": m[2], "text": text}
        elif m := QUESTION.match(ln):
            qid, select = m[1], 2 if m[3] == "choose TWO" else 1
            domain = int(DOMAIN.match(lines[i + 1])[1])
            stem, i = [], i + 2
            while not OPTION.match(lines[i]):
                if lines[i].strip() not in BOILERPLATE:
                    stem.append(lines[i])
                i += 1
            options = []
            while i < len(lines):
                if om := OPTION.match(lines[i]):
                    options.append([om[1], [om[2]]])
                elif lines[i].startswith("    ") and options:
                    options[-1][1].append(lines[i])
                elif lines[i].strip():
                    break
                i += 1
            text = join(stem).replace(" (Choose two.)", "")
            questions.append({
                "id": f"pur-{qid}",
                "scenario": scen,
                "domain": domain,
                "select": select,
                "text": text,
                "options": [{"label": L, "text": join(t)} for L, t in options],
            })
            continue
        i += 1
    return scenarios, questions


def parse_keys(lines):
    keys, cur = {}, None
    for ln in lines:
        if m := KEY.match(ln):
            cur = {"answer": m[2].split(", "), "lines": []}
            keys[f"pur-{m[1]}"] = cur
        elif cur is not None and (SCENARIO.match(ln) or ln.startswith("How did you go?")):
            cur = None
        elif cur is not None:
            cur["lines"].append(ln)
    out = {}
    for qid, k in keys.items():
        body = join(k["lines"])
        why, _, why_not = body.partition("Why not the others: ")
        out[qid] = {"answer": k["answer"], "why": why.strip(), "whyNot": " ".join(why_not.split())}
    return out


def main(pdf, dest):
    sys.stdout.reconfigure(encoding="utf-8")
    lines = drop(pdf_lines(Path(pdf)), FOOTER)
    cut = next(i for i, ln in enumerate(lines) if ln.startswith("Answer Key & Rationales"))
    first = next(i for i, ln in enumerate(lines) if SCENARIO.match(ln))
    scenarios, questions = parse_questions(lines[first:cut])
    keys = parse_keys(lines[cut:])

    for q in questions:
        k = keys[q["id"]]
        labels = [o["label"] for o in q["options"]]
        q["answer"] = k["answer"] if q["select"] > 1 else k["answer"][0]
        q["why"] = {"en": k["why"]}
        wrong = [L for L in labels if L not in k["answer"]]
        parts = split_by_letters(k["whyNot"], wrong)
        if parts:
            q["analysis"] = {L: {"en": t} for L, t in parts.items()}
        else:
            q["whyNot"] = {"en": k["whyNot"]}

    bank = {
        "id": "purcell",
        "exam": "ccdv-p",
        "title": "Purcell practice set",
        "source": {
            "author": "Matthew Purcell",
            "url": "https://www.linkedin.com/in/purcellmatthew",
            "license": "CC BY-NC 4.0",
            "licenseUrl": "https://creativecommons.org/licenses/by-nc/4.0/",
            "note": "Original practice questions written against Exam Guide v1.0, November 2026. Not exam content.",
            "changes": "Converted from PDF to JSON; per-option rationales split from the 'Why not the others' paragraph.",
        },
        "scenarios": scenarios,
        "questions": questions,
    }
    Path(dest).write_text(json.dumps(bank, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(questions)} questions, {len(scenarios)} scenarios -> {dest}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
