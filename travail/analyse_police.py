import json,sys,collections
sys.path.insert(0,'.'); sys.path.insert(0,'travail')
exec(open('travail/analyse_mod.py',encoding='utf-8').read().split('# 1. japonais')[0])
police=set(json.load(open('travail/francais/police_caracteres.json',encoding='utf-8')))
m=collections.defaultdict(list)
for rel,rows in final.items():
    for i,(t,s,a) in enumerate(rows):
        for ch in set(visible(t)):
            if ch not in police and ch not in '\n\t ':
                m[(ch,a)].append(f'{rel}#{i}: {t[:70]!r}')
for (ch,a),v in sorted(m.items(),key=lambda x:-len(x[1])):
    print(repr(ch),f'U+{ord(ch):04X}',a,len(v)); [print('    ',x) for x in v[:3]]
