import json,re,collections,sys
sys.path.insert(0,'.'); sys.path.insert(0,'travail')
exec(open('travail/analyse_mod.py',encoding='utf-8').read().split('# 1. japonais')[0])
FW=re.compile('[　-〿＀-￯・]')  # ponctuation / pleine chasse japonaise
c1=collections.Counter(); ex=collections.defaultdict(list)
for rel,rows in final.items():
    for i,(t,s,a) in enumerate(rows):
        if a=='original': continue
        for ch in set(FW.findall(visible(t))):
            c1[(ch,a)]+=1; ex[(ch,a)].append(f'{rel}#{i}: {t[:60]!r}')
for k,v in sorted(c1.items(),key=lambda x:-x[1]):
    print(repr(k[0]),hex(ord(k[0])),k[1],k[1] and ex[k][0])
print('----')
for k,v in sorted(c1.items(),key=lambda x:-x[1]): print(repr(k[0]),k[1],v)
for k in ex:
    if k[1]=='nous' or k[0] in '。！？':
        for x in ex[k][:12]: print('  ',k[1],x)
