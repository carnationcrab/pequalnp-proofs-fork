import sys, os, json, itertools
G=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(G,'..','gen'))
import oracle
unit=sys.argv[1]; D=sys.argv[2]
meta=json.load(open(D+'/meta.json')); mins=meta['mins']
def alive(Z): return any(m & Z == 0 for m in mins)
Z3=sorted(z for z in (sum(1<<v for v in c) for c in itertools.combinations(range(6),3)) if alive(z))
Z2=sorted(z for z in (sum(1<<v for v in c) for c in itertools.combinations(range(6),2)) if alive(z))
Z1=[1<<v for v in range(6)]
if os.path.exists(D+'/rt32.json'):
    c=json.load(open(D+'/rt32.json')); rt3=[tuple(e) for e in c['rt3']]; rt2=[tuple(e) for e in c['rt2']]
else:
    rt3=[e for e in oracle.level(D,unit,'rt3',[],Z3,nproc=2) if e[1]>=1]; print('rt3',rt3,flush=True)
    rt2=[e for e in oracle.level(D,unit,'rt2',rt3,Z2,nproc=2) if e[1]>=1]; print('rt2',rt2,flush=True)
    json.dump(dict(rt3=rt3,rt2=rt2),open(D+'/rt32.json','w'))
rt1=oracle.level_capped(D,unit,'rt1',rt2+rt3,Z1,par=2,cap=5500,tmax=120); print('rt1',rt1,flush=True)
json.dump(dict(rt3=rt3,rt2=rt2,rt1=rt1),open(D+'/rt.json','w'))
