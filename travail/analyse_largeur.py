import json,sys,collections
sys.path.insert(0,'.'); sys.path.insert(0,'travail')
exec(open('travail/analyse_mod.py',encoding='utf-8').read().split('# 1. japonais')[0])
def w(t): return max(len(visible(l)) for l in t.split('\n'))
by=collections.defaultdict(lambda: collections.defaultdict(list))
for rel,rows in final.items():
    grp = rel.split('/')[0] if '/' in rel else rel
    for i,(t,s,a) in enumerate(rows):
        if a!='original' and t.strip(): by[grp][a].append((w(t),rel,i,t))
print(f"{'fichier':38} {'éq.max':>6} {'éq.p99':>6} {'nous.max':>8} {'>éq.max':>7}")
for g in sorted(by):
    eq=sorted(x[0] for x in by[g]['equipe']); no=sorted(by[g]['nous'])
    if not no: continue
    emax=eq[-1] if eq else 0; ep=eq[int(len(eq)*.99)] if eq else 0
    over=[x for x in no if eq and x[0]>emax]
    print(f"{g:38} {emax:6} {ep:6} {no[-1][0]:8} {len(over):7}")
