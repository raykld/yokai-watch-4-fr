"""Inventorie les textes et construit un complément sans modifier le jeu installé."""
from pathlib import Path
import hashlib
import json
import re
import struct
import zipfile

BASE = Path(__file__).resolve().parent
SOURCE = Path(r'C:\Games\YW4 Recomp\mods\contents')
JP = re.compile(r'[ぁ-ゖァ-ヺ一-龯]')
TOKENS = re.compile(r'<[^>]+>|\[(?:C|C[A-Z][0-9]+)\]')

def strings(data):
    offset, size = struct.unpack_from('<II', data, 4)
    if offset < 16 or offset + size > len(data):
        raise ValueError('Table de chaînes hors limites')
    for match in re.finditer(b'[^\0]+', data[offset:offset+size]):
        yield offset + match.start(), match[0].decode('utf-8')

def main():
    translations = json.loads((BASE / 'dialogues_precedents.json').read_text(encoding='utf-8'))
    translations['t101i001'] = r'''Te revoilà, <NAME_NATSUME_8> !\nHé hé, tu as l'air de trépigner !
Tu attends quelque chose de chouette demain ?\nSi tu sors, amuse-toi bien !'''
    lines = translations['t104i001'].splitlines()
    lines[2] = r'Oh non… Ma sœur et moi,\non va devenir des fantômes… ?'
    translations['t104i001'] = '\n'.join(lines)
    translations['t101i051_mob'] = r'''Pour ça, je te conseille la rue commerçante.\nIl y a plein de bonnes choses à manger !
Le Yopple Market est une simple supérette.\nOn n'y vend pas de médicaments.
Si tu as besoin de médicaments, va à la pharmacie.
Tu savais ? La vendeuse du Yopple Market\na plein de sœurs qui lui ressemblent comme deux gouttes d'eau !
Il paraît qu'elles sont quatre rien que dans cette ville.
Le Yopple Market est l'un des rares magasins\nouverts 24 heures sur 24.
Même si j'ai soudain mal au ventre en rentrant,\nje peux y trouver des toilettes… Quel soulagement !
Je m'abrite de la pluie dans la supérette.\nJ'espère qu'elle va bientôt s'arrêter…
Je passe souvent ici en rentrant,\nmais je n'ai jamais goûté le pain de cette boulangerie.
Elle ferme le soir, tu vois ?\nJ'irai peut-être en acheter un jour de congé…
Le fondateur de la société qui fait Udon-nosuke\net Soba-zaemon serait originaire de Sakura Motomachi.
Il paraît que, déjà enfant,\nil avait la réputation d'avoir le sens des affaires.
Il m'est arrivé une bonne chose aujourd'hui,\nalors je m'offre une barquette de sushis !
J'aimerais bien manger\ndans un vrai restaurant de sushis, cela dit.
L'autre jour, j'ai rêvé d'un petit bar\ntenu par une jolie patronne.
Les biscuits apéritifs y étaient délicieux.\nJ'en reprendrais bien… ces cacahuètes enneigées.'''
    # Employer le nom de l'enseigne déjà utilisé dans le patch après relecture.
    translations['t101i051_mob'] = translations['t101i051_mob'].replace('Yopple Market', 'Tout pour tous')
    inventory, changes, outputs = [], [], {}
    snapshot = BASE / 'sources'
    for f in sorted(SOURCE.rglob('*.cfg.bin')):
        if 'text' not in f.parts:
            continue
        relative = f.relative_to(SOURCE)
        saved = snapshot / relative
        if not saved.exists():
            saved.parent.mkdir(parents=True, exist_ok=True)
            saved.write_bytes(f.read_bytes())
        data = saved.read_bytes()
        rows = list(strings(data))
        remaining = [(off, txt) for off, txt in rows if JP.search(txt)]
        inventory.append({'file': relative.as_posix(), 'sha256': hashlib.sha256(data).hexdigest(),
                          'japanese_entries': len(remaining),
                          'entries': [{'offset': off, 'source': txt} for off, txt in remaining]})
        key = f.name.removesuffix('_npc_text.cfg.bin')
        if key not in translations:
            continue
        french = translations[key].splitlines()
        assert len(french) == len(remaining), (key, len(french), len(remaining))
        patched = bytearray(data)
        for (off, original), translated in zip(remaining, french):
            raw, value = original.encode('utf-8'), translated.encode('utf-8')
            assert len(value) <= len(raw), (key, len(value), len(raw), translated)
            assert TOKENS.findall(original) == TOKENS.findall(translated), (key, original, translated)
            assert original.count(r'\n') == translated.count(r'\n'), (key, original, translated)
            patched[off:off+len(raw)] = value.ljust(len(raw), b'\0')
            changes.append({'file': relative.as_posix(), 'offset': off, 'source': original,
                            'french': translated, 'capacity': len(raw), 'bytes': len(value)})
        assert len(patched) == len(data)
        # Vérifier toutes les chaînes à leur adresse originale, y compris celles non traduites.
        expected = {off: value for (off, _), value in zip(remaining, french)}
        for off, original in rows:
            end = patched.index(0, off)
            assert patched[off:end].decode('utf-8') == expected.get(off, original)
        assert not any(JP.search(txt) for _, txt in strings(patched))
        outputs[relative.as_posix()] = bytes(patched)
    out = BASE / 'livrables'
    out.mkdir(exist_ok=True)
    archive = out / 'YW4-Dialogues-FR-reprise.zip'
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in outputs.items():
            z.writestr(name, data)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert set(z.namelist()) == set(outputs)
        for name, data in outputs.items():
            assert z.read(name) == data
    for name, data in [('inventaire.json', inventory), ('traductions.json', changes)]:
        (BASE / name).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    total = sum(row['japanese_entries'] for row in inventory)
    report = {'files_scanned': len(inventory), 'japanese_entries_before': total,
              'dialogues_translated': len(changes), 'files_patched': len(outputs),
              'japanese_entries_after_in_scanned_scope': total-len(changes),
              'installed': False, 'tested_in_game': False}
    (out / 'verification.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
