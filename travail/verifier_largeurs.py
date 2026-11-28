"""Contrôle final : lit les fichiers du mod INSTALLÉ et vérifie que chacune de nos lignes tient dans son cadre
(largeur en pixels avec la police du jeu, nombre de lignes). Usage : python -X utf8 travail/verifier_largeurs.py"""
import sys, collections
sys.argv = sys.argv[:1]
sys.path.insert(0, 'travail')
import largeur_outils as L
exec(open('travail/analyse_mod.py', encoding='utf-8').read().split('# 1. japonais')[0])
pb = collections.Counter(); ex = collections.defaultdict(list)
for rel, rows in final.items():
    g = L.grp(rel)
    for i, (t, s, a) in enumerate(rows):
        if a != 'nous' or not t.strip(): continue
        if L.GAIJI_RESUME.search(t):
            ok = all(L.pxl(l) <= 768 for l in t.split('\n')) and L.nlines(t) <= 7
        else:
            ok = L.px(t) <= L.LIMITE[g] and L.nlines(t) <= L.lignes_max(g, s)
        if not ok:
            pb[g] += 1; ex[g].append((i, L.px(t), t[:90]))
print('lignes de nous hors cadre :', sum(pb.values()), dict(pb))
for g, v in ex.items():
    for x in v[:3]: print('  ', g, x)
