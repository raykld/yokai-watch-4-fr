"""Analyse complète du texte que le jeu affichera réellement avec le mod installé.

Pour chaque fichier texte japonais du jeu : la version du mod installé si elle existe (et libérée dans
cpk_list), sinon l'original japonais. Contrôles : japonais restant, balises, largeur et nombre de lignes,
caractères inconnus de la police, typographie. Résultat : travail/francais/analyse.json + résumé à l'écran.

Usage : python -X utf8 travail/analyse_mod.py [dossier romfs du mod]
"""
import collections, json, os, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'travail'))
import corpus_fr as c
from cpk_liste import lire

MOD = Path(sys.argv[1] if len(sys.argv) > 1 else r'C:\Games\YW4 Recomp\mods\contents\romfs')
TXT = MOD / 'data/common/text/ja'
corpus = json.loads((c.WORK / 'corpus.json').read_text(encoding='utf-8'))
liste = lire(open(MOD / 'data/cpk_list.cfg.bin', 'rb').read())

# qui a écrit chaque ligne
nos = {}
for f in sorted((ROOT / 'traduction_manuelle').glob('*.json')):
    for r in json.loads(f.read_text(encoding='utf-8')):
        nos[c.text_key(r['source'])] = f.name

STRIP = re.compile(r'\[([^\]/\n]+)/[^\]\n]*\]')  # furigana [kanji/kana] -> kanji
TAGS = re.compile(r'<NAME_[^>]*>|<[^>]+>|\[\$[^\]]*\]|\[[A-Z0-9]*\]')
def visible(s):
    s = STRIP.sub(r'\1', s)
    s = re.sub(r'<NAME_[^>]*>', 'N' * 7, s)
    return TAGS.sub('', s)

def categorie(rel):
    return rel.split('/')[0] if '/' in rel else 'menus'

final = {}   # rel -> liste de (texte, source, auteur)
problemes = collections.defaultdict(list)
for rel, entry in corpus.items():
    src = entry['original']['strings']
    p = TXT / rel
    key = 'data/common/text/ja/' + rel
    if p.exists():
        if key in liste and not liste[key][0]:
            problemes['fichier_ignore_par_le_jeu'].append(rel)
        try:
            strings = c.read_cfg(p)['strings']
        except Exception as e:
            problemes['fichier_illisible'].append(f'{rel}: {e}'); continue
        if len(strings) != len(src):
            problemes['nombre_de_lignes_different'].append(rel); continue
    else:
        strings = list(src)
    out = []
    for i, (t, s) in enumerate(zip(strings, src)):
        k = c.text_key(s)
        if t == s: auteur = 'original'
        elif k in nos: auteur = 'nous'
        else: auteur = 'equipe'
        out.append((t, s, auteur))
    final[rel] = out

def loc(rel, i, t, a):
    return {'fichier': rel, 'ligne': i, 'auteur': a, 'texte': t[:200]}

# 1. japonais restant (visible, hors noms propres de balises)
for rel, rows in final.items():
    for i, (t, s, a) in enumerate(rows):
        if c.JP.search(visible(t)):
            problemes['japonais'].append(loc(rel, i, t, a))

# 2. balises différentes de l'original
for rel, rows in final.items():
    for i, (t, s, a) in enumerate(rows):
        if a != 'original' and sorted(c.TAG.findall(s)) != sorted(c.TAG.findall(t)):
            problemes['balises'].append(loc(rel, i, t, a))

# 3. largeur / nombre de lignes : références = lignes de l'équipe (testées en jeu) dans la même catégorie
stats = collections.defaultdict(list)
for rel, rows in final.items():
    for t, s, a in rows:
        if a == 'equipe' and t.strip():
            stats[categorie(rel)].append(max(len(visible(l)) for l in t.split('\n')))
seuil = {}
for cat, v in stats.items():
    v.sort()
    seuil[cat] = v[min(len(v) - 1, int(len(v) * 0.995))] if len(v) >= 30 else None
