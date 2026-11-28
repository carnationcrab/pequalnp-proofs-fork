"""Root searches for the heavier six-input engine: measure, split heavy ones by hash value, write plan.json.
usage: feas13.py <unit> <dir> <s>      (s = witness size; checks size s-2 for every NOT count, s-1 for one or more)
A heavy search is scanned hash value by hash value inside one Lean process (times only), then the values are
packed into pieces of about PIECE seconds.  Calibration: an accepted sibling has pieces of 38 s / 6.6 GB resident."""
import sys, os, json, time, subprocess, re
G=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(G,'..','gen'))
from chunk import run_chunk
from oracle import LP, LEAN, pairs
from concurrent.futures import ThreadPoolExecutor
unit=sys.argv[1]; D=sys.argv[2]; s=int(sys.argv[3]); MM=json.load(open(D+'/meta.json'))['MM']
rt=json.load(open(D+'/rt.json')); T=[tuple(e) for e in rt['rt1']+rt['rt2']+rt['rt3'] if e[1]>=6]
FF=2**MM-1; PIECE=float(os.environ.get('PIECE','24')); MAXONE=float(os.environ.get('MAXONE','60'))
def scan(K,t,res,tag):
    src=f"""import Eng{unit}
open Lean Meta Elab Command PEqualNP.Outside.L_meta_{unit}
def TBL : List (ℕ × ℕ) := {pairs(T)}
noncomputable def qt (m ph : ℕ) : Bool := chk [] TBL 0 {K} {t} m ph
def rs : List Nat := {res}
run_cmd liftTermElabM do
  for x in rs do
    let t0 ← IO.monoMsNow
    let e := if x == {MM} then mkApp2 (mkConst ``qt) (mkNatLit 0) (mkNatLit 1) else mkApp2 (mkConst ``qt) (mkNatLit (2 ^ x)) (mkNatLit 0)
    let r ← ofExceptKernelException (Kernel.whnf (← getEnv) {{}} e)
    let t1 ← IO.monoMsNow
    IO.println s!"RES {{x}} {{if r.isConstOf ``Bool.true then 1 else 0}} {{t1 - t0}}"
"""
    fn=f'{D}/q_scan_{tag}.lean'; open(fn,'w').write(src)
    out=subprocess.run([LEAN,'--root=.',fn],cwd=D,env=dict(os.environ,LEAN_PATH=D+':'+LP),capture_output=True,text=True).stdout
    return {int(m.group(1)):(int(m.group(2)),int(m.group(3))/1000.0) for m in re.finditer(r'RES (\d+) (\d) (\d+)',out)}
plan={}; total=0.0; ok=True; t0=time.time()
jobs=[(s-2,t) for t in range(s-1)]+[(s-1,t) for t in range(1,s)]
with ThreadPoolExecutor(3) as ex: res=dict(zip(jobs,ex.map(lambda j: run_chunk(unit,D,T,j[0],j[1],FF,1,5000,30,f'w_{j[0]}_{j[1]}'),jobs)))
for (K,t),r in sorted(res.items()):
    if r[0]=='none': total+=r[1]; continue
    if r[0]=='FOUND': print('K',K,'t',t,'FOUND: a circuit of that size exists',flush=True); ok=False; continue
    allr=list(range(MM))+[MM]     # MM stands for the NOT-first part (mask 0, ph 1)
    parts=[allr[i::3] for i in range(3)]
    with ThreadPoolExecutor(3) as ex: sc={}; [sc.update(d) for d in ex.map(lambda a: scan(K,t,a[1],f'{K}_{t}_{a[0]}'),enumerate(parts))]
    if len(sc)!=MM+1 or any(v[0] for v in sc.values()): print('K',K,'t',t,'scan incomplete or a circuit was found:',len(sc),[k for k,v in sc.items() if v[0]][:5],flush=True); ok=False; continue
    first=sc.pop(MM)[1]; w={x:v[1] for x,v in sc.items()}
    heavy=max(w.values())
    if heavy>MAXONE or first>MAXONE: print('K',K,'t',t,'one hash value takes',round(heavy,1),'s (NOT-first part',round(first,1),'s): too heavy, try another modulus',flush=True); ok=False; continue
    bins=[]
    for x in sorted(w,key=lambda x:-w[x]):
        for b in bins:
            if b[1]+w[x]<=PIECE: b[0]|=1<<x; b[1]+=w[x]; break
        else: bins.append([1<<x,w[x]])
    plan[f'{K},{t}']=[[0,1]]+[[b[0],0] for b in bins]
    tt=first+sum(w.values()); total+=tt
    print('K',K,'t',t,'split into',len(bins)+1,'pieces, time',round(tt,1),'heaviest hash value',round(heavy,1),'s, NOT-first part',round(first,1),'s',flush=True)
json.dump(plan,open(D+'/plan.json','w'))
print('root search time about',round(total),'s; wall',round(time.time()-t0),'s;','FITS' if ok else 'DOES NOT FIT',flush=True)
