"""Second-stage triage for the eight-vertex one-NOT family: every root search that did not fit
as one piece is cut into hash chunks (a single hash value gets its own piece when a chunk is
too big).  Writes plan.json and the proof file when everything fits.
usage: feas2.py <unit>     env: CAP (MB resident per piece, default 6700), TOTAL (s, default 600)"""
import sys, os, json, subprocess
G=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,G)
from chunk import run_chunk
from mk import hmask
from concurrent.futures import ThreadPoolExecutor
unit=sys.argv[1]; D=f'{G}/u{unit}'
CAP=int(os.environ.get('CAP','6700')); TOTAL=float(os.environ.get('TOTAL','600'))
rt=json.load(open(D+'/rt.json')); T=[tuple(e) for e in rt['rt1']+rt['rt2']+rt['rt3']]
wit=json.load(open(D+'/wit.json')); s=len(wit)
feas={tuple(map(int,k.split(','))):v for k,v in json.load(open(D+'/feas.json')).items()}
total=sum(v[1] for v in feas.values() if v[0]=='none'); plan={}; ok=True
def pieces(K,t,masks,tag):
    jobs=[('m',0,1)]+[(i,m,0) for i,m in enumerate(masks)]
    with ThreadPoolExecutor(3) as ex:
        futs=[(nm,ex.submit(run_chunk,unit,D,T,K,t,H,ph,CAP,400,f'f2_{K}_{t}_{tag}_{nm}')) for nm,H,ph in jobs]
        return [(nm,)+f.result() for nm,f in futs]
for (K,t),v in sorted(feas.items(), key=lambda x:(x[0][0],-x[0][1])):
    if v[0]=='none': continue
    kind='r' if K==s-2 else 'p'; n=64 if t==1 else 16
    masks=[hmask(n,i) for i in range(n)]
    res=pieces(K,t,masks,str(n))
    bad=[r for r in res if r[1]!='none']
    if any(r[0]=='m' for r in bad) or any(r[1]=='FOUND' for r in bad): ok=False; print('K',K,'t',t,'fails:',bad[:3],flush=True); break
    extra=[]
    for r in bad:   # a chunk over the cap: give each of its hash values its own piece
        i=r[0]; singles=[1<<x for x in range(214) if (masks[i]>>x)&1]
        with ThreadPoolExecutor(2) as ex: rs=list(ex.map(lambda m: run_chunk(unit,D,T,K,t,m,0,CAP,400,f'f2s_{K}_{t}_{m.bit_length()}'),singles))
        if any(x[0]!='none' for x in rs): ok=False; print('K',K,'t',t,'single hash value does not fit:',rs,flush=True); break
        res=[x for x in res if x[0]!=i]+[('s',)+x for x in rs]; masks[i]=0; extra+=singles
    if not ok: break
    masks=[m for m in masks if m]+extra
    assert sum(masks)==2**214-1
    plan[f'{kind},{t}']=masks if extra else n
    tt=sum(r[2] for r in res); total+=tt
    print('K',K,'t',t,'pieces',len(res),'time',round(tt,1),'max peak',max(r[3] for r in res),flush=True)
print('total search time',round(total,1),'s',flush=True)
if ok and total<=TOTAL:
    json.dump(plan,open(D+'/plan.json','w'))
    r=subprocess.run(f'python3 {G}/mkfull.py {unit} {D} {D}/L_meta_{unit}.lean',shell=True,text=True,capture_output=True); print(r.stdout.strip(),r.stderr.strip()[-300:])
    print('FEASIBLE WITH CHUNKS',flush=True)
else: print('NOT FEASIBLE',flush=True)
