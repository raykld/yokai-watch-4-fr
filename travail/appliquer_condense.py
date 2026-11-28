"""Applique travail/brouillons/quetes_condense.txt aux résumés de quêtes, puis recoupe tout à la largeur du cadre."""
import json, re, sys, collections
sys.path.insert(0, 'travail')
from rewrap_quetes import recouper, vis, ICON, LARG, MAXL
dr = collections.OrderedDict()
for l in open('travail/brouillons/quetes_condense.txt', encoding='utf-8'):
    if l.startswith('#') or not l.strip(): continue
    i, ic, t = l.rstrip('\n').split('|', 2)
    dr.setdefault(int(i), []).append((ic, t))
ecrire = '--ecrire' in sys.argv
pb = 0
for f in ['traduction_manuelle/0191-quetes-b.json', 'traduction_manuelle/0005-chapitre05.json']:
    d = json.load(open(f, encoding='utf-8'))
    for e in d:
        loc = e['locations'][0]
        fr = e['french']
        if '[$gaiji_c' not in fr: continue
        if loc[0] == 'quest_purpose_text.cfg.bin' and loc[1] in dr:
            icons = [m.group(1)[8:-4] for m in (ICON.match(x) for x in fr.split('\n')) if m]
            new_icons = [ic for ic, _ in dr[loc[1]]]
            if icons != new_icons: print('ICÔNES différentes', loc[1], icons, new_icons); pb += 1; continue
            fr = '\n'.join(f'[$gaiji_{ic}_01]{t}' for ic, t in dr.pop(loc[1]))
        new = recouper(fr, e['source']) if any(vis(x) > LARG for x in fr.split('\n')) else fr
        k = new.count('\n') + 1
        if k > MAXL: print(f'{loc[1]} : {k} lignes'); print(new.replace('[$gaiji_space_01]', '_ ')); pb += 1
        if any(vis(x) > LARG for x in new.split('\n')): print(loc[1], 'ligne trop large'); pb += 1
        e['french'] = new
    if ecrire and not pb: json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
if dr: print('non utilisés :', list(dr))
print('problèmes :', pb)
