"""Libère nos fichiers dans le cpk_list.cfg.bin de chaque zip de livrables/versions (voir cpk_liste.py)."""
import io, os, shutil, struct, sys, tempfile, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cpk_liste import lire, VIDE

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'livrables', 'versions')
for name in sorted(os.listdir(D)):
    if not name.endswith('.zip'):
        continue
    zp = os.path.join(D, name)
    zin = zipfile.ZipFile(zp)
    items = [(i, zin.read(i)) for i in zin.infolist()]
    zin.close()
    norm = lambda n: n.replace(chr(92), '/')
    lst = next(i for i, _ in items if norm(i.filename).endswith('romfs/data/cpk_list.cfg.bin'))
    pre = norm(lst.filename)[:-len('data/cpk_list.cfg.bin')]
    b = bytearray(dict((i.filename, d) for i, d in items)[lst.filename])
    ent = lire(b)
    libres = 0
    for i, d in items:
        n = norm(i.filename)
        if n.startswith(pre) and not n.endswith('/'):
            rel = n[len(pre):]
            if rel in ent:
                if not ent[rel][0]:
                    libres += 1
                for at in ent[rel][1]:
                    struct.pack_into('<II', b, at, VIDE, len(d))
    tmp = zp + '.tmp'
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for i, d in items:
            zout.writestr(i, bytes(b) if i.filename == lst.filename else d, compress_type=zipfile.ZIP_DEFLATED)
    os.replace(tmp, zp)
    print(f'{name} : {libres} fichiers libérés')
