import sys, itertools, time, json
from pysat.solvers import Cadical153
def sop(E, n1, k, nin=8):
    """n1 OR-gates (sums over variables), k AND gates of two nodes, k-1 ORs. returns gate list or None"""
    Es=set(frozenset(e) for e in E)
    vid=[0]
    def nv(): vid[0]+=1; return vid[0]
    cl=[]
    def exactly_one(lits):
        cl.append(list(lits))
        for a,b in itertools.combinations(lits,2): cl.append([-a,-b])
    TRUE=nv(); cl.append([TRUE])
    mem=[[TRUE if v==j else -TRUE for v in range(nin)] for j in range(nin)]
    sums=[]
    for g in range(n1):
        n=nin+g
        P={(j,k2):nv() for k2 in range(n) for j in range(k2)}
        exactly_one(list(P.values()))
        m=[nv() for _ in range(nin)]
        for (j,k2),sv in P.items():
            for v in range(nin):
                a=mem[j][v]; b=mem[k2][v]
                for c in ([-sv,-m[v],a,b],[-sv,m[v],-a],[-sv,m[v],-b]):
                    if TRUE in c: continue
                    cl.append([l for l in c if l!=-TRUE])
        mem.append(m); sums.append(P)
    N=nin+n1
    ands=[]; LM=[]; RM=[]
    for h in range(k):
        P={(j,k2):nv() for k2 in range(N) for j in range(k2)}
        exactly_one(list(P.values()))
        Lm=[nv() for _ in range(nin)]; Rm=[nv() for _ in range(nin)]
        for (j,k2),sv in P.items():
            for v in range(nin):
                for X,node in ((Lm,j),(Rm,k2)):
                    a=mem[node][v]
                    for c in ([-sv,-X[v],a],[-sv,X[v],-a]):
                        if TRUE in c: continue
                        cl.append([l for l in c if l!=-TRUE])
        for u in range(nin):
            for v in range(nin):
                if frozenset((u,v)) not in Es: cl.append([-Lm[u],-Rm[v]])
        ands.append(P); LM.append(Lm); RM.append(Rm)
    for (u,v) in E:
        c=[]
        for h in range(k):
            x=nv(); cl.append([-x,LM[h][u]]); cl.append([-x,RM[h][v]]); c.append(x)
            y=nv(); cl.append([-y,LM[h][v]]); cl.append([-y,RM[h][u]]); c.append(y)
        cl.append(c)
    # each sum gate used
    for g in range(n1):
        n=nin+g
        cl.append([sums[h][(a,b)] for h in range(g+1,n1) for (a,b) in sums[h] if n in (a,b)]+[ands[h][(a,b)] for h in range(k) for (a,b) in ands[h] if n in (a,b)])
    # symmetry among sums: ordering by pair colex when not dependent
    for g in range(n1-1):
        n=nin+g
        for (j,k2),a in sums[g].items():
            for (j2,k3),b in sums[g+1].items():
                if k3==n: continue
                if (k3,j2)<(k2,j): cl.append([-a,-b])
    for h in range(k-1):
        for p,a in ands[h].items():
            for p2,b in ands[h+1].items():
                if (p2[1],p2[0])<(p[1],p[0]): cl.append([-a,-b])
    sol=Cadical153(bootstrap_with=cl)
    if not sol.solve(): return None
    M=set(l for l in sol.get_model() if l>0)
    gates=[]
    for g in range(n1):
        p=[q for q,x in sums[g].items() if x in M][0]; gates.append(('or',p[0],p[1]))
    for h in range(k):
        p=[q for q,x in ands[h].items() if x in M][0]; gates.append(('and',p[0],p[1]))
    base=nin+n1
    cur=base
    for h in range(1,k):
        gates.append(('or',cur,base+h)); cur=nin+len(gates)-1
    def f(x): return int(any((x>>a)&1 and (x>>b)&1 for a,b in E))
    def ev(x):
        w=[(x>>j)&1 for j in range(nin)]
        for op,i,j in gates: w.append((w[i]|w[j]) if op=='or' else (w[i]&w[j]))
        return w[-1]
    assert all(ev(x)==f(x) for x in range(1<<nin)), gates
    return gates
if __name__=='__main__':
    l=[int(t) for t in sys.argv[1].split(',')]
    E=[(l[2*i],l[2*i+1]) for i in range(len(l)//2)]
    for s in range(int(sys.argv[2]),int(sys.argv[3])+1):
        found=None
        for k in range(1,(s+1)//2+1):
            n1=s-(2*k-1)
            if n1<0: continue
            t0=time.time(); c=sop(E,n1,k)
            print('s',s,'k',k,'n1',n1,'SAT' if c else 'UNSAT',round(time.time()-t0,1),flush=True)
            if c: found=c; break
        if found: print('WIT',s,json.dumps(found),flush=True); break
