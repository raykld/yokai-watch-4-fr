"""Outils communs : largeur en pixels (police du jeu), place disponible par fichier, recoupage.

lister  : python -X utf8 travail/largeur_outils.py lister [groupe] > liste.txt
          écrit les lignes à raccourcir au format « clé|budget|texte » (budget = pixels par ligne, lignes max)
appliquer : python -X utf8 travail/largeur_outils.py appliquer brouillon.txt [--ecrire]
          brouillon : « clé|texte » (\\n = retour à la ligne) ; contrôle balises, largeur, nombre de lignes
recouper : python -X utf8 travail/largeur_outils.py recouper [--ecrire]
          recoupe automatiquement les textes de menus multi-lignes qui dépassent, si ça les fait tenir
"""
import collections, glob, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / 'travail'))
import corpus_fr as c
from reequilibrer import pxl

corpus = json.loads((c.WORK / 'corpus.json').read_text(encoding='utf-8'))
grp = lambda rel: 'dialogues' if rel.startswith(('event/', 'map/')) else rel.split('/')[0] if '/' in rel else rel
def px(t): return max(pxl(l) for l in t.split('\n'))
def nlines(t): return t.rstrip('\n').count('\n') + 1

# nos traductions : clé de la phrase source -> fichier ; et emplacements dans le jeu (les vieux lots n'en ont pas)
NOS = set()
for _f in glob.glob(str(ROOT / 'traduction_manuelle/*.json')):
    for _r in json.load(open(_f, encoding='utf-8')):
        NOS.add(c.text_key(_r['source']))
EMPL = collections.defaultdict(list)
for rel, e in corpus.items():
    for i, s in enumerate(e['original']['strings']):
        EMPL[c.text_key(s)].append([rel, i])

# place disponible : largeur max (japonais d'origine ou 99 % des lignes de l'équipe réellement gardées,
# pas l'anglais qu'elle avait laissé et que nous avons remplacé), lignes max du japonais
_jp, _eq, _nl = collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(int)
for rel, e in corpus.items():
    g = grp(rel)
    for s, t in zip(e['original']['strings'], e['effective']):
        if s.strip():
            _jp[g].append(px(s)); _nl[g] = max(_nl[g], nlines(s))
        if t.strip() and not c.JP.search(t) and c.text_key(s) not in NOS:
            _eq[g].append(px(t))
LIMITE, LIGNES = {}, {}
for g in _jp:
    eq = sorted(_eq[g]); ep = eq[int(len(eq) * .99)] if eq else 0
    LIMITE[g] = 1000 if g == 'dialogues' else max(max(_jp[g]), ep)
    LIGNES[g] = 2 if g == 'dialogues' else _nl[g]
LIGNES['help_list_text.cfg.bin'] = 2
GAIJI_RESUME = re.compile(r'\[\$gaiji_c')

def lignes_max(g, source):
    # résumés de quêtes (icônes) : gérés à part ; sinon au moins le nombre de lignes de l'original
    return max(nlines(source), LIGNES[g]) if g != 'quest_purpose_text.cfg.bin' else max(nlines(source), 3)

def nos_lignes():
    for f in sorted(glob.glob(str(ROOT / 'traduction_manuelle/*.json'))):
        d = json.load(open(f, encoding='utf-8'))
        for e in d:
            locs = e.get('locations') or EMPL.get(c.text_key(e['source']), [])
            if not locs: continue
            yield f, d, e, grp(locs[0][0])

def wrap_px(text, lim, maxl):
    """Coupe text (une seule ligne logique) en au plus maxl lignes de largeur <= lim, coupures équilibrées."""
    words = text.split(' ')
    # glouton à largeur cible décroissante
    best = None
    for target in range(lim, 200, -20):
        lignes, cur = [], ''
        for w in words:
            t = (cur + ' ' + w) if cur else w
            if cur and pxl(t) > target and not re.match(r'^[!?:;»]', w):
                lignes.append(cur); cur = w
            else:
                cur = t
        lignes.append(cur)
        if len(lignes) <= maxl and max(pxl(l) for l in lignes) <= lim:
            best = lignes
        elif best:
            break
    return best

