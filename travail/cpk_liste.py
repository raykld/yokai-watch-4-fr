"""Le jeu ne lit un fichier modifié « en vrac » que si data/cpk_list.cfg.bin le marque comme hors archive
(archive vide). Sinon il lit la copie japonaise dans l'archive .cpk, même si notre fichier est présent.

Ce script vérifie un dossier romfs de mod et, avec --corriger, marque tous ses fichiers comme hors archive
dans sa propre copie de cpk_list.cfg.bin (et y met la bonne taille).

Usage : python -X utf8 travail/cpk_liste.py <dossier romfs> [--corriger]
"""
import os, struct, sys

VIDE = 0xFFFFFFFF


def lire(b):
    cnt, so, sl = struct.unpack_from('<III', b, 0)
    st = b[so:so + sl]
    p, ent = 16, {}
    for _ in range(cnt):
        k = b[p + 4]
        p += 5
        tl = (k + 3) // 4
        types = b[p:p + tl]
        p = (p + tl + 3) & ~3
        if k == 3 and (types[0] & 0xF) == 0:
            path, arch = struct.unpack_from('<II', b, p)
            s = st[path:st.index(b'\0', path)].decode('utf-8', 'replace')
            libre = arch == VIDE or (arch < len(st) and st[arch] == 0)
            # un même fichier peut figurer plusieurs fois (text_jp.cpk et text_all.cpk) : toutes comptent
            old = ent.get(s, (True, []))
            ent[s] = (old[0] and libre, old[1] + [p + 4])  # positions de la valeur « archive » ; la taille suit
        p += 4 * k
    return ent


def main():
    root = sys.argv[1]
    corriger = '--corriger' in sys.argv
    lp = os.path.join(root, 'data', 'cpk_list.cfg.bin')
    b = bytearray(open(lp, 'rb').read())
    ent = lire(b)
    fichiers = []
    for dp, _, fn in os.walk(root):
        for f in fn:
            fichiers.append(os.path.relpath(os.path.join(dp, f), root).replace(os.sep, '/'))
    pris = [f for f in fichiers if f in ent and not ent[f][0]]
    absents = [f for f in fichiers if f not in ent and f != 'data/cpk_list.cfg.bin']
    print(f'liste : {len(ent)} fichiers, dont {sum(v[0] for v in ent.values())} hors archive')
    print(f'mod : {len(fichiers)} fichiers ; ignorés par le jeu (encore dans une archive) : {len(pris)}')
    for f in pris[:10]:
        print('   ', f)
    print(f'absents de la liste (lus quand même s\'ils n\'existent pas dans une archive) : {len(absents)}')
    if corriger:
        for f in fichiers:
            if f in ent:
                for at in ent[f][1]:
                    struct.pack_into('<II', b, at, VIDE, os.path.getsize(os.path.join(root, f)))
        open(lp, 'wb').write(b)
        print(f'corrigé : {len(pris)} fichiers libérés, tailles mises à jour')


if __name__ == '__main__':
    main()
