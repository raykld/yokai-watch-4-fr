import json,sys,collections,unicodedata
sys.path.insert(0,'.'); sys.path.insert(0,'travail')
exec(open('travail/analyse_mod.py',encoding='utf-8').read().split('# 1. japonais')[0])
def jw(l):  # largeur du japonais en demi-chasses
    l=visible(l); return sum(2 if unicodedata.east_asian_width(ch) in 'WF' else 1 for ch in l)
def w(t): return max(len(visible(l)) for l in t.split('\n'))
def jmax(t): return max(jw(l) for l in t.split('\n'))
res={}
for rel,rows in final.items():
    g = rel.split('/')[0] if '/' in rel else rel
    for i,(t,s,a) in enumerate(rows):
        if a!='nous' or not t.strip(): continue
        res.setdefault(g,[]).append((w(t),jmax(s),rel,i,t,len(t.rstrip('\n').split('\n')),len(s.rstrip('\n').split('\n'))))
lim={}
for rel,rows in final.items():
    g = rel.split('/')[0] if '/' in rel else rel
    for t,s,a in rows:
        m=jmax(s) if s.strip() else 0
        tw=w(t) if a=='equipe' and t.strip() else 0
        lim[g]=max(lim.get(g,0),m,tw if g not in ('event','map','shop_text','help_list_text') else 0)
out={}
for g,v in sorted(res.items()):
    L=lim[g] if g not in ('event','map') else 60
    over=[x for x in v if x[0]>L]
    # ligne par ligne : plus large que 1.25x son propre japonais ET que 30
    rel_over=[x for x in v if x[0]>max(30,x[1]*1.25) and x not in over]
    out[g]={'limite':L,'trop_larges':[(x[2],x[3],x[0],x[4]) for x in over]}
    print(f'{g:34} limite={L:3} trop larges={len(over):4}  (beaucoup plus que leur japonais: {len(rel_over)})')
json.dump(out,open('travail/francais/largeurs.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
