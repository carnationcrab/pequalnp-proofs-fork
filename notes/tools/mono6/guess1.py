"""Try every gate on two inputs as the first gate of a K-gate witness (kernel search with that gate free).
usage: guess1.py <unit> <T> <base dir> <K> [procs]"""
import sys, json, itertools, subprocess, os, time
from concurrent.futures import ThreadPoolExecutor
unit=sys.argv[1]; T=sys.argv[2]; B=sys.argv[3]; K=sys.argv[4]; NP=int(sys.argv[5]) if len(sys.argv)>5 else 3
gs=[[op,a,b] for a,b in itertools.combinations(range(6),2) for op in ('and','or')]; t0=time.time()
def work(g):
    r=subprocess.run(['python3','chain.py',unit,T,B,K,json.dumps([g])],capture_output=True,text=True,env=dict(os.environ,THREADS='1'))
    try: out=json.loads(r.stdout.strip().split('\n')[-1])
    except Exception: out={'found':None,'scanned':-1}
    print(g,'->','YES next '+str(out.get('next_pairs')) if out.get('found') else ('no' if out.get('scanned')==out.get('of') else 'incomplete %s/%s'%(out.get('scanned'),out.get('of'))),out.get('secs'),'s',round(time.time()-t0),flush=True)
    return g,out
with ThreadPoolExecutor(NP) as ex: res=list(ex.map(work,gs))
hits=[(g,o['next_pairs']) for g,o in res if o.get('found')]
json.dump(hits,open(B+'/guess1.json','w')); print('HITS',hits,flush=True)
