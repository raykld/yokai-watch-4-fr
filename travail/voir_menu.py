"""Liste les lignes d'un fichier de menu encore en japonais (JP) ou en anglais (EN).

Usage : python -X utf8 travail/voir_menu.py item_text [debut] [fin]
  JP : affiche la source japonaise
  EN : affiche la source japonaise puis l'anglais actuel
"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / 'travail'))
import corpus_fr as c
import importlib.util
spec = importlib.util.spec_from_file_location('st', ROOT / 'travail' / 'stats_avancement.py')

name = sys.argv[1]
rel = name if name.endswith('.cfg.bin') else name + '.cfg.bin'
a = int(sys.argv[2]) if len(sys.argv) > 2 else 0
b = int(sys.argv[3]) if len(sys.argv) > 3 else 10**9
corpus = json.loads((c.WORK / 'corpus.json').read_text(encoding='utf-8'))
corr = {}
for f in sorted((ROOT / 'traduction_manuelle').glob('*.json')):
    for row in json.loads(f.read_text(encoding='utf-8')):
        corr[c.text_key(row['source'])] = row
import re
EN = re.compile(r"\b(the|you|your|and|with|this|that|is|are|to|of|for|it|can|will|have|has|from|attack|damage|enemy|when|which|its|was|be)\b", re.I)
FRW = re.compile(r"\b(le|la|les|des|du|un|une|et|est|pour|avec|vous|tu|pas|que|qui|dans|sur|au|aux|ce|cette|son|sa|ses)\b", re.I)
def state(text):
    clean = c.TAG.sub('', text); clean = re.sub(r'\[([^/\]]*)/[^\]]*\]', r'\1', clean)
    if not re.search(r'\w', clean): return None
    if c.JP.search(clean): return 'JP'
    if len(re.findall(r"[A-Za-zÀ-ÿ']+", clean)) >= 3 and len(EN.findall(clean)) >= 2 and len(EN.findall(clean)) > len(FRW.findall(clean)): return 'EN'
    return 'FR'
e = corpus[rel]; seen = set(); n = 0
for i, src in enumerate(e['original']['strings']):
    if not (a <= i < b): continue
    cur = e['effective'][i]; row = corr.get(c.text_key(src))
    if row and c.use_ours(row, cur): cur = row['french']
    st = state(cur)
    if st in ('JP', 'EN') and src not in seen:
        seen.add(src); n += 1
        print(f'{i:4} {st} {src!r}' + (f'\n          EN {cur!r}' if st == 'EN' else ''))
print(f'-- {n} lignes', file=sys.stderr)
