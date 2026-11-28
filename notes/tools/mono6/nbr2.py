"""Witness search from neighbours, second version: bigger database, several relabellings per sibling,
exhaustive two-edit search, run on several cores.   usage: nbr2.py <T> <K> [starts] [procs]"""
import sys, re, json, itertools, time, os, multiprocessing as mp
VAR=[sum(1<<x for x in range(64) if (x>>i)&1) for i in range(6)]
def ev_out(c):
    w=VAR[:]
    for op,a,b in c: w.append(w[a]&w[b] if op else w[a]|w[b])
    return w[-1]
def pc(x): return bin(x).count('1')
def load(path='wit_raw.txt'):
    txt=open(path).read(); db=set()
    for blk in txt.split('--\n'):
        m=re.search(r'⟨\[(.*?)\],\s*(\d+)⟩',blk,re.S)
        if not m: continue
        gs=re.findall(r'⟨\.(and|or|not), \[(\d+), (\d+)\]⟩',m.group(1))
        if not gs or len(gs)!=len(re.findall(r'⟨\.',m.group(1))) or any(g[0]=='not' for g in gs): continue
        c=tuple((g[0]=='and',int(g[1]),int(g[2])) for g in gs)
        if any(a>=6+i or b>=6+i or a==b for i,(o,a,b) in enumerate(c)) or int(m.group(2))!=6+len(c)-1: continue
        db.add(c)
    return list(db)
def relabel(c,p): return tuple((o,p[a] if a<6 else a,p[b] if b<6 else b) for o,a,b in c)
def edits(c):
    n=len(c)
    for g in range(n):
        o,a,b=c[g]
        yield c[:g]+((not o,a,b),)+c[g+1:]
        for x in range(6+g):
            if x!=a and x!=b:
                yield c[:g]+((o,x,b),)+c[g+1:]; yield c[:g]+((o,a,x),)+c[g+1:]
def grow(c):
    n=len(c)
    for pos in range(n+1):
        for a in range(6+pos):
            for b in range(a):
                for o in (True,False):
                    d=tuple((oo,aa+(1 if aa>=6+pos else 0),bb+(1 if bb>=6+pos else 0)) for oo,aa,bb in c)
                    yield d[:pos]+((o,b,a),)+d[pos:]
def work(args):
    T,K,c=args
    starts=[c] if len(c)==K else None
    if starts is None:
        best=sorted(((pc(ev_out(d)^T),d) for d in grow(c)),key=lambda x:x[0])
        if best and best[0][0]==0: return best[0][1]
        starts=[d for _,d in best[:6]]
    for c0 in starts:
        E1=sorted(((pc(ev_out(d)^T),d) for d in edits(c0)),key=lambda x:x[0])
        if E1[0][0]==0: return E1[0][1]
        for d1,c1 in (E1 if len(c)==K else E1[:60]):
            for d in edits(c1):
                if ev_out(d)==T: return d
    return None
if __name__=='__main__':
    T=int(sys.argv[1]); K=int(sys.argv[2]); st=int(sys.argv[3]) if len(sys.argv)>3 else 200; np_=int(sys.argv[4]) if len(sys.argv)>4 else 4
    db=load(); t0=time.time(); perms=list(itertools.permutations(range(6))); cand=[]
    for c in db:
        if len(c) not in (K,K-1): continue
        ds=sorted((pc(ev_out(relabel(c,p))^T),p) for p in perms)
        seen=set()
        for d,p in ds[:3]:
            r=relabel(c,p)
            if d>0 and r not in seen: seen.add(r); cand.append((d,-len(c),r))
    cand.sort()
    print('database',len(db),'starts available',len(cand),'closest',[x[0] for x in cand[:10]],round(time.time()-t0,1),'s',flush=True)
    res=None
    with mp.Pool(np_) as pool:
        for i,r in enumerate(pool.imap_unordered(work,[(T,K,c) for _,_,c in cand[:st]],chunksize=1)):
            if r is not None: res=r; pool.terminate(); break
            if i%20==19: print('done',i+1,round(time.time()-t0),'s',flush=True)
    out=[('and' if o else 'or',a,b) for o,a,b in res] if res else None
    print(json.dumps(dict(K=K,ok=(ev_out(res)==T) if res else None,circ=out,secs=round(time.time()-t0))),flush=True)
