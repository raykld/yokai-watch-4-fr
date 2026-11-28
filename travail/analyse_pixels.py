"""Largeur réelle (pixels, police du jeu) de chaque ligne affichée, comparée à la place disponible."""
import json,sys,collections,re
sys.path.insert(0,'.'); sys.path.insert(0,'travail')
exec(open('travail/analyse_mod.py',encoding='utf-8').read().split('# 1. japonais')[0])
ADV=json.load(open('travail/francais/police_largeurs.json',encoding='utf-8'))
def px_line(l):
    l=STRIP.sub(r'\1',l)
    n=0
    for m in re.finditer(r'<NAME_[^>]*>|<[^>]+>|\[\$gaiji_[^\]]*\]|\[[A-Z0-9]*\]|.',l):
        tok=m.group(0)
        if tok.startswith('<NAME_'): n+=130
        elif tok.startswith('[$gaiji'): n+=32
        elif tok.startswith('<') and len(tok)>1:
            n+= 150 if 'ITEM_NAME' in tok or 'NAME' in tok else 40 if 'NUM' in tok or 'HOUR' in tok or 'MINUTE' in tok else 32 if tok.startswith('<CMD') else 0
        elif tok.startswith('[') and len(tok)>1: n+=0
        else: n+=ADV.get(tok,32)
    return n
def px(t): return max(px_line(l) for l in t.split('\n'))
grp=lambda rel: 'dialogues' if rel.startswith(('event/','map/')) else rel.split('/')[0] if '/' in rel else rel
jp=collections.defaultdict(list); eq=collections.defaultdict(list); no=collections.defaultdict(list)
for rel,rows in final.items():
    g=grp(rel)
    for i,(t,s,a) in enumerate(rows):
        if s.strip(): jp[g].append(px(s))
        if a=='equipe' and t.strip(): eq[g].append(px(t))
        if a=='nous' and t.strip(): no[g].append((px(t),rel,i,t))
rap={}
print(f"{'groupe':32}{'JPmax':>6}{'éq.p99':>7}{'éq.max':>7}{'limite':>7}{'nous>lim':>9}{'nous.max':>9}")
for g in sorted(no):
    J=max(jp[g]) if jp[g] else 0; E=sorted(eq[g]); ep=E[int(len(E)*.99)] if E else 0; em=E[-1] if E else 0
    lim = ep if g=='dialogues' else max(J, ep)
    over=sorted([x for x in no[g] if x[0]>lim],reverse=True)
    rap[g]={'limite':lim,'jp_max':J,'equipe_p99':ep,'trop_larges':[(r,i,p,t) for p,r,i,t in over]}
    print(f"{g:32}{J:6}{ep:7}{em:7}{lim:7}{len(over):9}{max(no[g])[0]:9}")
json.dump(rap,open('travail/francais/largeurs_pixels.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
