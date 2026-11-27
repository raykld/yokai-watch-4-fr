"""Génère livrables/avancement.html à partir de travail/francais/stats_avancement.json.

Usage : python -X utf8 travail/stats_avancement.py && python -X utf8 travail/page_avancement.py
"""
import json, html, datetime, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
data = json.loads((ROOT / 'travail/francais/stats_avancement.json').read_text(encoding='utf-8'))

def pct(s):
    t = s['FR'] + s['EN'] + s['JP']
    return 100.0 * s['FR'] / t if t else 100.0

def status(p):
    if p >= 99.95:
        return 'ok', 'Fini'
    if p < 0.5:
        return 'todo', 'À faire'
    return 'wip', 'En cours'

def natural(k):
    return [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', k)]

ORDER = ['Chapitres', 'Scènes annexes', 'Dialogues de carte', 'Menus et textes']
NOTES = {
    'Chapitres': 'Fichiers event/ev00 à ev11 : l’histoire principale.',
    'Scènes annexes': 'Fichiers event/ev20 et plus : scènes des autres héros, post-game et événements secondaires.',
    'Dialogues de carte': 'Répliques des passants, par zone du jeu (code interne de la zone).',
    'Menus et textes': 'Interface, objets, quêtes, surnoms, encyclopédie…',
}

def row(name, s):
    p = pct(s)
    cls, lab = status(p)
    total = s['FR'] + s['EN'] + s['JP']
    extra = f' · {s["EN"]} en anglais' if s['EN'] else ''
    return (f'<li class="row {cls}"><div class="line"><span class="name">{html.escape(name)}</span>'
            f'<span class="pill {cls}">{lab}</span><span class="pct">{p:.0f}%</span></div>'
            f'<div class="bar"><i style="width:{p:.1f}%"></i></div>'
            f'<div class="sub">{s["FR"]} / {total} lignes en français{extra}</div></li>')

blocks = []
for g in ORDER:
    subs = data['groupes'].get(g, {})
    tot = {'FR': 0, 'EN': 0, 'JP': 0}
    for s in subs.values():
        for k in tot:
            tot[k] += s[k]
    items = ''.join(row(k, subs[k]) for k in sorted(subs, key=natural))
    blocks.append(f'<section class="col"><header><h2>{g}</h2><span class="gp">{pct(tot):.0f}%</span></header>'
                  f'<p class="note">{NOTES[g]}</p><ul>{items}</ul></section>')

t = data['total']
total_lines = t['FR'] + t['EN'] + t['JP']
p_total = pct(t)
fmt = lambda n: f"{n:,}".replace(",", " ")
today = datetime.date.today().strftime('%d/%m/%Y')

page = f'''<title>Avancement YW4 FR</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@600;800&family=Nunito+Sans:wght@400;600;700&family=JetBrains+Mono:wght@500&display=swap">
<style>
/* Layout : bandeau de synthèse, puis quatre colonnes de catégories qui se replient en une seule sur téléphone. Thème sombre assumé. */
:root {{
  --bg: #17161f; --panel: #211f2c; --line: #34313f; --fg: #f1eef8; --muted: #a9a3bb;
  --gold: #ffc94a; --ok: #4fd18b; --wip: #ffb547; --todo: #ff6b7d;
  --display: "Baloo 2", "Trebuchet MS", system-ui, sans-serif;
  --body: "Nunito Sans", system-ui, -apple-system, sans-serif;
  --mono: "JetBrains Mono", ui-monospace, Consolas, monospace;
  color-scheme: dark;
}}
* {{ box-sizing: border-box; }}
body {{ background: var(--bg); color: var(--fg); font-family: var(--body); font-size: 15px; line-height: 1.5; }}
.wrap {{ max-width: 1240px; margin: 0 auto; padding-block: 40px 56px;
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); }}
.top {{ display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 24px; align-items: end; border-bottom: 1px solid var(--line); padding-bottom: 28px; }}
.eyebrow {{ font-family: var(--mono); font-size: 12px; letter-spacing: .12em; text-transform: uppercase; color: var(--muted); }}
h1 {{ font-family: var(--display); font-weight: 800; font-size: clamp(30px, 5vw, 48px); line-height: 1.05; margin: 6px 0 8px; text-wrap: balance; }}
h1 em {{ font-style: normal; color: var(--gold); }}
.lede {{ color: var(--muted); max-width: 62ch; margin: 0; }}
.big {{ text-align: right; }}
.big b {{ display: block; font-family: var(--display); font-weight: 800; font-size: clamp(56px, 10vw, 96px); line-height: .9; color: var(--gold); font-variant-numeric: tabular-nums; }}
.big span {{ color: var(--muted); font-size: 13px; }}
.meter {{ height: 14px; border-radius: 7px; background: var(--panel); border: 1px solid var(--line); overflow: hidden; margin-top: 22px; display: flex; }}
.meter i {{ display: block; height: 100%; }}
.legend {{ display: flex; flex-wrap: wrap; gap: 6px 20px; margin-top: 10px; font-size: 13px; color: var(--muted); font-variant-numeric: tabular-nums; }}
.legend span::before {{ content: ""; display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 6px; vertical-align: -1px; background: var(--c); }}
.grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(270px, 1fr)); gap: 20px; margin-top: 32px; align-items: start; }}
.col {{ background: var(--panel); border: 1px solid var(--line); border-radius: 14px; padding: 18px 18px 8px; min-width: 0; }}
.col header {{ display: flex; justify-content: space-between; align-items: baseline; gap: 12px; }}
h2 {{ font-family: var(--display); font-weight: 800; font-size: 22px; margin: 0; color: var(--gold); }}
.gp {{ font-family: var(--mono); font-size: 14px; color: var(--fg); }}
.note {{ color: var(--muted); font-size: 13px; margin: 4px 0 12px; }}
ul {{ list-style: none; margin: 0; padding: 0; display: grid; gap: 2px; }}
.row {{ padding: 9px 0; border-top: 1px solid var(--line); }}
.line {{ display: flex; align-items: center; gap: 8px; }}
.name {{ font-weight: 700; flex: 1; min-width: 0; }}
.pct {{ font-family: var(--mono); font-size: 13px; width: 44px; text-align: right; font-variant-numeric: tabular-nums; }}
.pill {{ font-size: 11px; font-weight: 700; letter-spacing: .04em; text-transform: uppercase; padding: 1px 8px; border-radius: 999px; border: 1px solid currentColor; }}
.pill.ok {{ color: var(--ok); }} .pill.wip {{ color: var(--wip); }} .pill.todo {{ color: var(--todo); }}
.bar {{ height: 4px; background: var(--line); border-radius: 2px; margin-top: 6px; overflow: hidden; }}
.bar i {{ display: block; height: 100%; background: var(--wip); }}
.ok .bar i {{ background: var(--ok); }}
.sub {{ font-size: 12px; color: var(--muted); margin-top: 3px; font-variant-numeric: tabular-nums; }}
.foot {{ margin-top: 32px; color: var(--muted); font-size: 13px; max-width: 80ch; display: grid; gap: 6px; }}
.foot strong {{ color: var(--fg); }}
@media (max-width: 560px) {{ .top {{ grid-template-columns: 1fr; }} .big {{ text-align: left; }} }}
</style>
<div class="wrap">
  <div class="top">
    <div>
      <div class="eyebrow">Patch FR · Yo-kai Watch 4++ recompilé PC · mis à jour le {today}</div>
      <h1>Où en est la traduction <em>en français</em></h1>
      <p class="lede">Chiffres calculés directement sur les fichiers du jeu : chaque ligne de texte affichable est comptée une fois, qu’elle vienne du patch de l’autre équipe ou de nos ajouts.</p>
    </div>
    <div class="big"><b>{p_total:.1f}%</b><span>{fmt(t["FR"])} lignes sur {fmt(total_lines)}</span></div>
  </div>
  <div class="meter" role="img" aria-label="{p_total:.1f}% en français">
    <i style="width:{100*t["FR"]/total_lines:.2f}%;background:var(--ok)"></i>
    <i style="width:{100*t["EN"]/total_lines:.2f}%;background:var(--wip)"></i>
    <i style="width:{100*t["JP"]/total_lines:.2f}%;background:var(--todo)"></i>
  </div>
  <div class="legend">
    <span style="--c:var(--ok)">Français : {fmt(t["FR"])}</span>
    <span style="--c:var(--wip)">Anglais restant : {fmt(t["EN"])}</span>
    <span style="--c:var(--todo)">Japonais restant : {fmt(t["JP"])}</span>
  </div>
  <div class="grid">{"".join(blocks)}</div>
  <div class="foot">
    <p><strong>Pas encore compté :</strong> les textes dans les images et les textures, et le contenu des DLC. L’anglais est repéré automatiquement sur les phrases ; les noms courts restés en anglais peuvent passer pour du français.</p>
    <p><strong>Testé en jeu :</strong> affichage des accents, de « œ », des guillemets et des lignes plus longues que le japonais (scènes d’intro). Les chapitres traduits ensuite n’ont pas encore été relus en jeu.</p>
  </div>
</div>
'''
out = ROOT / 'livrables/avancement.html'
out.write_text(page, encoding='utf-8')
print(f'{out} : {p_total:.1f}% en français')
