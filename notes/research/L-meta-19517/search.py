# Search for an AND/OR/NOT circuit of fan-in two with at most 10 gates that represents the
# 5 by 5 bipartite graph with mask 7876468 on the one-a-side promise (unit L-meta-19517).
#
#   python3 search.py <s>      SAT search, exactly s gates in normal form, all cases except read-once
#   python3 search.py <s> <i>  one case
#   python3 search.py ro       read-once formulas on every variable set (covers t = s - (k - 1))
#
# Normal form (loses nothing for "at most 10 gates"): no wire is constant on the 25 promise
# inputs, all wires differ on them, no NOT of a NOT, every read input and every gate but the
# last is used, the last gate is the output.  A case is (U, t): U = the inputs left unread,
# t = the exact number of NOT gates (t = 0 is the checked AND/OR floor of 11).
# Needs python-sat and numpy.
import sys, itertools, time, json, multiprocessing as mp
from pysat.solvers import Cadical153
from pysat.card import CardEnc
MASK=7876468
ROWS=[];TGT=[]
for u in range(5):
    for v in range(5): ROWS.append((1<<u)|(1<<(5+v))); TGT.append((MASK>>(5*u+v))&1)
def synth3(read, s, t):
    """read: list of input indices (0..9) that are read (each at least once). exactly t NOT gates, s gates."""
    R=25; nin=len(read); vid=[0]
    def nv(): vid[0]+=1; return vid[0]
    cl=[]; TRUE=nv(); cl.append([TRUE])
    val=[[TRUE if (ROWS[r]>>j)&1 else -TRUE for r in range(R)] for j in read]
    def add(c):
        c2=[]
        for l in c:
            if l==TRUE: return
            if l==-TRUE: continue
            c2.append(l)
        cl.append(c2)
    sel=[]; typ=[]; isnot=[]
    for g in range(s):
        n=nin+g; tv=nv(); typ.append(tv); v=[nv() for _ in range(R)]
        P={}
        for k in range(n):
            P[(k,k)]=nv()
            for j in range(k): P[(j,k)]=nv()
        sel.append(P); lits=list(P.values()); cl.append(lits)
        prev=None
        for x in lits:
            a=nv(); cl.append([-x,a])
            if prev is not None: cl.append([-prev,a]); cl.append([-x,-prev])
            prev=a
        nn=nv(); isnot.append(nn)
        for (j,k),sv in P.items():
            if j==k: cl.append([-sv,nn]); cl.append([-sv,-tv])
            else: cl.append([-sv,-nn])
            for r in range(R):
                a=val[j][r]; b=val[k][r]; o=v[r]
                if j==k: add([-sv,-o,-a]); add([-sv,o,a])
                else:
                    add([-sv,-o,a,b]); add([-sv,o,-a,-b]); add([-sv,-tv,o,-a]); add([-sv,-tv,o,-b]); add([-sv,tv,-o,a]); add([-sv,tv,-o,b])
        cl.append(v[:]); cl.append([-x for x in v])
        for h in range(g): cl.append([-P[(nin+h,nin+h)],-isnot[h]])
        val.append(v)
    for r in range(R): cl.append([val[nin+s-1][r] if TGT[r] else -val[nin+s-1][r]])
    for w in range(nin+s-1):
        cl.append([sel[h][p] for h in range(max(0,w-nin+1),s) for p in sel[h] if w in p])
    for g in range(s-1):
        n=nin+g
        for (j,k),a in sel[g].items():
            for (j2,k2),b in sel[g+1].items():
                if k2==n: continue
                if (k2,j2)<(k,j): cl.append([-a,-b])
                if (k2,j2)==(k,j) and j!=k: cl.append([-a,-b,-typ[g]]); cl.append([-a,-b,typ[g+1]])
    W=nin+s
    for a in range(W):
        for b in range(max(a+1,nin),W):
            ds=[]
            for r in range(R):
                x=val[a][r]; y=val[b][r]
                if x in (TRUE,-TRUE): ds.append(-y if x==TRUE else y)
                else:
                    d=nv(); cl.append([-d,x,y]); cl.append([-d,-x,-y]); ds.append(d)
            cl.append(ds)
    ce=CardEnc.equals(lits=isnot,bound=t,top_id=vid[0]); cl+=ce.clauses
    sol=Cadical153(bootstrap_with=cl)
    if not sol.solve(): return None
    m=set(l for l in sol.get_model() if l>0); out=[]
    for g in range(s):
        (j,k)=[p for p,x in sel[g].items() if x in m][0]
        mp_=lambda x: read[x] if x<nin else 10+(x-nin)
        out.append(('not',mp_(j),mp_(j)) if j==k else (('or' if typ[g] in m else 'and'),mp_(j),mp_(k)))
    return out
