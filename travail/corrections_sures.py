"""Corrections typographiques sûres, trouvées par travail/analyse_mod.py.

- lettres absentes de la police du jeu : ō ū Ō Ū -> ô û Ô Û
- ponctuation japonaise pleine chasse restée dans le français : 。！？ et espace idéographique
- plus de trois points -> « ... »
- espaces doubles, espaces en fin de ligne
- caractères de contrôle invisibles
S'applique à nos traductions (traduction_manuelle/*.json) et, via un lot « remplacer_equipe », aux lignes
de l'équipe concernées (même règles).
Usage : python -X utf8 travail/corrections_sures.py [--ecrire]
"""
import glob, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import corpus_fr as c

LETTRES = str.maketrans({'ō': 'ô', 'ū': 'û', 'Ō': 'Ô', 'Ū': 'Û'})
TAGPART = re.compile(r'(\[[^\]\n]*\]|<[^>]*>)')  # ne jamais toucher l'intérieur des balises


def corriger(t):
    parts = TAGPART.split(t)
    for k in range(0, len(parts), 2):
        s = parts[k].translate(LETTRES)
        s = re.sub(r'[\x00-\x08\x0b-\x1f\x7f-\x9f]', '', s)
        s = re.sub(r'(\.\.\.)。', r'\1', s).replace('。', '.')
        s = re.sub(r'(?<=\.)！', '!', s).replace('！', ' !').replace('？', ' ?') if False else s
        # ！？ : collés après des points (« ...!? »), sinon espace française
        s = re.sub(r'(?<=[.!?])([！？]+)', lambda m: m.group(1).replace('！', '!').replace('？', '?'), s)
        s = re.sub(r'([^\s.!?])([！？]+)', lambda m: m.group(1) + ' ' + m.group(2).replace('！', '!').replace('？', '?'), s)
        s = s.replace('！', '!').replace('？', '?')
        s = s.replace('　', ' ')
        s = re.sub(r'\.{4,}', '...', s)
        s = re.sub(r'(?<=\S) {2,}(?=\S)', ' ', s)
        parts[k] = s
    t = ''.join(parts)
    t = re.sub(r' +\n', '\n', t)
    t = re.sub(r'(?<=\S) +$', '', t)
    return t


def main():
    ecrire = '--ecrire' in sys.argv
    n = 0
    exemples = []
    for f in sorted(glob.glob(str(ROOT / 'traduction_manuelle/*.json'))):
        d = json.load(open(f, encoding='utf-8'))
        ch = False
        for e in d:
            new = corriger(e['french'])
            if e['source'].endswith('\n') != new.endswith('\n'):
                new = new + '\n' if e['source'].endswith('\n') else new.rstrip('\n')
            if new != e['french']:
                if sorted(c.TAG.findall(e['source'])) != sorted(c.TAG.findall(new)):
                    print('balises modifiées, ignoré :', e['french'][:60]); continue
                if len(exemples) < 15: exemples.append((e['french'][:70], new[:70]))
                e['french'] = new; n += 1; ch = True
        if ch and ecrire:
            json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    # lignes de l'équipe
    corpus = json.loads((c.WORK / 'corpus.json').read_text(encoding='utf-8'))
    deja = set()
    for f in glob.glob(str(ROOT / 'traduction_manuelle/*.json')):
        for r in json.load(open(f, encoding='utf-8')):
            deja.add(c.text_key(r['source']))
    rows = {}
    for rel, entry in corpus.items():
        for i, (s, t) in enumerate(zip(entry['original']['strings'], entry['effective'])):
            if c.JP.search(t) or c.text_key(s) in deja or t == s:
                continue
            new = corriger(t)
            if re.sub(r'\s+', '', new) == re.sub(r'\s+', '', t):
                continue  # chez l'équipe, on ne touche pas aux seuls espaces
            if new != t and sorted(c.TAG.findall(s)) == sorted(c.TAG.findall(new)):
                r = rows.setdefault(c.text_key(s), {'source': s, 'french': new, 'review': 'manual',
                                                    'remplacer_equipe': True, 'locations': []})
                r['locations'].append([rel, i])
    print(f'nos lignes corrigées : {n} ; lignes de l\'équipe corrigées : {len(rows)}')
    for a, b in exemples:
        print(f'  {a!r}\n   -> {b!r}')
    for r in list(rows.values())[:8]:
        print('  équipe :', repr(r['french'][:80]))
    if ecrire and rows:
        out = ROOT / 'traduction_manuelle/0202-typographie-equipe.json'
        old = json.load(open(out, encoding='utf-8')) if out.exists() else []
        keys = {c.text_key(r['source']) for r in old}
        old += [r for r in rows.values() if c.text_key(r['source']) not in keys]
        json.dump(old, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
