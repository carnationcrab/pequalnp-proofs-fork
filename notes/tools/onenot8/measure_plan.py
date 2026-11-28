# Measure exactly the pieces rootblock() will put in the file for (K, t) split into n chunks:
# the NOT-first part (mask 0, ph 1) and n hash chunks (ph 0).
import sys, json
from chunk import run_chunk
from mk import hmask
from concurrent.futures import ThreadPoolExecutor
unit=sys.argv[1]; D=sys.argv[2]; K=int(sys.argv[3]); t=int(sys.argv[4]); n=int(sys.argv[5]); cap=int(sys.argv[6]); par=int(sys.argv[7]) if len(sys.argv)>7 else 3
rt=json.load(open(D+'/rt.json')); T=[tuple(e) for e in rt['rt1']+rt['rt2']+rt['rt3']]
jobs=[('m',0,1)]+[(i,hmask(n,i),0) for i in range(n)]
with ThreadPoolExecutor(par) as ex:
    futs=[(nm,ex.submit(run_chunk,unit,D,T,K,t,H,ph,cap,600,f'mp_{K}_{t}_{n}_{nm}')) for nm,H,ph in jobs]
    out=[]
    for nm,f in futs:
        r=f.result(); out.append(r); print(f'K={K} t={t} n={n} piece {nm}:',r,flush=True)
print('SUMMARY',K,t,n,'total',round(sum(r[1] for r in out),1),'max peak',max(r[2] for r in out),'max time',max(r[1] for r in out),'results',sorted(set(r[0] for r in out)),flush=True)
