"""Print a short, varied list of the week's Insight blocks for a work digest.

Usage: python3 tools/collect_insights.py [--days 7] [--limit 40]
                                         [--projects DIR] [--digests DIR] [--now ISO]

Reads Claude Code's session files on this machine and writes nothing. A block is left
out once its id stands in a digest saved in the digests folder.
"""

import argparse
import hashlib
import json
import os
import re
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from itertools import chain, zip_longest
from pathlib import Path

BLOCK = re.compile(r"^[ \t>]*`?★ Insight[^\n]*\n(.*?)(?:^[ \t>]*`?─{5,}`?[ \t]*$|\Z)", re.S | re.M)
SHOWN = re.compile(r"<!-- lesson (\w+) -->")
SPECIFIC = re.compile(r"`[^`]+`|\w+[_/.]\w[\w/.]*|\b[a-z]+[A-Z]\w+|#\d+|\d{2,}")


def session_blocks(path, projects):
    project = path.relative_to(projects).parts[0]
    with path.open(encoding="utf-8", errors="replace") as lines:
        for line in lines:
            if "★ Insight" not in line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if row.get("type") != "assistant":
                continue
            for part in row["message"]["content"]:
                if part["type"] == "text":
                    for text in filter(None, map(str.strip, BLOCK.findall(part["text"]))):
                        at = row["timestamp"].replace("Z", "+00:00")
                        yield {"at": at, "project": project, "folder": Path(row["cwd"]).name, "text": text}


def lesson_id(text):
    words = " ".join(re.findall(r"\w+", text.lower()))
    return hashlib.sha256(words.encode()).hexdigest()[:10]


def specificity(text):
    return len(SPECIFIC.findall(text)) / len(text.split())


def pick(blocks, limit):
    """The least project-specific blocks first, taking turns between projects."""
    by_project = defaultdict(list)
    for key, block in sorted(blocks.items(), key=lambda item: (specificity(item[1]["text"]), item[0])):
        by_project[block["project"]].append((key, block))
    turns = chain.from_iterable(zip_longest(*by_project.values()))
    return [turn for turn in turns if turn][:limit]


def main():
    config = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude"))
    parser = argparse.ArgumentParser(description="List the week's Insight blocks for a work digest.")
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--limit", type=int, default=40)
    parser.add_argument("--projects", type=Path, default=config / "projects")
    parser.add_argument("--digests", type=Path, default=Path.home() / ".local/state/learning-skills/digests")
    parser.add_argument("--now", type=datetime.fromisoformat, default=datetime.now(timezone.utc))
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    if not args.projects.is_dir():
        sys.exit(f"no session files: {args.projects} is not a folder")
    since = args.now - timedelta(days=args.days)
    files = [f for f in args.projects.rglob("*.jsonl") if f.stat().st_mtime >= since.timestamp()]

    first_seen = {}
    for block in chain.from_iterable(session_blocks(f, args.projects) for f in files):
        key = lesson_id(block["text"])
        if key not in first_seen or block["at"] < first_seen[key]["at"]:
            first_seen[key] = block
    week = {k: b for k, b in first_seen.items() if since <= datetime.fromisoformat(b["at"]) <= args.now}
    shown = {key for f in args.digests.glob("*.md") for key in SHOWN.findall(f.read_text(encoding="utf-8"))}
    fresh = {k: b for k, b in week.items() if k not in shown}
    picked = pick(fresh, args.limit)

    print(f"{len(files)} session files, {len(week)} different insights in {args.days} days, "
          f"{len(week) - len(fresh)} already shown, {len(picked)} listed")
    for key, block in picked:
        print(f"\n[{key}] {block['at'][:10]} {block['folder']}\n{block['text']}")


if __name__ == "__main__":
    main()
