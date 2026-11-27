"""Liste les fichiers restants (lignes japonaises uniques) pour un préfixe. Usage : restants.py event/ev24"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import corpus_fr as c
corpus = json.loads((c.WORK / 'corpus.json').read_text(encoding='utf-8'))
corr = {}
for f in sorted((ROOT / 'traduction_manuelle').glob('*.json')):
    for row in json.loads(f.read_text(encoding='utf-8')):
        corr[c.text_key(row['source'])] = row
pre = sys.argv[1]
seen = set(); tot = 0
for rel in sorted(corpus):
    if not rel.startswith(pre): continue
    e = corpus[rel]; n = 0; chars = 0
    for i, src in enumerate(e['original']['strings']):
        cur = e['effective'][i]
        row = corr.get(c.text_key(src))
        if row and c.use_ours(row, cur): cur = row['french']
        if c.JP.search(cur) and src not in seen:
            seen.add(src); n += 1; chars += len(src)
    if n:
        tot += n; print(f'{rel[:-8].split("/")[-1]} {n} {chars}')
print('TOTAL', tot, file=sys.stderr)
