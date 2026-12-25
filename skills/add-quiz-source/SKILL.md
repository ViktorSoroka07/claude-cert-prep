---
name: add-quiz-source
description: Turn practice-question material on any topic — a PDF, screenshots or photos, pasted text, a saved web page or claude.ai artifact — into a question bank with a page to practise on: keys checked against the topic's official source, no answer given away by option length or letter. Use whenever someone drops quiz or exam-prep material into a session, asks to add, parse, import or convert questions, or asks to rework, fix or quality-check a bank, even if they never say "bank".
---

# Add a quiz source

The page is the last and easiest step. The work is the path from raw material to
questions worth practising on: someone preparing for an exam sees one question,
answers it, and learns from the explanation. A wrong key teaches the
wrong fact; a key that is always the longest option teaches nothing at all. So every
stage below ends in a command whose output says whether the stage is done, and the
judgement goes only where no command can answer.

## Where things live

The tools ship with this skill: `<tools>` below is `${CLAUDE_SKILL_DIR}/../../tools`. They are there: run one without listing or reading that folder first. The person's own material lives in their study
folder, which holds `banks/`, `local/` and the built `dist/`. Run every command from the
study folder: the tools read and write the folder they are run from. With no `banks/`
there yet, confirm the folder with the person before creating it.

The person may be asked to approve a write or a command, so keep each one readable.
Write `exam.json` and a bank you transcribe or write yourself with the Write tool, not through
a script or a heredoc (parsers, importers and the merge in step 7 stay code);
read this skill's own files with the Read tool and web pages with WebFetch, not `curl`;
and run each tool as one command, `python3 <tools>/build.py`, with nothing chained to it
and no shell variables.

## What comes out

