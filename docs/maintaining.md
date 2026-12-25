# Maintaining Learning Skills

How the repository is laid out and how to work on it. What the plugin does and its known
limits are in the [README](../README.md).

## Where things are

| Path | What |
|---|---|
| `banks/<exam>/exam.json` | The blueprint: format, domains, weights, task groups with a one-line focus where the guide gives one, and `bankOrder` |
| `banks/<exam>/<bank>.json` | A question bank whose licence allows sharing |
| `banks/<exam>/review.json` | The review overlay: task-group tags and answer-key verdicts, keyed by question id |
| `banks/<exam>/<bank>.ua.json` | Ukrainian for a bank that is re-parsed from its source, keyed by question id |
| `local/` | Banks without a redistribution licence. Git-ignored |
| `local/raw/` | Raw extractions; the build never loads them |
| `tools/` | The build and validator, parsers, the importer, `shuffle_options.py`, `check_rework.py`, and the digest's `collect_insights.py` |
| `app/index.html` | The page template |
| `skills/study-session/` | The study-session skill, one file |
| `skills/add-quiz-source/` | The question skill, and the brief its rework agents get |
| `skills/work-digest/` | The digest skill, one file |
| `.claude/skills` | A link to `skills/`, so they also load in a clone |
| `docs/` | The README's pictures and this page |
| `dist/` | Build output, git-ignored |

## Commands

The tools read and write the folder they are run from; in a clone, that is its root.

```bash
python3 -m unittest discover tools
python3 tools/build.py
python3 tools/parse_purcell.py <purcell.pdf> banks/ccdv-p/purcell.json
python3 tools/parse_field_guide.py <field-guide.pdf> local/raw/field-guide.json
python3 tools/import_memo.py local/host-memos.json <saved CCA-F quiz pages>.html
python3 tools/shuffle_options.py <bank.json> --seed 1
python3 tools/check_rework.py <part.json>
python3 tools/collect_insights.py --days 7
```

The parsers need `pdftotext` (poppler). The build validates every bank, the local
ones included, and stops on any problem. It writes `dist/site/` (`index.html` +
`data.json`, for the artifact) and `dist/local.html` (the same page in one file).
Both carry every bank it found, `local/` included.

## Bank format

In [the question skill](../skills/add-quiz-source/SKILL.md#bank-format), which
writes it. `tools/bank.py` checks it on every build.

## The review overlay

`review.json` changes a question without touching its bank, so a re-parsed PDF
keeps the review:

```json
{"pur-2.3": {"group": "2.1", "domain": 2, "keyStatus": "corrected", "answer": "A",
             "keyNote": "Why, with the doc URL that settles it."}}
```

`corrected` with an `answer` swaps the key and keeps the source's key as
`suppliedKey`, which the page shows. A reworked bank carries its verdicts itself,
so its questions need no overlay entries.

## The Ukrainian overlay

A bank written here carries Ukrainian beside the English in each explanation field. A bank
parsed from someone's PDF keeps it in `<bank>.ua.json`, so a re-parse does not lose it. The
file repeats the fields it translates, the review's `keyNote` included:

```json
{"pur-2.3": {"why": "…", "analysis": {"A": "…"}, "keyNote": "…"}}
```

The build stops when it names a question or a field that has no English text.

## Updating the artifact

The author's copy runs as a private Claude artifact (slug
`215a274f-7385-486a-8c77-2b38eac5f3eb`). After a build, ask Claude to republish
`dist/site/index.html` and `data.json` to that slug. The page declares the `db`
capability, so answers and exam results sync to one document per exam,
`progress/<exam>`. The artifact carries the `local/` sets too, so keep it private.

A bank can also be loaded into one browser without a rebuild: Results → Question
banks → "Add a bank".
