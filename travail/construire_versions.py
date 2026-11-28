"""Reconstruit les 3 zips de livrables/versions à partir du mod installé (déjà corrigé et vérifié).

natif : romfs/...   émulateur : YW4-FR/romfs/...   switch : atmosphere/contents/010086C00AF7C800/romfs/...
Le LISEZ-MOI de chaque zip est conservé. Le cpk_list.cfg.bin installé est déjà corrigé (cpk_liste.py).
Usage : python -X utf8 travail/construire_versions.py [dossier romfs installé]
"""
import os, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1] if len(sys.argv) > 1 else r'C:\Games\YW4 Recomp\mods\contents\romfs')
VERS = {'natif': 'romfs/', 'emulateur': 'YW4-FR/romfs/', 'switch': 'atmosphere/contents/010086C00AF7C800/romfs/'}

fichiers = sorted(p for p in SRC.rglob('*') if p.is_file())
for nom, pre in VERS.items():
    zp = ROOT / 'livrables' / 'versions' / f'YW4-FR-{nom}.zip'
    lisez = zipfile.ZipFile(zp).read('LISEZ-MOI.txt')
    tmp = zp.with_suffix('.tmp')
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('LISEZ-MOI.txt', lisez)
        for p in fichiers:
            z.write(p, pre + p.relative_to(SRC).as_posix())
    with zipfile.ZipFile(tmp) as z:
        assert z.testzip() is None
        assert len(z.namelist()) == len(fichiers) + 1
    os.replace(tmp, zp)
    print(f'{zp.name} : {len(fichiers)} fichiers, {zp.stat().st_size // 1024 // 1024} Mo')
