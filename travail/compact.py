"""Affiche en compact les lignes japonaises restantes d'un préfixe (avec 1 ligne FR de contexte max).
Usage : python -X utf8 travail/compact.py event/ev81 [--ctx]"""
import json, sys, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import corpus_fr as c
plain = lambda t: re.sub(r'\[([^/\]]*)/[^\]]*\]', lambda m: m.group(1), t).replace('　', ' ').replace('\n', '⏎')
corpus = json.loads((c.WORK / 'corpus.json').read_text(encoding='utf-8'))
corr = {}
for f in sorted((ROOT / 'traduction_manuelle').glob('*.json')):
    for row in json.loads(f.read_text(encoding='utf-8')):
        corr[c.text_key(row['source'])] = row
pre = sys.argv[1]; ctx = '--ctx' in sys.argv
seen = set()
for rel in sorted(corpus):
    if not rel.startswith(pre): continue
    e = corpus[rel]; out = []
    for i, src in enumerate(e['original']['strings']):
        cur = e['effective'][i]
        row = corr.get(c.text_key(src))
        if row and c.use_ours(row, cur): cur = row['french']
        if c.JP.search(cur):
            if src in seen: continue
            seen.add(src); out.append(f'{i} {plain(src)}')
        elif ctx and cur.strip():
            out.append(f'   ({i} {cur[:60]!r})')
    if any(not l.startswith('   ') for l in out):
        print('@' + rel[:-8].split('/', 1)[1] if rel.startswith('event/') else '@' + rel[:-8])
        print('\n'.join(out))
