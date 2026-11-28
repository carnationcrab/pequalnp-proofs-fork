"""Guess the input-level gates of a witness from the closest siblings and test each guess with the kernel search.
usage: sibchain.py <unit> <T> <base dir> <K> [how many guesses]"""
import sys, json, itertools, subprocess, time, os
import nbr2
unit=sys.argv[1]; T=int(sys.argv[2]); B=sys.argv[3]; K=int(sys.argv[4]); N=int(sys.argv[5]) if len(sys.argv)>5 else 40
db=nbr2.load(); perms=list(itertools.permutations(range(6))); cand=[]
for c in db:
    if len(c)!=K: continue
    ds=sorted((nbr2.pc(nbr2.ev_out(nbr2.relabel(c,p))^T),p) for p in perms)
    for dist,p in ds[:2]:
        if dist>0: cand.append((dist,nbr2.relabel(c,p)))
cand.sort(key=lambda x:x[0]); seen=[]; t0=time.time()
for dist,c in cand:
    gs=sorted(set(('and' if o else 'or',min(a,b),max(a,b)) for o,a,b in c if a<6 and b<6))
    if len(gs)<3 or gs in seen: continue
    seen.append(gs)
    if len(seen)>N: break
    r=subprocess.run(['python3','chain.py',unit,str(T),B,str(K),json.dumps([list(g) for g in gs])],capture_output=True,text=True)
    try: out=json.loads(r.stdout.strip().split('\n')[-1])
    except Exception: out={'found':None,'err':r.stdout[-200:]+r.stderr[-200:]}
    print('distance',dist,'gates',gs,'->','YES next '+str(out.get('next_pairs')) if out.get('found') else out.get('found'),out.get('secs'),'s',round(time.time()-t0),flush=True)
    if out.get('found'):
        json.dump(dict(fixed=[list(g) for g in gs],next=out['next_pairs']),open(B+'/chain_hit.json','w')); break
