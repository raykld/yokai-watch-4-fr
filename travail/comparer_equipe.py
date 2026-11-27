"""Compare nos traductions manuelles avec les lignes déjà traduites par l'autre équipe.

Sortie : travail/francais/comparaison_equipe.json
  - remplace : lignes où l'équipe avait déjà du français et où nous l'écrasons
  - complete : lignes où l'équipe avait encore du japonais
"""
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

remplace, complete, identique = [], 0, 0
for rel, e in corpus.items():
    for i, src in enumerate(e['original']['strings']):
        row = corr.get(c.text_key(src))
        if not row:
            continue
        team = e['effective'][i]
        if c.JP.search(team):
            complete += 1
        elif team == row['french']:
            identique += 1
        else:
            remplace.append({'fichier': rel, 'ligne': i, 'japonais': src, 'equipe': team, 'nous': row['french']})

out = {'complete_trous': complete, 'identique': identique, 'remplace_equipe': len(remplace), 'details': remplace}
(c.WORK / 'comparaison_equipe.json').write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({k: v for k, v in out.items() if k != 'details'}, ensure_ascii=False))
files = {}
for r in remplace:
    files[r['fichier']] = files.get(r['fichier'], 0) + 1
print(json.dumps(files, ensure_ascii=False, indent=1))
