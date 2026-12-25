"""Load an exam's banks, apply the review and Ukrainian overlays, and check every rule the app relies on."""

import json
import sys
from pathlib import Path

STUDY = Path.cwd()
KEY_STATUSES = {"confirmed", "unverified", "corrected", "ambiguous", "confirmed-rationale-wrong"}
NOT_BANKS = {"exam.json", "review.json"}
UKRAINIAN = ".ua.json"
# Up to this many characters a difference in length is no cue: "7" beside "12" is twice as long.
SHORT = 12


def too_short_to_compare(options: list) -> bool:
    return max(len(o["text"]) for o in options) <= SHORT


def load(exam_id: str, include_local: bool):
    exam_dir = STUDY / "banks" / exam_id
    exam = json.loads((exam_dir / "exam.json").read_text(encoding="utf-8"))
    paths = sorted(p for p in exam_dir.glob("*.json") if p.name not in NOT_BANKS and not p.name.endswith(UKRAINIAN))
    if include_local:
        paths += sorted((STUDY / "local").glob("*.json"))
    banks = [json.loads(p.read_text(encoding="utf-8")) for p in paths]
    banks = [b for b in banks if b.get("exam") == exam_id]
    order = exam.get("bankOrder", [])
    banks.sort(key=lambda b: order.index(b["id"]) if b["id"] in order else len(order))
    review_path = exam_dir / "review.json"
    review = json.loads(review_path.read_text(encoding="utf-8")) if review_path.exists() else {}
    for b in banks:
        for q in b["questions"]:
            apply_review(q, review.get(q["id"], {}))
    questions = {q["id"]: q for b in banks for q in b["questions"]}
    for path in sorted(exam_dir.glob(f"*{UKRAINIAN}")):
        for qid, texts in json.loads(path.read_text(encoding="utf-8")).items():
            if qid not in questions:
                sys.exit(f"{path.name}: {qid} is in no bank")
            apply_ukrainian(questions[qid], texts, f"{path.name}: {qid}")
    return exam, banks


def apply_ukrainian(target: dict, texts: dict, where: str):
    for field, text in texts.items():
        if field not in target:
            sys.exit(f"{where}: {field} has no English text")
        if isinstance(text, dict):
            apply_ukrainian(target[field], text, f"{where} {field}")
        else:
            target[field]["ua"] = text


def apply_review(q: dict, r: dict):
    for field in ("domain", "group"):
        if field in r:
            q[field] = r[field]
    if "keyStatus" in r:
        q["keyStatus"] = r["keyStatus"]
    if "keyNote" in r:
        q["keyNote"] = {"en": r["keyNote"]}
    if r.get("keyStatus") == "corrected" and "answer" in r:
        q["suppliedKey"] = q["answer"]
        q["answer"] = r["answer"]


def check(exam: dict, banks: list[dict]) -> list[str]:
    errors = []
    groups = {g["id"] for d in exam["domains"] for g in d["groups"]}
    domains = {d["n"] for d in exam["domains"]}
    seen = set()

    def err(qid, msg):
        errors.append(f"{qid}: {msg}")

    if not {"items", "minutes"} <= exam.get("format", {}).keys():
        err("exam.json", "format needs items and minutes")

    for b in banks:
        for field in ("id", "title", "source", "questions"):
            if field not in b:
                err(b.get("id", "?"), f"bank lacks '{field}'")
        if "license" not in b.get("source", {}):
            err(b["id"], "source lacks a licence statement")
        for q in b["questions"]:
            qid = q.get("id", "?")
            if qid in seen:
                err(qid, "duplicate id")
            seen.add(qid)
            if q.get("scenario") and q["scenario"] not in b.get("scenarios", {}):
                err(qid, f"unknown scenario {q['scenario']}")
            if not q.get("text", "").strip():
                err(qid, "missing text")
            labels = [o["label"] for o in q["options"]]
            if labels != [chr(65 + i) for i in range(len(labels))] or not 4 <= len(labels) <= 5:
                err(qid, f"options must be A.. with 4 or 5 entries, got {labels}")
            if any(not o["text"].strip() for o in q["options"]):
                err(qid, "empty option text")
            answers = q["answer"] if isinstance(q["answer"], list) else [q["answer"]]
            if any(a not in labels for a in answers):
                err(qid, f"answer {answers} not among options")
            if len(answers) != q.get("select", 1):
                err(qid, f"select={q.get('select', 1)} but {len(answers)} keyed")
            if len(answers) > 1 and not isinstance(q["answer"], list):
                err(qid, "multi-answer key must be a list")
            if not q.get("why", {}).get("en", "").strip():
                err(qid, "missing why.en")
            for L in q.get("analysis", {}):
                if L not in labels:
                    err(qid, f"analysis for unknown option {L}")
            if q.get("domain") is not None and q["domain"] not in domains:
                err(qid, f"unknown domain {q['domain']}")
            if q.get("group"):
                if q["group"] not in groups:
                    err(qid, f"unknown task group {q['group']}")
                elif q.get("domain") is not None and not q["group"].startswith(f"{q['domain']}."):
                    err(qid, f"group {q['group']} outside domain {q['domain']}")
            status = q.get("keyStatus", "unverified")
            if status not in KEY_STATUSES:
                err(qid, f"unknown keyStatus {status}")
            if status in {"corrected", "ambiguous", "confirmed-rationale-wrong"} and not q.get("keyNote"):
                err(qid, f"keyStatus {status} needs a keyNote")
    return errors
