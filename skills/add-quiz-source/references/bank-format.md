# Bank format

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

## The blueprint, `banks/<exam>/exam.json`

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
