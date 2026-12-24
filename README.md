# Learning Skills

A Claude Code plugin for learning a topic by practising it. It has two skills:

- **`study-session`** keeps your place between study sessions, so the next one starts
  where you stopped and you do not have to explain again what you already know.
- **`add-quiz-source`** takes a quiz or study material you found (a PDF, screenshots, a
  saved page) and builds practice questions with a page to answer them on.

I built it while preparing for Claude certifications. The approach is mine: what a
study session has to remember, what makes a question worth practising, how to check it,
and what to measure. The implementation was made with Claude. Each question says whether
its answer was checked against documentation or is a judgement, and the known limits are
listed below.

![A practice question: the stem, each option with the reason it is right or wrong, and the set picker at the top](docs/app.jpg)

## Install

```
/plugin install learning-skills --marketplace ViktorSoroka07/learning-skills
```

Then open Claude Code in the folder where your study material should live.

- **To study a topic:** say "I want to learn SQL joins, coach me in small steps". Next
  time, open the same folder and say "let's continue".
- **To practise on questions:** give it the material and say "make practice questions
  from this". Your questions stay in that folder; the built page is `dist/local.html`.

## Study sessions

Claude coaches well when asked, but the next session may know nothing about the last one.
`study-session` keeps a short `progress.md` in your folder: your goal, how you like to be
taught, what you solved, where you stumbled, and the next step. It is plain text and
yours to edit.

It separates what you showed from what you said. An answer or working code counts as
understood; "yes, I get it" is written down as something you said, so the gap is still
visible later.

I tested Claude Sonnet 5.6 without the skill first and wrote rules only for what failed.
The same scripted learner makes a counting mistake, corrects it, says "I get the
complexity, all clear" without showing it, and stops for the day:

| After the session | Without the skill | With it |
|---|---|---|
| `progress.md` is in the folder, first session | 0 of 2 runs | 4 of 4 |
| The mistake is recorded, first session | 0 of 2 | 4 of 4 |
| The mistake is recorded, `progress.md` already there | 2 of 2 | 3 of 3 |
| "I get it" is kept apart from what was shown, `progress.md` already there | 0 of 2 | 3 of 3 |

Four things passed without a skill, so it has no rules for them: resuming from a
`progress.md` that already exists, coaching in small steps, catching a wrong formula, and
accepting correct code written in an unusual way. These are a few scripted
conversations on one model, with small wording fixes to the skill between them, not a
benchmark.

## Try the included sets

The repository carries the Claude certification sets it was first built for, as a
worked example. In a clone:

```bash
python3 tools/build.py
```

Then open `dist/local.html` in a browser. Nothing to install beyond Python 3.

- **Exams:** a fresh copy practises CCDV-P (Claude Certified Developer – Professional).
  The page handles CCAR-F (Claude Certified Architect – Foundations, formerly CCA-F) and
  any other exam set up in `banks/`; once more than one has questions, pick it at the top.
- **Practice:** answer a question, then see the verdict, why the answer is right, and
  why each other option is wrong. A green "Key checked against docs" chip means the
  answer was checked against Anthropic's documentation; without it, the answer is the
  question writer's judgement.
- **Exam:** a timed mock drawn by the exam guide's domain weights, with no answers
  until the end.
- **Results:** percent correct by domain and by task group, and a "Copy summary for
  Claude" button.
- Where a set has Ukrainian explanations, a switch shows English, Ukrainian or both.

## Weak spots

