# Learning Skills

[![Code: MIT](https://img.shields.io/badge/code-MIT-2F7A6F.svg)](LICENSE)

A Claude Code plugin for learning a topic by practising it. Close the session today, say
"let's continue" next week, and Claude knows what you have already shown, where you
stumbled and what comes next.

An invented example, shortened:

> **You:** Let's continue.
>
> **Claude:** Last time you finished the LEFT JOIN, and one question is still waiting for
> you: when a customer has no orders, what does the row hold in the order columns?
>
> **You:** NULL?
>
> **Claude:** Yes. So how would you keep only the customers who never ordered?

Claude can do that because of a short file in your study folder, plain text and yours to
edit:

```markdown
## Stumbled on
- Put a condition on the right table in WHERE after a LEFT JOIN and lost the rows with no
  match. It belongs in ON.

## Now
Customers who never ordered. New idea: look for the rows that found no match.
Waiting for my answer: what does an unmatched row hold in the order columns?
```

The plugin has three skills:

- **`study-session`** keeps your place between study sessions, so you do not have to
  explain again what you already know.
- **`add-quiz-source`** takes a quiz or study material you found (a PDF, screenshots, a
  saved page) and builds practice questions with a page to answer them on, alone or as a
  live quiz.
- **`work-digest`** reminds you of three lessons your own recent work already held.

![Two study skills. study-session takes a topic you want to learn, picks up where you stopped and saves your place in progress.md, where the next session starts. add-quiz-source takes a PDF, screenshots or a saved quiz page and builds a practice page; your weak topics become new questions. A stumble that comes back in a study session can become practice questions too](docs/learning-loop.svg)

I built it while preparing for Claude certifications. The approach is mine: what a
study session has to remember, what makes a question worth practising, how to check it,
and what to measure. The implementation was made with Claude. Each question says whether
its answer was checked against documentation or is a judgement, and the
[known limits](#known-limits) are listed below.

## Install

```
/plugin install learning-skills --marketplace ViktorSoroka07/learning-skills
```

Then open Claude Code in the folder where your study material should live.

- **To study a topic:** say "I want to learn SQL joins, coach me in small steps". Next
  time, open the same folder and say "let's continue".
- **To practise on questions:** give it the material and say "make practice questions
  from this". Your questions stay in that folder; the built page is `dist/local.html`.
- **To look back at your week:** say "what did I learn this week?" in any folder.

## Study sessions

Claude coaches well when asked, but the next session may know nothing about the last one.
`study-session` keeps a short `progress.md` in your folder: your goal, how you like to be
taught, what you solved, where you stumbled, and the next step.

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

## Work digest

With Claude Code's Explanatory output style on, Claude leaves short Insight notes while it
works, and most scroll past unread. `work-digest` collects a week of them from all your
projects and brings back three that would help in a different one: the point, where you met
it, where else it applies, and a page to read when there is a good one. Say "expand 2" to go deeper. It reminds and
never tests, and a lesson it has shown does not come back.

A script reads Claude Code's session files on your machine and changes none of them. Claude
sees the notes the script picked, as it sees anything else in a session, and searches the web
for the general idea without naming your project. Digests are saved in
`~/.local/state/learning-skills/digests/`.

## Practice questions

![A practice question: the stem, each option with the reason it is right or wrong, and the set picker at the top](docs/app.jpg)

After you answer, the page shows why the answer is right and why each other option is
wrong. A green "Key checked against docs" chip means the answer was checked against the
topic's documentation; without it, the answer is the question writer's judgement.

The same page runs a live quiz: you see the answers, and the window you share does not.

![Host mode. Left, the host's page: a bar that says what the audience sees, the question as they see it, and beside it the answer, a reason for each option in English and Ukrainian, and the picks folded into one line. Right, the window shared with the players after the reveal: the question, the correct option marked, and how many picked each option](docs/host.jpg)

### Try the included sets

The repository carries the Claude certification sets it was first built for, as a
worked example. In a clone:

```bash
python3 tools/build.py
```

Then open `dist/local.html` in a browser. Nothing to install beyond Python 3.

- **Exams:** a fresh copy practises CCDV-P (Claude Certified Developer – Professional).
  The page handles CCAR-F (Claude Certified Architect – Foundations, formerly CCA-F) and
  any other exam set up in `banks/`; once more than one has questions, pick it at the top.
- **Practice:** one question at a time, with the explanation after each answer.
- **Exam:** a timed mock drawn by the exam guide's domain weights, with no answers
  until the end.
- **Results:** percent correct by domain and by task group, and a "Copy summary for
  Claude" button.
- **Host:** run a live quiz. Your page has the answers and explanations; a second window,
  the one you share, shows only the question, then the answer when you reveal it. Count
  hands or keep score by name, with a timer if you want one. That window is light until
  you make it dark, whatever your own page looks like. Open the page as a file for this:
  claude.ai may refuse the second window.
- Where a set has Ukrainian explanations, a menu at the top shows English, Ukrainian or both.
- The page is light or dark as your computer is, or as you set it at the top.

### Weak spots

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

![The eight stages of add-quiz-source. 1 Source: PDF, screenshots, text or a saved page. 2 Extract: parser code or careful transcription. 3 Validate: the build checks the format. 4 Measure: answer length and spread of letters. 5 Fix: check answers against docs and rework options. 6 Tag: link each question to an exam topic. 7 Practise on the page. 8 Feedback: your weak topics become new questions, which go back to stage 2](docs/question-stages.svg)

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
| CCAR-F | Quiz pages | 61 | Pages the author built to host live CCAR-F quizzes; where their questions first came from is not recorded; options and explanations reworked here | no |

The questions are in English; every explanation is in English and Ukrainian.

## Known limits

- **Answer keys** were checked against current docs only where they rest on a
  product fact; the rest are each author's judgement, and the page says which.
- **The CCAR-F quiz pages** record no source. As found, their answer was the longest
  option in about two of every three questions; reworked, it is the longest in 16 of
  61 and the shortest in 16, and 34 keys are checked against current docs. Each
  question is tagged to the exam guide's task statement, but 61 questions over 30
  statements leave most with one to three, and 1.7, 3.3, 3.4 and 5.6 with none.
  `cache-001` tests prompt-cache invalidation, which the guide lists as out of scope.
- **The CCAR-F blueprint** follows exam guide v1.0 (July 2026).

## For maintainers

Where things are, the commands, the review overlay and how the artifact is updated:
[docs/maintaining.md](docs/maintaining.md).

## Licence

The code, the skills, the page and the gap set are under the [MIT licence](LICENSE):
copy them, change them, build on them.

The Purcell practice set is not. Its questions, in `banks/ccdv-p/purcell.json` and
wherever the page shows them (the first screenshot above included), are Matthew Purcell's under
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/): credit him, say what
you changed, and do not use them commercially. The Ukrainian explanations in
`banks/ccdv-p/purcell.ua.json` are a translation made here, not his, and carry the same
licence.
