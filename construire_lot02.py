"""Reconstruit un lot de dialogues ; vérifie références, balises et sources."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'outils/YW4Translation'))
from L5BTFile import L5BTFile

relative = 'romfs/data/common/text/ja/map/d100g001_npc_text.cfg.bin'
source = ROOT / 'sources' / relative
original_bytes = source.read_bytes()
inventory = json.loads((ROOT / 'inventaire.json').read_text(encoding='utf-8'))
record = next(r for r in inventory if r['file'] == relative)
assert hashlib.sha256(original_bytes).hexdigest() == record['sha256']
french = json.loads((ROOT / 'dialogues_lot02.json').read_text(encoding='utf-8'))
assert len(french) == len(record['entries']) == 29
parser = L5BTFile(str(source))
parser.load()
assert not parser.corrupted
expected = json.loads(parser.toJSON())
initial = json.loads(parser.toJSON())
tokens = re.compile(r'<[^>]+>|\[(?:C|C[A-Z]*[0-9]*)\]')
changes = []
for row, text in zip(record['entries'], french):
    japanese = row['source'].replace(r'\n', '\n')
    translated = text.replace(r'\n', '\n')
    assert Counter(tokens.findall(japanese)) == Counter(tokens.findall(translated))
    assert japanese.count('\n') == translated.count('\n')
    matches = [i for i, value in enumerate(initial['strings']) if value == japanese]
    assert len(matches) == 1, row
    index = matches[0]
    expected['strings'][index] = translated
    changes.append({'index': index, 'source': row['source'], 'french': text})
assert expected['entries'] == initial['entries']
assert expected['signature'] == initial['signature']
out = ROOT / 'livrables/lot02' / relative
out.parent.mkdir(parents=True, exist_ok=True)
rebuilt = L5BTFile(str(out))
rebuilt.fromJSON(json.dumps(expected))
rebuilt.save()
check = L5BTFile(str(out))
check.load()
assert not check.corrupted
assert json.loads(check.toJSON()) == expected
assert not any(re.search(r'[ぁ-ゖァ-ヺ一-龯]', s) for s in expected['strings'])
assert source.read_bytes() == original_bytes
bundle = ROOT / 'livrables/YW4-Dialogues-FR-lots01-02.zip'
with zipfile.ZipFile(ROOT / 'livrables/YW4-Dialogues-FR-reprise.zip') as previous:
    files = {name: previous.read(name) for name in previous.namelist()}
assert relative not in files
files[relative] = out.read_bytes()
with zipfile.ZipFile(bundle, 'w', zipfile.ZIP_DEFLATED) as z:
    for name, data in files.items():
        z.writestr(name, data)
with zipfile.ZipFile(bundle) as z:
    assert z.testzip() is None
    assert {name: z.read(name) for name in z.namelist()} == files
report = {'new_dialogues': len(changes), 'total_dialogues_with_lot01': 82,
          'files_in_bundle': len(files), 'remaining_japanese_in_this_file': 0,
          'source_unchanged': True, 'roundtrip_verified': True,
          'installed': False, 'tested_in_game': False, 'changes': changes,
          'terminology_to_review': ['Shuka', 'Sakami', 'Dôketsu', 'Kirin', 'Fû', 'Rai',
                                    'boulettes de riz de luxe', 'udon à la grosse crevette frite']}
(ROOT / 'livrables/verification-lot02.json').write_text(
    json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k != 'changes'}, ensure_ascii=False, indent=2))
