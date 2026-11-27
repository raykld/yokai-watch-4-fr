"""Audit strict : chaînes affichées qui ressemblent à de l'anglais (même courtes). Usage : audit_anglais.py [--all]"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import corpus_fr as c
ENW = set("the a an of and to in on at for with you your my is are was be it this that what who how why where when not no yes help about get go use can will have has do does from by as or but if all new more less up down out off next back press button select attack skill item items shop shrine park river street house room school road forest mountain temple town city world green space riverside lake hill hills station store bridge test change transformation increase decrease rate distance race side boost level".split())
FRW = set("le la les des du un une et est pour avec vous tu pas que qui dans sur au aux ce cette son sa ses de à en ne il elle on mon ton nos vos leur".split())
corpus = json.loads((c.WORK / 'corpus.json').read_text(encoding='utf-8'))
corr = {}
for f in sorted((ROOT / 'traduction_manuelle').glob('*.json')):
    for row in json.loads(f.read_text(encoding='utf-8')):
        corr[c.text_key(row['source'])] = row
hits = []
for rel, e in corpus.items():
    for i, src in enumerate(e['original']['strings']):
        cur = e['effective'][i]
        row = corr.get(c.text_key(src))
        if row and c.use_ours(row, cur): cur = row['french']
        if not c.JP.search(src): continue
        clean = c.TAG.sub(' ', cur)
        if re.search(r'[À-ÿœ«»]', clean): continue
        words = [w.lower() for w in re.findall(r"[A-Za-z']+", clean)]
        if len(words) < 2: continue
        en = sum(w in ENW for w in words); fr = sum(w in FRW for w in words)
        if en >= 1 and fr == 0:
            hits.append((rel, i, src, cur))
print(len(hits), file=sys.stderr)
for rel, i, s, t in hits:
    print(rel, i, re.sub(r'\[([^/\]]*)/[^\]]*\]', r'\1', s).replace('\n', '⏎')[:50], '||', t.replace('\n', '⏎')[:80])
