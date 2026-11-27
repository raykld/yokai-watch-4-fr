"""Cherche comment un terme japonais a déjà été traduit (par nous : N, par l'équipe : E).

Usage : python -X utf8 travail/terme.py 世界のトビラ タエ ...
"""
import json, sys, glob, re
plain = lambda t: re.sub(r'\[([^/\]]*)/[^\]]*\]', lambda m: m.group(1), t)
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
rows = []
for f in sorted(glob.glob(str(ROOT / 'traduction_manuelle/*.json'))):
    rows += [(r['source'], r['french'], 'N') for r in json.load(open(f, encoding='utf-8'))]
corpus = json.load(open(ROOT / 'travail/francais/corpus.json', encoding='utf-8'))
for rel, e in corpus.items():
    for s, t in zip(e['original']['strings'], e['effective']):
        if s != t:
            rows.append((s, t, 'E'))
for term in sys.argv[1:]:
    hits = [r for r in rows if term in plain(r[0]) or term in r[0]]
    hits.sort(key=lambda r: len(r[0]))
    for s, t, o in hits[:3]:
        print(o, term, '|', s.replace('\n', ' ')[:40], '=>', t.replace('\n', ' / ')[:100])
    if not hits:
        print('-', term, '| aucune traduction existante')
