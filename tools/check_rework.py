"""Check reworked questions before they join a bank.

Usage: python3 tools/check_rework.py <file.json> [<original.json>]
prints problems, then a summary line. With the original given, every option text that
appeared or disappeared must be listed under "replaced".

The file holds {"questions": [...]} in the bank format. It reports missing fields, a key
that is not among the options, an option named by its letter in any explanation, English
or Ukrainian (the options are shuffled afterwards), options whose lengths differ by more
than 1.35x, and how often the key is the longest and the shortest option. Options that are
all very short, such as numbers, are left out of both length checks.
"""
import json, re, sys

from bank import too_short_to_compare

LETTER = [re.compile(p) for p in (r'\b(?:[Oo]ptions?|[Aa]nswers?|[Cc]hoices?)\s+[A-E]\b', r'\([A-E]\)',
                                     r'\b[A-E] (?:and|or) [A-E]\b', r'(?:^|[.;:] )[A-E] (?:is|was|would|fails|misses|loads|adds|works|ignores|confuses|treats)\b')]
# A lone capital B-E is an option letter in prose; a lone A is one only in Ukrainian, where
# it cannot be the article. "Plan B" or "Region C" names a thing and is allowed.
LONE = re.compile(r'(?<![\w\-/.`$#+])([A-E])(?![\w\-/`#+])')
NAMES = re.compile(r'(?:^|\s)(?!Options?\b|Answers?\b|Choices?\b)[A-Z][a-z]+\s+$')
PROSE = ('why', 'keyNote', 'concept', 'readingTip', 'aside')


def letter(text, lang):
    for rx in LETTER:
        m = rx.search(text)
        if m: return m
    for m in LONE.finditer(text):
        if lang == 'en' and m.group(1) == 'A': continue
        if text[m.end():m.end() + 2] in ('.g', '.i') or NAMES.search(text[:m.start()]): continue
        return m


def texts(q):
    for v in [q.get(f) for f in PROSE] + list(q.get('analysis', {}).values()):
        if isinstance(v, dict):
            yield from ((lang, v[lang]) for lang in ('en', 'ua') if v.get(lang))
        elif isinstance(v, str):
            yield 'en', v


sys.stdout.reconfigure(encoding="utf-8")
d = json.load(open(sys.argv[1], encoding="utf-8"))
problems, longest, shortest, n = [], 0, 0, 0
for q in d['questions']:
    qid = q.get('id', '?')
    for f in ('id', 'domain', 'select', 'text', 'options', 'answer', 'why', 'analysis', 'keyStatus'):
        if f not in q: problems.append(f'{qid}: missing {f}')
    if any(f not in q for f in ('options', 'answer', 'why', 'analysis', 'keyStatus')): continue
    labels = [o['label'] for o in q['options']]
    if labels != list('ABCDE'[:len(labels)]) or len(labels) not in (4, 5): problems.append(f'{qid}: labels {labels}')
    keys = q['answer'] if isinstance(q['answer'], list) else [q['answer']]
    if any(k not in labels for k in keys) or len(keys) != q.get('select', 1): problems.append(f'{qid}: answer {keys} vs select {q.get("select")}')
    if set(q['analysis']) - (set(labels) - set(keys)): problems.append(f'{qid}: analysis keys {sorted(q["analysis"])} must be wrong options only')
    if q['keyStatus'] not in ('confirmed', 'unverified'): problems.append(f'{qid}: keyStatus {q["keyStatus"]}')
    if q['keyStatus'] == 'confirmed' and 'Source: http' not in (q.get('keyNote') or {}).get('en', ''): problems.append(f'{qid}: confirmed needs keyNote ending with Source: URL')
    for lang, t in texts(q):
        m = letter(t, lang)
        if m: problems.append(f'{qid}: option letter in {lang} prose: ...{t[max(0, m.start() - 30):m.end() + 20]}...')
    lens = [len(o['text']) for o in q['options']]
    if too_short_to_compare(q['options']): continue
    if max(lens) > 1.35 * min(lens): problems.append(f'{qid}: option lengths {lens} spread more than 1.35x')
    if len(keys) == 1:
        n += 1
        L = {o['label']: len(o['text']) for o in q['options']}
        longest += L[keys[0]] == max(L.values()); shortest += L[keys[0]] == min(L.values())
if len(sys.argv) > 2:
    before = {q['id']: {o['text'] for o in q['options']} for q in json.load(open(sys.argv[2], encoding="utf-8"))['questions']}
    for q in d['questions']:
        if q.get('id') not in before or 'options' not in q: continue
        old, new = before[q['id']], {o['text'] for o in q['options']}
        listed = [r for r in d.get('replaced', []) if r.get('id') == q['id']]
        unlisted = (old - new - {r.get('from') for r in listed}) | (new - old - {r.get('to') for r in listed})
        if unlisted: problems.append(f'{q["id"]}: option replaced but not listed: {sorted(unlisted)}')
print('\n'.join(problems) or 'no problems')
print(f'{len(d["questions"])} questions; key longest in {longest}/{n}, shortest in {shortest}/{n}; dropped {len(d.get("dropped", []))}, replaced {len(d.get("replaced", []))}')
if n >= 8 and not (0.15 <= longest / n <= 0.35 and 0.15 <= shortest / n <= 0.35):
    print(f'length cue: the key should be the longest in about a quarter of questions and the shortest in about a quarter (now {longest} and {shortest} of {n})')