for rel, rows in final.items():
    cat = categorie(rel)
    lim = seuil.get(cat)
    for i, (t, s, a) in enumerate(rows):
        if a != 'nous': continue
        lignes = t.rstrip('\n').split('\n')
        nsrc = len(s.rstrip('\n').split('\n'))
        if lim and max(len(visible(l)) for l in lignes) > lim:
            problemes['ligne_trop_large'].append(dict(loc(rel, i, t, a), max=max(len(visible(l)) for l in lignes), limite=lim))
        if len(lignes) > max(nsrc, 3 if cat in ('event', 'map') else nsrc):
            problemes['plus_de_lignes_que_l_original'].append(dict(loc(rel, i, t, a), lignes=len(lignes), original=nsrc))

# 4. caractères jamais utilisés par l'équipe ni par l'original (police possiblement sans le glyphe)
connus = collections.Counter()
for rows in final.values():
    for t, s, a in rows:
        if a in ('equipe', 'original'):
            connus.update(visible(t))
        connus.update(visible(s))
nouveaux = collections.defaultdict(list)
for rel, rows in final.items():
    for i, (t, s, a) in enumerate(rows):
        if a == 'nous':
            for ch in set(visible(t)):
                if ch not in connus:
                    nouveaux[ch].append(f'{rel}#{i}')
problemes['caracteres_inconnus'] = {f'{ch} (U+{ord(ch):04X})': v[:5] + [f'... {len(v)} lignes'] for ch, v in nouveaux.items()}

# 5. typographie (nos lignes)
regles = [
    ('double_espace', re.compile(r'(?<=\S)  +(?=\S)')),
    ('espace_manquante_avant_ponctuation', re.compile(r'[A-Za-zÀ-ÿ0-9][!?;:](?![/\]])')),
    ('espace_avant_virgule_ou_point', re.compile(r'[A-Za-zÀ-ÿ] [,.](?!\.)')),
    ('plus_de_trois_points', re.compile(r'\.{4,}')),
    ('espace_en_debut_ou_fin_de_ligne', re.compile(r'(^|\n) (?!\[)| (\n|$)')),
    ('guillemets_desequilibres', None),
    ('parentheses_desequilibrees', None),
    ('points_de_suspension_unicode', re.compile('…')),
    ('mot_anglais_courant', re.compile(r"\b(the|you|and|what|this|that|with|your|please|thanks?|okay|hello|sorry)\b", re.I)),
    ('marqueur_oublie', re.compile(r'TODO|XXX|\?\?\?|FIXME|\{\}|%s(?!\w)')),
]
for rel, rows in final.items():
    for i, (t, s, a) in enumerate(rows):
        if a == 'original': continue
        v = visible(t)
        for nom, rx in regles:
            if nom == 'guillemets_desequilibres':
                bad = v.count('«') != v.count('»')
            elif nom == 'parentheses_desequilibrees':
                bad = v.count('(') != v.count(')') and s.count('（') + s.count('(') == s.count('）') + s.count(')')
            else:
                bad = bool(rx.search(v if nom != 'espace_en_debut_ou_fin_de_ligne' else STRIP.sub(r'\1', t)))
            if bad and (a == 'nous' or nom in ('points_de_suspension_unicode', 'marqueur_oublie')):
                problemes[nom].append(loc(rel, i, t, a))
        if s.endswith('\n') != t.endswith('\n') and a == 'nous':
            problemes['retour_final_different'].append(loc(rel, i, t, a))
        if s.strip() and not t.strip():
            problemes['ligne_vide'].append(loc(rel, i, t, a))

# 6. fichiers du mod hors corpus (autres textes) et libération
for dp, _, fn in os.walk(MOD):
    for f in fn:
        r = os.path.relpath(os.path.join(dp, f), MOD).replace(os.sep, '/')
        if r in liste and not liste[r][0]:
            problemes['fichier_mod_non_libere'].append(r)

tot = collections.Counter(a for rows in final.values() for _, _, a in rows)
resume = {'lignes': dict(tot), 'seuils_largeur_par_categorie': seuil,
          'problemes': {k: len(v) for k, v in problemes.items()}}
(c.WORK / 'analyse.json').write_text(json.dumps({'resume': resume, 'details': problemes}, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(resume, ensure_ascii=False, indent=1))
