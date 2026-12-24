---
name: study-session
description: Keep a learner's place between study sessions in a progress.md in their study folder - what they solved, what they showed they understand, where they stumbled, the next step. Use when someone starts learning a topic or asks to be coached or taught over more than one sitting ("I want to learn X", "coach me through this problem"), says "let's continue" in a folder that has a progress.md, or stops for the day.
---

# Study session

Someone who studies over many sessions should never have to explain again what they
already know. `progress.md` in their study folder carries it. It is their file: plain
text, short enough to read in a minute, theirs to edit. Keep the record there and not
only in Claude's own memory, which they do not see and which does not travel with the
folder.

## Starting

- **There is a `progress.md`, and it covers what they ask for or they named no topic:** carry
  on from its "Now" section, taught the way the file says they like.
- **There is one about another topic:** leave it as it is, and ask whether to study the new
  topic in a folder of its own.
- **There is none, and they did not ask to learn anything:** this is other work. Say nothing
  about studying and carry on with what the folder holds.
- **There is none, and they want to learn:** you need the topic, the goal and what they
  already know. Ask only for what their message left out, create the file, and begin in the
  same reply. Any wish about how to be taught goes into the file in their words.

## Keeping it true

Update the file when something is solved, when they stumble, and when they stop, so a
session that ends without a goodbye loses little.

- **Understood means shown.** An explanation in their own words, a correct answer or
  working code goes under "Solved and shown". "I get it" or "all clear" goes under "Says
  they know", even when they ask to skip the subject: skip it, and record it there. When a
  later problem needs it, let the problem test it instead of explaining it.
- **A stumble stays after it is fixed.** Write what they thought when it happens, and what turned
  out to be true only once they have found it or been told: they may open the file while
  they are still working it out.
- **"Now" is enough to resume from:** the problem, what is done, the one new idea it adds,
  and every question you asked that they have not answered, marked as waiting for their
  answer: the next session asks it again and does not answer it for them. When a problem is
  finished, the next one adds one idea to what they have shown.

## The file

```markdown
# SQL joins

Goal: write reports at work without asking for help. Knows: SELECT, WHERE.

How to teach me:
- small steps, I write the query

## Solved and shown
- Orders with customer names: inner join. Explained why an order without a customer disappears.

## Says they know
- GROUP BY

## Stumbled on
- Put a condition on the right table in WHERE after a LEFT JOIN and lost the rows with no
  match. It belongs in ON.

## Now
Customers who never ordered. New idea: look for the rows that found no match.
Done: the LEFT JOIN.
Waiting for my answer: what does an unmatched row hold in the order columns?
```

Leave out a section that has nothing in it. Write in the language they study in.

When the same stumble comes back, offer to turn it into practice questions with the
`add-quiz-source` skill.
