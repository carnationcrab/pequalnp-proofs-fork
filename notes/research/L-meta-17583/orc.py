# L-meta-17583 model: wires = inputs (10 live vars), gates g = AND(list1) OR AND(list2) over earlier wires, output = AND(list).
# SAT search for a circuit with N gates agreeing with f_{G-v} on a chosen set of rows.
import sys, itertools, time
from pysat.solvers import Cadical153
EDGES=[(0,9),(0,10),(1,4),(1,8),(2,5),(2,10),(3,6),(3,7),(4,8),(4,10),(5,8),(5,9),(6,7),(6,10),(7,9),(8,9)]
def setup(v):
    live=[u for u in range(11) if u!=v]
    E=[(live.index(a),live.index(b)) for a,b in EDGES if a!=v and b!=v]
    return live,E
def f(E,t): return any(t>>a&1 and t>>b&1 for a,b in E)
def search(E,nin,N,rows,verbose=False):
    nv=[0]
    def new():
        nv[0]+=1; return nv[0]
    cl=[]
    R=len(rows)
    val=[[new() for _ in range(R)] for _ in range(N)]
    sel=[[[new() for _ in range(nin+g)] for g in range(N)] for _ in range(2)]
    P=[[[new() for _ in range(R)] for g in range(N)] for _ in range(2)]
    fin=[new() for _ in range(nin+N)]
    def wl(w,ti):
        t=rows[ti]
        if w<nin: return ('c', t>>w&1)
        return ('v', val[w-nin][ti])
    for g in range(N):
        for ti in range(R):
            for s in range(2):
                p=P[s][g][ti]; big=[p]
                for w in range(nin+g):
                    k,x=wl(w,ti); a=sel[s][g][w]
                    if k=='c':
                        if not x: cl.append([-a,-p]); big.append(a)
                    else:
                        cl.append([-a,-p,x])
                        z=new(); cl.append([-z,a]); cl.append([-z,-x]); big.append(z)
                cl.append(big)
            vv=val[g][ti]
            cl+= [[-P[0][g][ti],vv],[-P[1][g][ti],vv],[-vv,P[0][g][ti],P[1][g][ti]]]
    for ti in range(R):
        t=rows[ti]
        if f(E,t):
            for w in range(nin+N):
                k,x=wl(w,ti)
                if k=='c':
                    if not x: cl.append([-fin[w]])
                else: cl.append([-fin[w],x])
        else:
            big=[]
            for w in range(nin+N):
                k,x=wl(w,ti)
                if k=='c':
                    if not x: big.append(fin[w])
                else:
                    z=new(); cl.append([-z,fin[w]]); cl.append([-z,-x]); big.append(z)
            cl.append(big)
    S=Cadical153(bootstrap_with=cl)
    ok=S.solve()
    if not ok: S.delete(); return None
    m=set(x for x in S.get_model() if x>0); S.delete()
    gates=[([w for w in range(nin+g) if sel[0][g][w] in m],[w for w in range(nin+g) if sel[1][g][w] in m]) for g in range(N)]
    return gates,[w for w in range(nin+N) if fin[w] in m]
def evalc(nin,gates,out,t):
    w=[t>>i&1 for i in range(nin)]
    for l1,l2 in gates: w.append(int(all(w[i] for i in l1) or all(w[i] for i in l2)))
    return int(all(w[i] for i in out))
def cegar(E,nin,N,rows):
    rows=list(rows)
    while True:
        r=search(E,nin,N,rows)
        if r is None: return None,rows
        gates,out=r
        bad=[t for t in range(1<<nin) if evalc(nin,gates,out,t)!=f(E,t)]
        if not bad: return (gates,out),rows
        bad.sort(key=lambda t:bin(t).count("1")); rows+=bad[:8]
if __name__=="__main__":
    v=int(sys.argv[1]); live,E=setup(v); nin=10
    lo,hi=int(sys.argv[2]),int(sys.argv[3])
    slice2=[t for t in range(1<<nin) if bin(t).count("1")<=2]
    print("v",v,"edges",len(E))
    for N in range(lo,hi+1):
        t0=time.time(); r,rows=cegar(E,nin,N,slice2)
        print("N",N,"->","none (rows used %d)"%len(rows) if r is None else "FOUND %r"%(r,),"%.1fs"%(time.time()-t0),flush=True)
        if r is not None: break
