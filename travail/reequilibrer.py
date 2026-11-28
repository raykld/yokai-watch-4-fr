"""Replace la coupure des répliques de dialogue (2 lignes max) quand une ligne dépasse la bulle.

Largeur mesurée en pixels avec la police du jeu (travail/francais/police_largeurs.json).
Ne touche que nos traductions des fichiers event/ et map/, et seulement si une ligne dépasse LIM px.
Préférence : une coupure qui tient dans la bulle, après une fin de phrase, puis après une virgule.
Usage : python -X utf8 travail/reequilibrer.py [--ecrire]
"""
import collections, glob, json, re, sys

ADV = json.load(open('travail/francais/police_largeurs.json', encoding='utf-8'))
LIM = 1000
STRIP = re.compile(r'\[([^\]/\n]+)/[^\]\n]*\]')
TOK = re.compile(r'<NAME_[^>]*>|<[^>]+>|\[\$[^\]]*\]|\[[A-Z0-9]*\]|.')  # [$...] : icône (gaiji, touche)
NE_PAS_FINIR = re.compile(r"(\b(sire|dame|M\.|Mme|le|la|les|un|une|des|de|du|à|au|aux|et|en|ce|cette|mon|ma|mes|ton|ta|tes|son|sa|ses|par|pour|sur)|l'|d'|qu')$", re.I)


def pxl(line):
    n = 0
    for m in TOK.finditer(STRIP.sub(r'\1', line)):
        t = m.group(0)
        if t.startswith('<NAME_'): n += 130
        elif t.startswith('[$'): n += 32
        elif t.startswith('<') and len(t) > 1: n += 150 if 'NAME' in t else 40 if 'NUM' in t else 32 if t.startswith('<CMD') else 0
        elif t.startswith('[') and len(t) > 1: pass
        else: n += ADV.get(t, 32)
    return n


def best_split(text):
    words = text.split(' ')
    cands = []
    for k in range(1, len(words)):
        a, b = ' '.join(words[:k]), ' '.join(words[k:])
        if re.match(r'^[!?:;»]', b) or a.endswith('«') or NE_PAS_FINIR.search(a):
            continue
        w = max(pxl(a), pxl(b))
        rang = 0 if re.search(r'(\.\.\.|[.!?])$', a) else 1 if re.search(r'[,:;]$', a) else 2
        cands.append((w, rang, a + '\n' + b))
    if not cands:
        return None
    ok = [c for c in cands if c[0] <= LIM]
    c = min(ok, key=lambda c: (c[1], c[0])) if ok else min(cands, key=lambda c: c[0])
    return c[0], c[2]


if __name__ == '__main__':
    n = tot = 0
    restent = []
    for f in sorted(glob.glob('traduction_manuelle/*.json')):
        d = json.load(open(f, encoding='utf-8'))
        ch = False
        for e in d:
            if not any(l[0].startswith(('event/', 'map/')) for l in e.get('locations', [])):
                continue
            fr = e['french']
            fin = '\n' if fr.endswith('\n') else ''
            body = fr[:-1] if fin else fr
            if body.count('\n') > 1:
                continue
            cur = max(pxl(l) for l in body.split('\n'))
            if cur <= LIM:
                continue
            tot += 1
            r = best_split(body.replace('\n', ' '))
            if r and r[0] <= LIM:
                e['french'] = r[1] + fin
                ch = True
                n += 1
            else:
                restent.append((f, e['locations'][0], r[0] if r else cur, body))
        if ch and '--ecrire' in sys.argv:
            json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print('trop larges :', tot, '; rééquilibrées :', n, f'; encore > {LIM} px :', len(restent))
    json.dump(restent, open('travail/francais/dialogues_trop_longs.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(sorted(collections.Counter(min(x[2] // 50 * 50, 1500) for x in restent).items()))
