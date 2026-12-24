# Brief: rework one part of a question set

Give this file, with the paths and the topic's primary source filled in, to one agent per part.

You are improving practice questions for the exam named in the input. They are study
material; quality of content is what matters.

Input: `part-N.in.json` in the work folder named in your prompt. Output: write
`part-N.out.json` in the same folder. Write it after every five or so questions, so work
survives an interruption. Do not edit any other file.

## What is wrong with this set

(Fill in what the build and `tools/check_rework.py` measured, and any outdated facts already found. Example from one set:)

- The correct option is the longest in 65 of 70 questions, so "pick the longest" scores ~90%.
- The key is B in 49 of 70.
- Several explanations rest on outdated facts: a flat 90% cache-read discount and a flat
  1,024-token minimum (both vary by model now), temperature as adjustable (sampling
  parameters are rejected on current models), a 24-hour batch "SLA" (it is an expiry window),
  a shared rate-limit pool across model classes (each class has its own).

## The options

(Fill in one: "Options may be replaced" or "Keep every option word for word".)

An option is replaced when its original text is no longer in the question word for word:
reworded, lengthened, shortened, swapped or removed. You cannot ask anyone, so where options
may be replaced, list every one under `replaced`. Where they are kept word for word, steps 1
and 2 change stems and explanations only, and a question whose key is wrong and cannot be put
right that way goes to `dropped` with the reason.

## For each question

1. **Settle the answer.** `earlierVerdict`, where present, is a check already made against
   current docs: follow it (`correctAnswer` replaces `answer`; `note` says what was wrong).
   Otherwise, where the key rests on a fact, check it against the primary source named in
   your prompt. If the premise or the key is wrong under that source, rewrite the stem or options so the
   question tests the same skill correctly. Add no fact you have not checked.
2. **Make the options give nothing away.** All options within about ±20% of each other in
   length. The correct option must not be the most specific, the most hedged, or the only one
   with a "because/so that" clause. Across your part, make the correct option the longest
   in about a quarter of the questions and the shortest in about a quarter; never always in
   the middle, which is a cue as well. Each wrong option is
   plausible to someone who half-knows the topic, and wrong for a reason your analysis states.
3. **Rewrite `why` and `analysis`** so they are correct under current docs, and **never name an
   option by its letter** ("A", "option C", "(D)", "B and D"): refer to the idea instead
   ("Turning on compaction…"). The options will be shuffled after you finish. `analysis` holds
   one entry per wrong option, keyed by that option's label as you return it; where the input
   also explains the correct option there, fold what it adds into `why`.
4. **Keep** `id`, `scenario`, `domain`, `group`, `select`, and any `situation`, `concept`,
   `readingTip`, `aside` or `difficulty` the input carries. Correct those where they name an
   option by letter or state what your rewrite changed. Keep scenario text unless it states
   something false; if you change one, return it under `scenarios`.
5. **keyStatus:** `confirmed` only when you checked the key against a doc page in this run, or
   `earlierVerdict` confirmed it; then `keyNote.en` states the fact in one or two sentences and
   ends with `Source: <URL>`. Otherwise `unverified`, with no keyNote. Never `corrected`,
   `ambiguous` or `confirmed-rationale-wrong`: the rewrite fixes those. A question whose key
   has no derivation: rewrite it so the answer follows from the stem, or list it under
   `dropped` with the reason.
6. Exam register. Explanations carry the languages the input carries: `en` always, and where
   the input's explanations have another language (such as `ua`), rewrite it in step with
   `en`, saying the same thing in that language's natural technical register, product and API
   terms kept as the input keeps them. Options and stems stay in the input's language.

## Output format

```json
{"scenarios": {"src-s3": {"title": "…", "text": "…"}},
 "questions": [{"id": "src-01", "scenario": "src-s1", "domain": 1, "group": "1.1", "select": 1,
   "text": "…", "options": [{"label": "A", "text": "…"}, …], "answer": "C",
   "why": {"en": "…"}, "analysis": {"A": {"en": "…"}, "B": {"en": "…"}, "D": {"en": "…"}},
   "keyStatus": "confirmed", "keyNote": {"en": "… Source: https://…"}}],
 "dropped": [{"id": "src-60", "reason": "…"}],
 "replaced": [{"id": "src-01", "from": "original option text", "to": "new option text"}]}
```

`scenarios` holds changed scenarios only. Multi-answer questions keep `answer` as a list.
`replaced` holds one entry per replaced option; `to` is null for one you removed, `from` is
null for one you added.

## Before you reply

Run `python3 <tools>/check_rework.py part-N.out.json part-N.in.json` and fix everything it reports
until it prints `no problems` and no `length cue` line. Where options are kept word for word,
the `option lengths … spread` and `length cue` lines may stay; fix everything else.
Then reply with only the output file's path and the summary line the check printed.
