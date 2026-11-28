"""Witness search: SAT for a K-gate AND/OR circuit that differs from a known sibling circuit in at most d gates.
usage: dsat.py <T> <K> <d> [starts] [procs]"""
import sys, os, json, time, itertools, multiprocessing as mp
from pysat.solvers import Solver
from pysat.card import CardEnc
import pin, nbr2
def near(T, base, d, tmax=60):
    K=len(base); rows=list(range(64)); tg=pin.tab(T); inputs=list(range(6))
    cl,vid,sel,typ,val,TRUE=pin.build(tg,rows,inputs,K,ordering=False)
    diff=[]
    for i,(o,a,b) in enumerate(base):
        vid[0]+=1; dv=vid[0]; diff.append(dv)
        cl.append([dv, sel[i][(min(a,b),max(a,b))]]); cl.append([dv, -typ[i] if o else typ[i]])     # typ true = OR
    ce=CardEnc.atmost(lits=diff,bound=d,top_id=vid[0]); cl+=ce.clauses
    sol=Solver(name='cadical153',bootstrap_with=cl)
    if not sol.solve(): return None
    return pin.decode(sol.get_model(),sel,typ,inputs,K)
def work(a):
    T,base,d=a
    try: return near(T,base,d)
    except Exception as e: return None
if __name__=='__main__':
    T=int(sys.argv[1]); K=int(sys.argv[2]); d=int(sys.argv[3]); st=int(sys.argv[4]) if len(sys.argv)>4 else 200; np_=int(sys.argv[5]) if len(sys.argv)>5 else 4
    db=nbr2.load(); perms=list(itertools.permutations(range(6))); cand=[]; t0=time.time()
    for c in db:
        if len(c)!=K: continue
        ds=sorted((nbr2.pc(nbr2.ev_out(nbr2.relabel(c,p))^T),p) for p in perms); seen=set()
        for dist,p in ds[:2]:
            r=nbr2.relabel(c,p)
            if dist>0 and r not in seen: seen.add(r); cand.append((dist,r))
    cand.sort(key=lambda x:x[0]); print('starts',len(cand),'closest',[x[0] for x in cand[:8]],flush=True)
    res=None
    with mp.Pool(np_) as pool:
        for i,r in enumerate(pool.imap_unordered(work,[(T,c,d) for _,c in cand[:st]],chunksize=1)):
            if r is not None: res=r; pool.terminate(); break
            if i%10==9: print('done',i+1,round(time.time()-t0),'s',flush=True)
    print(json.dumps(dict(K=K,d=d,ok=pin.check(T,res) if res else None,circ=res,secs=round(time.time()-t0))),flush=True)
