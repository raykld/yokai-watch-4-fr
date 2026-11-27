"""Génère livrables/details.html : page « Plus de détails » (✅ / ⏳ / ❌ par section).

Usage : python -X utf8 travail/page_details.py
Compare avec travail/francais/details_precedent.json (instantané précédent) pour afficher « (n+X%) »,
puis enregistre l'instantané courant. Lancer stats_avancement.py avant.
"""
import json, html, datetime, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
stats = json.loads((ROOT / 'travail/francais/stats_avancement.json').read_text(encoding='utf-8'))
prev_f = ROOT / 'travail/francais/details_precedent.json'
prev = json.loads(prev_f.read_text(encoding='utf-8')) if prev_f.exists() else {}
MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août',
        'septembre', 'octobre', 'novembre', 'décembre']
d = datetime.date.today()
date = f'{d.day} {MOIS[d.month - 1]} {d.year}'

def pct(c):
    t = c['FR'] + c['EN'] + c['JP']
    return 100 if t == 0 else int(c['FR'] * 100 / t)

def natkey(s):
    return [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', s)]

cur, cols = {}, []
for groupe, items in stats['groupes'].items():
    lis = []
    for name in sorted(items, key=natkey):
        p = pct(items[name]); key = f'{groupe}/{name}'; cur[key] = p
        icon = '✅' if p == 100 else ('❌' if p == 0 else '⏳')
        diff = ''
        if key in prev and p > prev[key]:
            diff = f' <span class="new">(n+{p - prev[key]}%)</span>'
        lis.append(f'<li><b>{html.escape(name)}</b> : {icon} {p}%{diff}</li>')
    cols.append(f'<section><h2>{html.escape(groupe)} :</h2><ul>{"".join(lis)}</ul></section>')

t = stats['total']; total = pct(t)
page = f'''<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Détails du patch FR</title>
<style>
:root{{--bg:#1f1f1f;--fg:#f2f2f2;--muted:#bdbdbd;--gold:#f6d77a;--new:#ff3b3b;--accent:#159fd8}}
@media (prefers-color-scheme: light){{:root:not([data-theme="dark"]){{--bg:#1f1f1f;--fg:#f2f2f2}}}}
:root[data-theme="dark"]{{--bg:#1f1f1f}}
body{{margin:0;background:var(--bg);color:var(--fg);font-family:Montserrat,system-ui,sans-serif}}
header{{text-align:center;padding:40px 16px 10px;background:radial-gradient(circle at 0 0,var(--accent) 0 160px,transparent 161px)}}
h1{{color:var(--gold);margin:0;font-size:2rem}} .sub{{color:var(--gold);font-weight:700;font-size:1.2rem;margin:6px 0 18px}}
.logo{{font-size:2.6rem;font-weight:900;color:#ffcc00;text-shadow:3px 3px 0 #c00,0 0 12px #f80}}
.maj{{margin:14px 0 2px}} .note{{color:var(--muted);font-size:.9rem}}
main{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:8px 40px;max-width:1100px;margin:0 auto;padding:16px}}
h2{{font-size:1.4rem;margin:18px 0 8px}} ul{{margin:0;padding-left:22px}} li{{margin:5px 0}}
.new{{color:var(--new);font-size:.8rem}} .total{{text-align:center;font-size:1.3rem;margin:10px 0 0}}
</style></head><body>
<header><h1>Plus de Détails</h1><div class="sub">sur le Patch Fr de</div>
<div class="logo">YO-KAI WATCH 4++</div>
<p class="maj">&gt; dernière mise à jour de l'avancée le <b>{date}</b> &lt;</p>
<p class="total">Total : <b>{total}%</b> des lignes en français ({t['FR']} FR · {t['EN']} EN · {t['JP']} JP)</p>
<p class="note">Les « <span class="new">(n)</span> » indiquent ce qui a changé depuis la dernière mise à jour de la page (avec le % en plus).</p>
</header><main>{"".join(cols)}</main></body></html>'''
(ROOT / 'livrables/details.html').write_text(page, encoding='utf-8')
prev_f.write_text(json.dumps(cur, ensure_ascii=False, indent=1), encoding='utf-8')
print('livrables/details.html écrit')