To find out what to study next, ask Claude to read your results (Results → "Copy
summary for Claude", or the artifact's saved progress) and write questions for your
weakest task groups.

## The approach

The page is the easy part. The hard part is the path from raw material to questions
worth practising on, because prep material found online often gives the answer away
or teaches facts that are no longer true. Two examples measured in this repo:

- In one community set, the correct option was the longest one in 65 of its 70
  questions, and the answer was B in 49 of 70. Picking the longest option scored
  about 90% without reading the question.
- Of 35 answers checked against current documentation, one was wrong and nine were
  right for an outdated reason (for example, a prompt-cache discount that is now
  different per model).

So every source goes through the same stages, and each stage ends in a command
that says whether it is done:

```mermaid
flowchart LR
  A["Source<br/>PDF, screenshots,<br/>text, a page"] --> B["Extract<br/>parser code, or<br/>careful transcription"]
  B --> C["Validate<br/>build checks<br/>the format"]
  C --> D["Measure<br/>answer length,<br/>letter spread"]
  D --> E["Fix<br/>check answers vs docs,<br/>rework options"]
  E --> F["Tag<br/>exam task<br/>statements"]
  F --> G["Practise<br/>the page"]
  G --> H["Feedback<br/>weak spots"]
  H -->|new questions| B
```

*Each box is one stage of the `add-quiz-source` skill; the arrow from Feedback back
to Extract is how weak spots turn into new questions.*

What holds it together:

1. **Code does what code can do exactly.** The build checks every question's format,
   counts how often the answer is the longest option, and spreads answers evenly over
   A–D (`tools/shuffle_options.py`). Claude does what needs judgement: reading
   screenshots, writing explanations, checking a fact against the docs.
2. **Every answer says how sure it is:** checked against a named doc page, or marked
   as someone's judgement.
3. **The measures apply to everything, including Claude's own drafts.** The first
   draft of this repo's gap set had the answer as the longest option in 23 of 26
   questions; the same measure caught it, and it shipped at 19%.
4. **The licence decides where a set lives.** Sets that allow sharing are in git;
   the rest stay in `local/`, which git ignores.
5. **The topic is data.** Another exam or topic needs its blueprint in
   `banks/<exam>/exam.json` and some material; the tools do not change.

## Sets

| Exam | Set | Questions | Source | In git |
|---|---|---|---|---|
| CCDV-P | Purcell practice set | 70 | Matthew Purcell, CC BY-NC 4.0 | yes |
| CCDV-P | Gap set | 41 | Written for this project for the task groups the other sets cover thinly | yes |
| CCDV-P | Community field guide, reworked | 70 | A LinkedIn field guide with no licence stated; options and explanations rewritten here | no |
| CCAR-F | Quiz pages | 61 | Pages the author built to host live CCAR-F quizzes; where their questions first came from is not recorded; options and explanations reworked here. English and Ukrainian | no |

## For maintainers

### Where things are

| Path | What |
|---|---|
| `banks/<exam>/exam.json` | The blueprint: format, domains, weights, task groups with a one-line focus where the guide gives one, and `bankOrder` |
| `banks/<exam>/<bank>.json` | A question bank whose licence allows sharing |
| `banks/<exam>/review.json` | The review overlay: task-group tags and answer-key verdicts, keyed by question id |
| `local/` | Banks without a redistribution licence. Git-ignored |
| `local/raw/` | Raw extractions; the build never loads them |
| `tools/` | The build and validator, parsers, the importer, `shuffle_options.py`, `check_rework.py` |
| `app/index.html` | The page template |
| `skills/study-session/` | The study-session skill, one file |
| `skills/add-quiz-source/` | The question skill, and the brief its rework agents get |
| `.claude/skills` | A link to `skills/`, so both also load in a clone |
| `dist/` | Build output, git-ignored |

### Commands

The tools read and write the folder they are run from; in a clone, that is its root.

```bash
python3 -m unittest discover tools
python3 tools/build.py
python3 tools/parse_purcell.py <purcell.pdf> banks/ccdv-p/purcell.json
python3 tools/parse_field_guide.py <field-guide.pdf> local/raw/field-guide.json
python3 tools/import_memo.py local/host-memos.json <saved CCA-F quiz pages>.html
python3 tools/shuffle_options.py <bank.json> --seed 1
python3 tools/check_rework.py <part.json>
```

The parsers need `pdftotext` (poppler). The build validates every bank, the local
ones included, and stops on any problem. It writes `dist/site/` (`index.html` +
`data.json`, for the artifact) and `dist/local.html` (the same page in one file).
Both carry every bank it found, `local/` included.

### Bank format

In [`bank-format.md`](skills/add-quiz-source/references/bank-format.md), beside the skill that
writes it. `tools/bank.py` checks it on every build.

### The review overlay

`review.json` changes a question without touching its bank, so a re-parsed PDF
keeps the review:

```json
{"pur-2.3": {"group": "2.1", "domain": 2, "keyStatus": "corrected", "answer": "A",
             "keyNote": "Why, with the doc URL that settles it."}}
```

`corrected` with an `answer` swaps the key and keeps the source's key as
`suppliedKey`, which the page shows. A reworked bank carries its verdicts itself,
so its questions need no overlay entries.

### Updating the artifact

The author's copy runs as a private Claude artifact (slug
`215a274f-7385-486a-8c77-2b38eac5f3eb`). After a build, ask Claude to republish
`dist/site/index.html` and `data.json` to that slug. The page declares the `db`
capability, so answers and exam results sync to one document per exam,
`progress/<exam>`. The artifact carries the `local/` sets too, so keep it private.

A bank can also be loaded into one browser without a rebuild: Results → Question
banks → "Add a bank".

### Known limits

- **Answer keys** were checked against current docs only where they rest on a
  product fact; the rest are each author's judgement, and the page says which.
- **The CCAR-F quiz pages** record no source. As found, their answer was the longest
  option in about two of every three questions; reworked, it is the longest in 16 of
  61 and the shortest in 16, and 34 keys are checked against current docs. Each
  question is tagged to the exam guide's task statement, but 61 questions over 30
  statements leave most with one to three, and 1.7, 3.3, 3.4 and 5.6 with none.
  `cache-001` tests prompt-cache invalidation, which the guide lists as out of scope.
- **The CCAR-F blueprint** follows exam guide v1.0 (July 2026).

## Licence

The code, the skills, the page and the gap set are under the [MIT licence](LICENSE):
copy them, change them, build on them.

The Purcell practice set is not. Its questions, in `banks/ccdv-p/purcell.json` and
wherever the page shows them (the picture above included), are Matthew Purcell's under
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/): credit him, say what
you changed, and do not use them commercially.
