"""Calcule l'avancement réel de la traduction FR, par catégorie, à partir du corpus.

Une ligne compte si elle contient du texte affichable. Elle est :
  - FR  : sans japonais et sans anglais détecté
  - EN  : de l'anglais laissé par l'autre équipe
  - JP  : encore du japonais
Sortie : travail/francais/stats_avancement.json
"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import corpus_fr as c

corpus = json.loads((c.WORK / 'corpus.json').read_text(encoding='utf-8'))
corr = {}
for f in sorted((ROOT / 'traduction_manuelle').glob('*.json')):
    for row in json.loads(f.read_text(encoding='utf-8')):
        corr[c.text_key(row['source'])] = row

EN = re.compile(r"\b(the|you|your|and|with|this|that|is|are|to|of|for|it|can|will|have|has|from|attack|damage|enemy|when|which|its|was|be)\b", re.I)
FRW = re.compile(r"\b(le|la|les|des|du|un|une|et|est|pour|avec|vous|tu|pas|que|qui|dans|sur|au|aux|ce|cette|son|sa|ses)\b", re.I)

def state(text):
    clean = c.TAG.sub('', text)
    clean = re.sub(r'\[([^/\]]*)/[^\]]*\]', r'\1', clean)
    if not re.search(r'\w', clean):
        return None
    if c.JP.search(clean):
        return 'JP'
    words = re.findall(r"[A-Za-zÀ-ÿ']+", clean)
    if len(words) >= 3 and len(EN.findall(clean)) >= 2 and len(EN.findall(clean)) > len(FRW.findall(clean)):
        return 'EN'
    return 'FR'

CHAP = {f'ev{n:02d}': f'Chapitre {n}' for n in range(1, 12)}
CHAP['ev00'] = 'Prologue'
MENUS = {
    'item_text': 'Objets', 'battle_skill_text': 'Compétences de combat', 'skill_tree_text': 'Arbre de compétences',
    'system_text': 'Système / menus', 'help_list_text': 'Aide', 'trophy_text': 'Trophées', 'dictionary_text': 'Encyclo-kai',
    'chara_text': 'Noms des personnages / Yo-kai', 'chara_nickname_text': 'Surnoms', 'konkatsu_text': 'Konkatsu',
    'quest_purpose_text': 'Quêtes : objectifs', 'quest_title_text': 'Quêtes : titres', 'shop_text': 'Boutiques',
    'shop_serif_text': 'Boutiques : répliques', 'common_talk_text': 'Répliques communes', 'record_text': 'Records',
    'setting_text': 'Réglages', 'music_name_text': 'Musiques', 'battle_text': 'Combat', 'addmenber_text': 'Recrutement',
    'mitchy_mark_text': 'Tâches de Typ', 'mitchy_mark_place_text': 'Tâches de Typ : lieux', 'post_text': 'Courrier',
    'news_list_text': 'Nouvelles', 'capsule_text': 'Capsules',
}

def category(rel):
    parts = rel.split('/')
    if parts[0] == 'event':
        ev = parts[1][:4]
        if ev in CHAP:
            return 'Chapitres', CHAP[ev]
        return 'Scènes annexes', f'Scènes {ev}'
    if parts[0] == 'map':
        return 'Dialogues de carte', f'Zone {parts[1][:4]}'
    if parts[0] in ('mission', 'phase', 'purpose'):
        return 'Menus et textes', {'mission': 'Missions', 'phase': 'Phases', 'purpose': 'Objectifs'}[parts[0]]
    name = rel.replace('.cfg.bin', '')
    return 'Menus et textes', MENUS.get(name, name)

stats = {}
for rel, e in corpus.items():
    grp, sub = category(rel)
    s = stats.setdefault(grp, {}).setdefault(sub, {'FR': 0, 'EN': 0, 'JP': 0})
    for i, src in enumerate(e['original']['strings']):
        cur = e['effective'][i]
        row = corr.get(c.text_key(src))
        if row and c.use_ours(row, cur):
            cur = row['french']
        st = state(cur)
        if st:
            s[st] += 1

total = {'FR': 0, 'EN': 0, 'JP': 0}
for grp in stats.values():
    for s in grp.values():
        for k in total:
            total[k] += s[k]
out = {'total': total, 'groupes': stats}
(c.WORK / 'stats_avancement.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
pct = lambda s: 100 * s['FR'] / max(1, sum(s.values()))
print(f"TOTAL {pct(total):.1f}% FR  ({total})")
for g, subs in stats.items():
    print('==', g)
    for k, s in sorted(subs.items()):
        print(f"  {k}: {pct(s):.0f}%  {s}")
