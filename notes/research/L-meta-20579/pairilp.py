import sys,itertools
from ortools.sat.python import cp_model
sets=[]
for line in open(sys.argv[1]):
    a,b,c,d=[int(x,16) for x in line.split()]
    sets.append(a|(b<<32)); sets.append(c|(d<<32))
els=[[i for i in range(64) if s>>i&1] for s in sets]
print("sets",len(sets),"inc",sum(map(len,els)))
occ={}
for si,e in enumerate(els):
    for p in itertools.combinations(e,2): occ.setdefault(p,[]).append(si)
shared={p:v for p,v in occ.items() if len(v)>=2}
print("shared pairs",len(shared),"by multiplicity",{k:sum(1 for v in shared.values() if len(v)==k) for k in range(2,8)})
m=cp_model.CpModel()
x={p:m.NewBoolVar("x") for p in shared}
y={(p,s):m.NewBoolVar("y") for p,v in shared.items() for s in v}
for (p,s),v in y.items(): m.AddImplication(v,x[p])
for si,e in enumerate(els):
    for z in e:
        vs=[y[(p,si)] for p in shared if z in p and si in shared[p]]
        if len(vs)>1: m.AddAtMostOne(vs)
m.Maximize(sum(y.values())-sum(x.values()))
sv=cp_model.CpSolver(); sv.parameters.max_time_in_seconds=60; sv.parameters.num_workers=1
r=sv.Solve(m); print(sv.StatusName(r),"pair-level saving",sv.ObjectiveValue(),"bound",sv.BestObjectiveBound(), "=> OR gates",sum(map(len,els))-len(sets)-int(sv.ObjectiveValue()))