def cases(s):
    Us=[()]+[(u,) for u in range(5)]+[(c,) for c in (5,7,8,9)]+[(5,6)]+[(u,c) for u in range(5) for c in (5,7,8,9)]+[(u,5,6) for u in range(5)]
    out=[]
    for U in Us:
        k=10-len(U); b_min=k-1
        for t in range(1, s-b_min): out.append((U,t))   # t = s-b_min is the read-once case, settled by ro.py
    # hardest last: sort by k descending? smaller k first
    return sorted(out,key=lambda c:(10-len(c[0]),c[1]))
def job(args):
    U,t,s=args; read=[i for i in range(10) if i not in U]; t0=time.time()
    c=synth3(read,s,t)
    return (U,t,s,c,round(time.time()-t0,1))
def read_once(maxk):
    import numpy as np
    MASK=7876468
    FULL=(1<<25)-1
    pts=[(u,v) for u in range(5) for v in range(5)]
    T=0
    for i,(u,v) in enumerate(pts):
        if (MASK>>(5*u+v))&1: T|=1<<i
    var=[]
    for j in range(10):
        m=0
        for i,(u,v) in enumerate(pts):
            if (j<5 and u==j) or (j>=5 and v==j-5): m|=1<<i
        var.append(m)
    G={}
    def get(S):
        return G[S]
    t0=time.time()
    for k in range(1,maxk+1):
        tot=0; mx=0
        for S in itertools.combinations(range(10),k):
            if k==1:
                a=np.array(sorted([var[S[0]], FULL^var[S[0]]]),dtype=np.uint32)
            else:
                parts=[]
                rest=S[1:]
                for r in range(0,k-1):
                    for extra in itertools.combinations(rest,r):
                        A=(S[0],)+extra; B=tuple(x for x in S if x not in A)
                        ga=G[A]; gb=G[B]
                        parts.append(np.unique(np.bitwise_and.outer(ga,gb).ravel()))
                a=np.unique(np.concatenate(parts))
                a=np.unique(np.concatenate([a, a^np.uint32(FULL)]))
                a=a[(a!=0)&(a!=FULL)]
            G[S]=a; tot+=len(a); mx=max(mx,len(a))
            if T in set(a.tolist()) if len(a)<5_000_000 else (np.searchsorted(a,T)<len(a) and a[np.searchsorted(a,T)]==T):
                print('TARGET in G',S,flush=True)
        print('k',k,'sets',len(list(itertools.combinations(range(10),k))),'total',tot,'max',mx,round(time.time()-t0,1),flush=True)

    # filtered top check for larger sets: T = f AND g, or (NOT T) = f AND g
    def sup(a,t): return a[(a & np.uint32(t))==np.uint32(t)]
    for k in range(maxk+1,11):
        for S in itertools.combinations(range(10),k):
            hit=False
            for tgt in (T, FULL^T):
                rest=S[1:]
                for r in range(0,k-1):
                    for extra in itertools.combinations(rest,r):
                        A=(S[0],)+extra; B=tuple(x for x in S if x not in A)
                        if len(A)>maxk or len(B)>maxk: 
                            # one side is a single literal or small; the big side is not stored
                            small=A if len(A)<len(B) else B
                            fa=sup(G[small],tgt)
                            if len(fa): print('UNRESOLVED split',A,B,flush=True); hit=True
                            continue
                        fa=sup(G[A],tgt); fb=sup(G[B],tgt)
                        if len(fa)==0 or len(fb)==0: continue
                        o=np.bitwise_and.outer(fa,fb)
                        if (o==np.uint32(tgt)).any():
                            i,j=np.argwhere(o==np.uint32(tgt))[0]
                            print('FOUND',S,A,B,int(fa[i]),int(fb[j]),tgt==T,flush=True); hit=True
            print('k',k,'S',S,'hit' if hit else 'none',round(time.time()-t0,1),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='ro': read_once(8); sys.exit(0)
    s=int(sys.argv[1]); cs=cases(s); print(len(cs),'cases',flush=True)
    if len(sys.argv)>2:
        i=int(sys.argv[2]); U,t=cs[i]; print(job((U,t,s)),flush=True)
    else:
        with mp.Pool(4) as p:
            for U,t,s_,c,dt in p.imap_unordered(job,[(U,t,s) for U,t in cs]):
                print('U',U,'t',t,'SAT' if c else 'UNSAT',dt,json.dumps(c) if c else '',flush=True)