A bank file in the format below: each question with its options, a
key, `why`, one `analysis` entry per wrong option, a `domain` and task `group` from the
exam's blueprint, and a `keyStatus` that is `confirmed` (checked against a source page,
named in `keyNote`) or `unverified` (someone's judgement). It shows up in the page
after `python3 <tools>/build.py`.

### Bank format

```json
{
  "id": "purcell", "exam": "ccdv-p", "title": "…",
  "source": {"author": "…", "license": "…", "url": "…"},
  "scenarios": {"pur-s1": {"title": "…", "text": "…"}},
  "questions": [{
    "id": "pur-1.1", "scenario": "pur-s1", "domain": 1, "group": "1.1",
    "select": 1, "text": "…",
    "options": [{"label": "A", "text": "…"}],
    "answer": "B",
    "why": {"en": "…"},
    "analysis": {"A": {"en": "why A is wrong"}},
    "keyStatus": "unverified",
    "keyNote": {"en": "…"}, "concept": {"en": "…"},
    "situation": "…", "readingTip": {"en": "…"}, "aside": {"en": "…"}
  }]
}
```

- `scenarios` holds text that several questions share, and a question names one with
  `scenario`. Leave both out when no questions share a text.
- `situation` is a question's own context, shown above the stem; `readingTip`
  and `aside` show as "Reading tip" and "Worth sharing". All three are optional.
- Any explanation may carry `ua` beside `en`; the page then offers
  EN + UA, English or Ukrainian.
- `answer` is a letter, or a list of letters when `select` is more than 1.
- `keyStatus`: `confirmed` (checked against docs), `unverified`, `corrected`,
  `ambiguous` (shown as disputed), `confirmed-rationale-wrong`. The last three
  need a `keyNote`.
- The build checks the structure. Run it after any edit.

#### The blueprint, `banks/<exam>/exam.json`

```json
{
  "id": "algo", "code": "ALGO", "title": "Algorithms", "bankOrder": ["mine"],
  "format": {"items": 10, "minutes": 20},
  "domains": [{"n": 1, "name": "Graphs", "weight": 100,
               "groups": [{"id": "1.1", "name": "Traversal"}]}]
}
```

- `code` is the short name shown on the page. A group's `id` starts with its domain's `n`.
- `format` sets the pace of the timed mode. For a real exam add `passScaled` and `scaleMax`
  from its guide; leave them out for a topic with no exam, and the page claims no pass mark.
- A bank belongs to the blueprint whose `id` its `exam` names.

## The person's own options

Options that came with the material are the person's words.

- Before anything is edited, save the pasted, transcribed or extracted text, or the bank
  being reworked, as it stands to `local/raw/<id>.json` (where the study folder is a git repository, `.gitignore` names
  `local/`), and leave that file alone from then on.
- List every edit to the material in `source.changes` and tell the person what changed and
  where the original is.
- An option is replaced when its original text is no longer in the question word for word:
  reworded, lengthened, shortened, swapped or removed. An edit that keeps every original
  option word for word, such as reordering them or correcting the key, needs no question.
- Before the first replacement in a set, ask one question for the whole set, before any
  agent gets the rework brief: how many questions would change and why, one of them before
  and after, and what stays if the answer is no.
- On no, or with nobody to answer, keep every option word for word. Fix stems, keys and
  explanations, drop a question only when its key cannot be put right that way, naming it
  to the person, and say which length cues remain.

## 1. Know the exam

Find `banks/<exam>/exam.json`. If the exam is new, build it (its shape is in
"Bank format" above) from the official exam
guide only: format, domains with weights, task statements. Write down which guide
version you read; a number seen on a third-party page is not the blueprint. For a topic
with no exam behind it, agree the list of domains and groups with the person first.

Done when `python3 <tools>/build.py` lists the exam (with 0 questions if it has none yet).

## 2. Get the text out

Pick the route by what the material is, because the cost of an error differs:

- **PDF with a text layer.** `pdftotext -enc UTF-8 -layout file.pdf out.txt`. If the layout repeats
  (numbered questions, lettered options, an answer line), write
  `parse_<source>.py` in the study folder on the pattern of `<tools>/parse_purcell.py`,
  using `<tools>/textkit.py`, writing to `local/raw/<id>.json`. Code, not reading by eye: a rerun
  gives the same result, and a parsing bug is fixed once instead of hiding in some
  questions.
- **Screenshots, photos, a scanned PDF, pasted text.** There is nothing for a parser to
  read, so transcribe it into bank JSON yourself. Then read each image or passage once
  more against what you wrote (for pasted text a script can confirm every stem and
  option appears word for word): a transcription slip produces a plausible wrong
  question that nothing downstream will flag. Say "transcribed by hand" in
  `source.changes`.
- **A saved quiz page with its data embedded** (an artifact's `index.html`). Follow
  `<tools>/import_memo.py`, giving it `local/raw/<id>.json` as the output.

Whichever the route, `local/raw/<id>.json` now holds the untouched text ("The person's own
options").

## 3. Fill what the source lacks

- **No answer key:** answer each question yourself and leave it `unverified` until
  step 6 checks it.
- **No explanations:** write `why` and one `analysis` entry per wrong option.
- Change nothing else yet: step 6 measures what the source got wrong, and a silent fix
  here hides it.

## 4. Decide where the bank lives

- `banks/<exam>/<id>.json` only when the source's licence allows sharing: the study
  folder may be a public repository, and a shared bank goes wherever it goes.
- `local/<id>.json` otherwise, including when no licence is stated. Where the
  study folder is a git repository, `.gitignore` must name `local/`. That keeps it out of git only: the build still puts it in the page and in the owner's private artifact, so
  an artifact that carries local sets is never shared.
- `local/raw/` holds raw extractions; the build never loads it, so a reworked bank and
  its raw source cannot both appear.

Record `source.author` and `source.license` as the source states them ("none stated" is
an answer). Credit is a licence condition for some sources (CC BY), and the licence
decides what may go public.

Add the bank's id to `bankOrder` in `exam.json`.

## 5. Validate

`python3 <tools>/build.py`. Done when it ends with the `site ->` and `local ->` lines.
Otherwise it lists every problem by question id and builds nothing: fix them all.

## 6. Measure, then check keys

The build prints for each bank how its keys stand and how often the key is the longest
option. Also count the key letters. A fair four-option set has the key longest in about
a quarter of questions and each letter as the key about a quarter of the time.

- Key longest in more than ~35%, or one letter as the key in more than ~40%: the set
  can be passed by guessing, so rework it (step 7). Under about eight questions the
  shares mean little; look at each question's options for a length tell instead.
- Every key that rests on a fact gets checked against the topic's primary source: the
  product's own documentation, the standard, the textbook the exam names. For Claude
  exams that is platform.claude.com/docs and code.claude.com/docs. Mark it `confirmed`
  with a `keyNote` stating the fact and ending `Source: <URL>`. If the key is wrong, fix the question
  (replacing an option to do it follows "The person's own options").
  Keys that rest on judgement stay `unverified`; say so rather than pretending.

## 7. Rework a set that fails the measures

A set under about twenty questions is one part, reworked in this session without
agents, against the same brief and checks. Ask about replacing options first ("The person's
own options"). On no, the key-share and length targets below no longer have to be met.

1. Split the questions into parts of about 17, keeping a scenario's questions together,
   each part in its own `part-N.in.json` with any earlier verdicts copied in word for
   word.
2. Give one agent per part `references/rework-brief.md` with the measured flaws filled
   in, the person's answer about options among them. The agents rewrite options to
   comparable length where that is allowed, fix explanations, check keys,
   and never name an option by its letter. Each runs `<tools>/check_rework.py` on its
   part and its input until it prints `no problems` and no `length cue` line.
3. Merge the parts into the bank, put each part's `replaced` and `dropped` entries into
   `source.changes` (on no, a `replaced` entry means that part is redone), then run `python3 <tools>/shuffle_options.py <bank>
   --seed <n>` to spread the keys over the letters. It moves options, key and
   explanations together, which is safe only because no explanation names a letter.
4. Rebuild. Done when the key is longest in roughly a quarter of questions, not near 0%
   either (that is a cue too), and each letter holds roughly a quarter of the keys.

## 8. Tag task groups

Give each question its `domain` and `group` from `exam.json`, in the bank or in
`banks/<exam>/review.json`. The build's coverage line then names the task groups with
fewer than four questions: that line is the gap list for what to write or find next.

## 9. Look at it

With a browser tool, open `dist/local.html`, pick the exam at the top and the new set,
answer one question, and check that the verdict, the explanation, each option's analysis
and any key note all show. Where the tool refuses a file from disk, serve `dist/` with
`python3 -m http.server -d dist`, in the background, and stop it afterwards. With no
browser tool, give the person the path and say the page has not been looked at.

## 10. Update the artifact

Where the person keeps the page as a private claude.ai artifact, republish
`dist/site/index.html` and `data.json` to it. Otherwise `dist/local.html` is the page.

## After practice: feedback

Read `progress/<exam>` from the artifact's database, or ask for Results → "Copy
summary for Claude". Name the weakest domains and task groups from what was actually
answered, then write new questions for exactly those groups and take them through
steps 3 to 9.
