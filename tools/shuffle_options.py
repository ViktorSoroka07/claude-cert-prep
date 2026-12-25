"""Reorder each question's options so the keys spread evenly over the letters.

Usage: python3 tools/shuffle_options.py <bank.json> [--seed N]     rewrites the file

A source that keys most questions with one letter rewards guessing that letter.
Single-answer keys cycle through a seeded order of the letters, so each letter is
the key about equally often; multi-answer questions get a seeded permutation.
Option labels, the answer and the per-option analysis move together, which is only
sound when no explanation names an option by its letter: check that first.
"""

import json
import random
import sys
from collections import Counter
from pathlib import Path


def reorder(q, perm):
    labels = [o["label"] for o in q["options"]]
    new_label = {labels[old]: labels[new] for new, old in enumerate(perm)}
    q["options"] = [{"label": labels[new], "text": q["options"][old]["text"]} for new, old in enumerate(perm)]
    q["answer"] = sorted(new_label[a] for a in q["answer"]) if isinstance(q["answer"], list) else new_label[q["answer"]]
    q["analysis"] = {new_label[k]: v for k, v in sorted(q.get("analysis", {}).items(), key=lambda kv: new_label[kv[0]])}


def main(path, seed):
    sys.stdout.reconfigure(encoding="utf-8")
    rng = random.Random(seed)
    bank = json.loads(Path(path).read_text(encoding="utf-8"))
    cycle = []
    for q in bank["questions"]:
        n = len(q["options"])
        if isinstance(q["answer"], list):
            perm = list(range(n))
            rng.shuffle(perm)
        else:
            if not cycle:
                cycle = rng.sample(range(n), n)
            target = cycle.pop()
            key = [o["label"] for o in q["options"]].index(q["answer"])
            rest = [i for i in range(n) if i != key]
            rng.shuffle(rest)
            perm = rest[:target] + [key] + rest[target:]
        reorder(q, perm)
    Path(path).write_text(json.dumps(bank, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    keys = Counter(q["answer"] for q in bank["questions"] if not isinstance(q["answer"], list))
    print(f"{path}: keys now {dict(sorted(keys.items()))}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0].startswith("-"):
        sys.exit(__doc__)
    main(args[0], int(args[args.index("--seed") + 1]) if "--seed" in args else 1)
