"""Recoupe les résumés de quêtes (quest_purpose_text) à la largeur du cadre du jeu.

Chaque réplique commence par l'icône du personnage ([$gaiji_cXXXX_01]) ; ses lignes suivantes reçoivent
[$gaiji_space_01] (retrait sous l'icône) seulement si l'original en utilisait. Largeur : LARG caractères visibles.
Usage : python -X utf8 travail/rewrap_quetes.py [--ecrire]
"""
import json, re, sys
LARG, MAXL = 34, 7
TAG = re.compile(r'\[\$[^\]]*\]|\[[A-Z0-9]*\]|<[^>]*>')
NOM = re.compile(r'<NAME_[^>]*>')
vis = lambda s: len(TAG.sub('', NOM.sub('x' * 8, s)))
NB = '⁠'  # espace insécable temporaire
ICON = re.compile(r'^(\[\$gaiji_(?!space)[a-z0-9]+_01\])')

def wrap(text, larg):
    text = re.sub(r' ([!?:;»])', lambda m: NB + m.group(1), text).replace('« ', '«' + NB)
    mots, lignes, cur = text.split(' '), [], ''
    for m in mots:
        t = (cur + ' ' + m) if cur else m
        if vis(t) <= larg or not cur: cur = t
        else: lignes.append(cur); cur = m
    if cur: lignes.append(cur)
    return [x.replace(NB, ' ') for x in lignes]

def recouper(fr, src):
    space = '[$gaiji_space_01]' in src
    blocs, cur = [], None
    for l in fr.split('\n'):
        m = ICON.match(l)
        if m or cur is None:
            cur = [m.group(1) if m else '', l[len(m.group(1)):] if m else l]; blocs.append(cur)
        else:
            cur[1] += ' ' + l.replace('[$gaiji_space_01]', '')
    out = []
    for icon, txt in blocs:
        ls = wrap(re.sub(' +', ' ', txt.strip()), LARG)
        out.append(icon + ls[0])
        out += [('[$gaiji_space_01]' if space else '') + x for x in ls[1:]]
    return '\n'.join(out)

if __name__ == '__main__':
    trop = 0
    for f in ['traduction_manuelle/0191-quetes-b.json', 'traduction_manuelle/0190-quetes-a.json', 'traduction_manuelle/0005-chapitre05.json']:
        try: d = json.load(open(f, encoding='utf-8'))
        except FileNotFoundError: continue
        n = 0
        for e in d:
            fr = e['french']
            if '[$gaiji_c' not in fr or not any(vis(l) > LARG for l in fr.split('\n')): continue
            new = recouper(fr, e['source'])
            k = new.count('\n') + 1
            if k > MAXL:
                trop += 1; print(f'## {k} lignes', e['locations'][0]); print(new.replace('[$gaiji_space_01]', '_ ')); print()
            e['french'] = new; n += 1
        if '--ecrire' in sys.argv: json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
        print(f, n, 'recoupés')
    print('trop longs :', trop)
