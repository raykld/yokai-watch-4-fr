"""Transforme un brouillon de saisie en fichier traduction_manuelle/*.json.

Usage : python -X utf8 travail/ajouter_lot.py brouillon.txt traduction_manuelle/0010-chapitre06.json

Format du brouillon :
  @ev06_0600            <- scène (fichier event/ev06_0600.cfg.bin)
  0 Bonne chance !      <- numéro de ligne, espace, français ; « \\n » = retour à la ligne
  @!item_text         <- fichier de menu ; « ! » autorise le remplacement de l'anglais laissé par l'équipe
Les lignes vides et celles qui commencent par # sont ignorées.

Contrôles : la ligne doit encore contenir du japonais, les balises <...> et [..]
doivent être identiques, pas de japonais dans le français, pas de conflit avec
une traduction déjà saisie pour la même phrase source.
"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import corpus_fr as c

draft, target = Path(sys.argv[1]), Path(sys.argv[2])
corpus = json.loads((c.WORK / 'corpus.json').read_text(encoding='utf-8'))
existing = {}
for f in sorted((ROOT / 'traduction_manuelle').glob('*.json')):
    if f.resolve() == target.resolve():
        continue
    for row in json.loads(f.read_text(encoding='utf-8')):
        existing[c.text_key(row['source'])] = row

rows, errors, scene, replace_en = {}, [], None, False
for n, line in enumerate(draft.read_text(encoding='utf-8').splitlines(), 1):
    if not line.strip() or line.startswith('#'):
        continue
    if line.startswith('@'):
        name = line[1:].strip()
        replace_en = name.startswith('!')
        name = name.lstrip('!')
        scene = name if name.endswith('.cfg.bin') else name + '.cfg.bin'
        if scene not in corpus:
            scene = f'event/{scene}'
        assert scene in corpus, f'ligne {n}: scène inconnue {scene}'
        continue
    idx, french = line.split(' ', 1)
    idx = int(idx)
    french = french.replace('\\n', '\n')
    entry = corpus[scene]
    source = entry['original']['strings'][idx]
    if source.endswith('\n') and not french.endswith('\n'):
        french += '\n'
    where = f'{scene}#{idx} (ligne {n})'
    if not c.JP.search(entry['effective'][idx]) and not replace_en:
        errors.append(f'{where}: déjà en français dans le patch de l\'équipe')
    if sorted(c.TAG.findall(source)) != sorted(c.TAG.findall(french)):
        errors.append(f'{where}: balises différentes {c.TAG.findall(source)} / {c.TAG.findall(french)}')
    if c.JP.search(french):
        errors.append(f'{where}: il reste du japonais')
    key = c.text_key(source)
    if key in existing and existing[key]['french'] != french:
        errors.append(f'{where}: déjà traduit autrement : {existing[key]["french"]!r}')
    if key in rows and rows[key]['french'] != french:
        errors.append(f'{where}: deux traductions différentes pour la même phrase')
    rows.setdefault(key, {'source': source, 'french': french, 'review': 'manual', 'locations': []})
    if replace_en and not c.JP.search(entry['effective'][idx]):
        rows[key]['remplacer_equipe'] = True
    rows[key]['locations'].append([scene, idx])

if errors:
    print('\n'.join(errors))
    sys.exit(1)
target.write_text(json.dumps(list(rows.values()), ensure_ascii=False, indent=2), encoding='utf-8')
print(f'{len(rows)} traductions écrites dans {target}')
