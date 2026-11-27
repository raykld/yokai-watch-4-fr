"""Affiche des scènes complètes (japonais + français actuel) pour traduire avec le contexte.

Usage : python -X utf8 travail/voir_scenes.py ev06_0600 ev06_0700 ...
  OK  = déjà en français (affiché en français)
  >>  = à traduire (affiché en japonais)
  ==  = même phrase japonaise qu'une ligne déjà affichée plus haut (rien à écrire)
Option --tout : affiche aussi les doublons.
"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import corpus_fr as c

args = [a for a in sys.argv[1:] if not a.startswith('--')]
tout = '--tout' in sys.argv
corpus = json.loads((c.WORK / 'corpus.json').read_text(encoding='utf-8'))
corr = {}
for f in sorted((ROOT / 'traduction_manuelle').glob('*.json')):
    for row in json.loads(f.read_text(encoding='utf-8')):
        corr[c.text_key(row['source'])] = row

seen = {}
for name in args:
    rel = name if '/' in name or name.endswith('.cfg.bin') else f'event/{name}.cfg.bin'
    if not rel.endswith('.cfg.bin'):
        rel += '.cfg.bin'
    e = corpus[rel]
    print(f'===== {name} =====')
    for i, src in enumerate(e['original']['strings']):
        cur = e['effective'][i]
        row = corr.get(c.text_key(src))
        if row and c.use_ours(row, cur):
            cur = row['french']
        if not c.JP.search(cur):
            print(f'{i:3} OK {cur!r}')
        elif src in seen and not tout:
            print(f'{i:3} == {seen[src]}')
        else:
            seen[src] = f'{name}#{i}'
            print(f'{i:3} >> {src!r}')
