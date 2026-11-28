"""Bound tables for the heavier six-input engine: Z over 12 bits (bit i: input i = 0, bit 6+i: input i = 1)."""
import sys, os, json, itertools
G=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(G,'..','gen'))
import oracle
unit=sys.argv[1]; D=sys.argv[2]
def ok(c): return not any((x+6) in c for x in c if x<6)
def Zs(k): return sorted(sum(1<<v for v in c) for c in itertools.combinations(range(12),k) if ok(c))
if os.path.exists(D+'/rt32.json'):
    c=json.load(open(D+'/rt32.json')); rt3=[tuple(e) for e in c['rt3']]; rt2=[tuple(e) for e in c['rt2']]
else:
    rt3=[e for e in oracle.level(D,unit,'h3',[],Zs(3),nproc=3) if e[1]>=1]; print('rt3',len(rt3),flush=True)
    rt2=[e for e in oracle.level(D,unit,'h2',rt3,Zs(2),nproc=3) if e[1]>=1]; print('rt2',rt2,flush=True)
    json.dump(dict(rt3=rt3,rt2=rt2),open(D+'/rt32.json','w'))
rt1=[e for e in oracle.level_capped(D,unit,'h1',rt2+rt3,Zs(1),par=2,cap=6000,tmax=150) if e[1]>=1]; print('rt1',rt1,flush=True)
json.dump(dict(rt3=rt3,rt2=rt2,rt1=rt1),open(D+'/rt.json','w'))
