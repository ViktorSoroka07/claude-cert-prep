---
name: work-digest
description: Remind someone of the lessons their own recent work already held - three short lessons picked from the Insight notes Claude wrote across all their projects, each with where else it applies and a source to read. Use when they ask for a work digest, "what did I learn this week", "lessons from my work", "дайджест", "чого я навчився за тиждень", or ask to expand a lesson from an earlier digest ("розкрий 2", "expand 2").
---

# Work digest

Claude's Explanatory output style leaves short Insight notes in every session, far more than
anyone reads. This skill brings three of them back. It is a reminder and never a test: ask no
questions about what they know or remember.

## Collect

```bash
python3 "${CLAUDE_SKILL_DIR}/../../tools/collect_insights.py"
```

It reads the last seven days of every project on this machine, leaves out lessons an earlier
digest showed, and prints about forty notes, each under its id. For another period add
`--days`. If it lists nothing, write no digest. When it found no insights at all, explain
that the notes come from the Explanatory output style, which they can choose in Claude
Code's settings; when all were already shown, offer a longer period.

## Pick three

Take the ones they could use in a different project next month: a cause and its effect, a named
idea, a way to check something. Choose three different subjects, and favour what helps someone
who decides and reviews over what helps someone typing code. Pass over a note that

- only makes sense inside the project it came from;
- repeats a rule from their own instruction files, which they wrote and know;
- states a fact about a product that may have changed, unless a source you open confirms it.

## Find a source

For each lesson look for one page that explains the general idea well. Search for the idea
alone: no project, client, person or product of theirs goes into a search. Link a page only
after opening it and seeing that it covers the idea. When there is none, write that this is a
judgement with no source.

## Write

Answer in the language they write in, in plain words, readable in two minutes:

```markdown
# Digest, 10 March 2026

## 1. A copy of a price goes stale
**The point.** A record that looks a value up in the settings changes whenever the settings do.
Store the value as it was on the day.
**Where you met it.** Old orders showed the new price after a price change.
**Where else.** Invoices, exchange rates, the plan a customer was on.
**Read more:** [title of the page](https://example.com)
<!-- lesson 1a2b3c4d5e -->
```

"Where you met it" retells the case in one sentence without naming a client, a person or a
private project: the digest outlives the session it came from. What the note says is enough;
do not open the session files for more. The comment carries the note's id, one per lesson,
and keeps the lesson out of the next digest.

Save it as `~/.local/state/learning-skills/digests/<date>.md`, or `<date>-2.md` when that day
already has one: overwriting it would bring its lessons back. Never save it in the current
folder, which may be a repository other people read. Then show it in the reply without the
comments, and end with one line: they can say "expand 2" to go deeper here.

## Expand

Explain that lesson in the conversation: how it works, one worked example told as a story,
when it does not hold, and the page to read. Show code only when they ask for it. If this
session has no digest, read the newest saved one. For the original case, run the collector
with `--digests /dev/null --limit 100000`, and `--days 90` for an older digest, and
`grep -A 15` its output for the note's id. Stop when it is explained; if they say they want to
study the subject over time, the `study-session` skill takes it from there.