def statut(g, e):
    lim, ml = LIMITE[g], lignes_max(g, e['source'])
    fr = e['french']
    return px(fr) <= lim and nlines(fr) <= ml, lim, ml

def cmd_recouper(ecrire):
    n = tot = 0
    vus = {}
    for f, d, e, g in nos_lignes():
        if g in ('dialogues', 'quest_purpose_text.cfg.bin') and GAIJI_RESUME.search(e['french']): continue
        if g == 'dialogues': continue
        ok, lim, ml = statut(g, e)
        if ok or ml < 2: continue
        tot += 1
        fin = '\n' if e['french'].endswith('\n') else ''
        r = wrap_px(e['french'].rstrip('\n').replace('\n', ' '), lim, ml)
        if r:
            e['french'] = '\n'.join(r) + fin; n += 1; vus[f] = d
    if ecrire:
        for f, d in vus.items(): json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(f'menus multi-lignes trop larges : {tot} ; recoupés : {n}')

def cmd_lister(groupe=None):
    out = collections.defaultdict(list)
    for f, d, e, g in nos_lignes():
        if groupe and g != groupe: continue
        if GAIJI_RESUME.search(e['french']): continue
        ok, lim, ml = statut(g, e)
        if ok: continue
        out[g].append(f"{c.text_key(e['source'])}|{lim}x{ml}|{e['french'].rstrip(chr(10)).replace(chr(10), ' / ')}")
    for g, v in sorted(out.items()):
        print(f'# {g} ({len(v)})')
        print('\n'.join(v))

def cmd_appliquer(path, ecrire):
    new = {}
    for l in open(path, encoding='utf-8'):
        if l.startswith('#') or '|' not in l: continue
        k, t = l.rstrip('\n').split('|', 1)
        new[k] = t.replace('\\n', '\n').replace(' / ', '\n')
    pb, n, vus = 0, 0, {}
    for f, d, e, g in nos_lignes():
        k = c.text_key(e['source'])
        if k not in new: continue
        t = new.pop(k)
        if e['source'].endswith('\n') and not t.endswith('\n'): t += '\n'
        if sorted(c.TAG.findall(e['source'])) != sorted(c.TAG.findall(t)):
            print('BALISES', k, c.TAG.findall(e['source']), '|', t); pb += 1; continue
        lim, ml = LIMITE[g], lignes_max(g, e['source'])
        if px(t) > lim or nlines(t) > ml:
            if g == 'dialogues' and nlines(t) <= 2:
                from reequilibrer import best_split
                r = best_split(t.rstrip('\n').replace('\n', ' '))
                if r and r[0] <= lim: t = r[1] + ('\n' if t.endswith('\n') else '')
            elif ml >= 2:
                r = wrap_px(t.rstrip('\n').replace('\n', ' '), lim, ml)
                if r: t = '\n'.join(r) + ('\n' if t.endswith('\n') else '')
        if px(t) > lim or nlines(t) > ml:
            print(f'TROP LONG {k} {px(t)}/{lim}px {nlines(t)}/{ml}l : {t!r}'); pb += 1; continue
        e['french'] = t; n += 1; vus[f] = d
    if new: print('clés inconnues :', list(new)[:5])
    if ecrire and not pb:
        for f, d in vus.items(): json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(f'appliqués : {n} ; problèmes : {pb}' + ('' if ecrire and not pb else ' (rien écrit)'))

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'recouper': cmd_recouper('--ecrire' in a)
    elif a[0] == 'lister': cmd_lister(a[1] if len(a) > 1 else None)
    elif a[0] == 'appliquer': cmd_appliquer(a[1], '--ecrire' in a)
