"""Witness search from neighbours: take the AND/OR witnesses of merged six-input siblings, relabel the
inputs so their function is as close as possible to the target, then search small edits of the circuit.
usage: nbr.py <T> <K> [how many starts]"""
import sys, re, json, itertools, time, random
VAR=[sum(1<<x for x in range(64) if (x>>i)&1) for i in range(6)]
def ev(c, perm=None):
    w=VAR[:] if perm is None else [VAR[perm[i]] for i in range(6)]
    for op,a,b in c: w.append(w[a]&w[b] if op=='and' else w[a]|w[b])
    return w
def load(path='wit_lines.txt'):
    db=[]
    for l in open(path):
        m=re.match(r'\s*⟨\[(.*)\], (\d+)⟩\s*$',l)
        if not m: continue
        gs=re.findall(r'⟨\.(and|or), \[(\d+), (\d+)\]⟩',m.group(1))
        if len(gs)!=len(re.findall(r'⟨\.',m.group(1))): continue
        c=[(o,int(a),int(b)) for o,a,b in gs]
        if any(a>=6+i or b>=6+i for i,(o,a,b) in enumerate(c)) or int(m.group(2))!=6+len(c)-1: continue
        db.append(c)
    return db
def relabel(c, perm):
    return [(o, perm[a] if a<6 else a, perm[b] if b<6 else b) for o,a,b in c]
def pc(x): return bin(x).count('1')
def edits1(c, T):
    """all circuits one edit away; yields (distance, circuit)"""
    n=len(c)
    for g in range(n):
        o,a,b=c[g]
        cands=[('or' if o=='and' else 'and',a,b)]
        for x in range(6+g):
            if x!=a and x!=b: cands.append((o,x,b)); cands.append((o,a,x))
        for nc in cands:
            d=c[:g]+[nc]+c[g+1:]
            yield pc(ev(d)[-1]^T), d
def grow(c):
    """insert one gate (a copy-like OR of the output with an input keeps the function), so K-1 -> K"""
    out=[]
    n=len(c)
    for pos in range(n+1):
        for a in range(6+pos):
            for b in range(a):
                for o in ('and','or'):
                    d=[(oo, aa+(1 if aa>=6+pos else 0), bb+(1 if bb>=6+pos else 0)) for oo,aa,bb in c]
                    d=d[:pos]+[(o,b,a)]+d[pos:]
                    out.append(d)
    return out
def search(T, K, starts=40, tmax=600, seed=1):
    db=load(); rnd=random.Random(seed); t0=time.time()
    perms=list(itertools.permutations(range(6)))
    cand=[]
    for c in db:
        if len(c) not in (K, K-1): continue
        best=min((pc(ev(c,p)[-1]^T),p) for p in perms)
        cand.append((best[0], len(c), relabel(c,best[1])))
    import os
    if os.environ.get('SKIP0'): cand=[x for x in cand if x[0]>0]
    cand.sort(key=lambda x:(x[0],-x[1]))
    print('database',len(db),'usable',len(cand),'closest distances',[x[0] for x in cand[:12]],round(time.time()-t0,1),'s',flush=True)
    for d0,n,c in cand[:starts]:
        if time.time()-t0>tmax: break
        pool=[c] if n==K else None
        if n==K-1:
            # try every one-gate insertion that brings the function closer (keep the 30 best)
            gs=sorted(((pc(ev(d)[-1]^T) if True else 0, d) for d in grow(c)), key=lambda x:x[0])[:30]
            if gs and gs[0][0]==0: return gs[0][1]
            pool=[d for _,d in gs]
        for c0 in pool:
            cur=c0; dcur=pc(ev(cur)[-1]^T)
            for step in range(12):       # steepest descent with one-edit moves, then try two edits
                best=min(edits1(cur,T), key=lambda x:x[0])
                if best[0]==0: return best[1]
                if best[0]<dcur: cur,dcur=best[1],best[0]
                else: break
            # two-edit neighbourhood from the local optimum (sampled)
            E=[x for x in edits1(cur,T)]; E.sort(key=lambda x:x[0])
            for d1,c1 in E[:40]:
                b2=min(edits1(c1,T), key=lambda x:x[0])
                if b2[0]==0: return b2[1]
        print('start at distance',d0,'size',n,'-> no hit',round(time.time()-t0,1),'s',flush=True)
    return None
if __name__=='__main__':
    T=int(sys.argv[1]); K=int(sys.argv[2]); st=int(sys.argv[3]) if len(sys.argv)>3 else 40
    c=search(T,K,st)
    print(json.dumps(dict(K=K, ok=(ev(c)[-1]==T) if c else None, circ=c)),flush=True)
