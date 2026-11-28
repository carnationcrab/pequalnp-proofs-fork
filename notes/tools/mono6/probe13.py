"""Does a circuit with exactly these parameters exist?  Scans the root search of (K, t) hash value by hash value.
usage: probe13.py <unit> <dir> <K> <t>     prints the hash values where the search succeeds (a circuit exists)"""
import sys, os, json, subprocess, re, time
G=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(G,'..','gen'))
from oracle import LP, LEAN, pairs
from concurrent.futures import ThreadPoolExecutor
unit=sys.argv[1]; D=sys.argv[2]; K=int(sys.argv[3]); t=int(sys.argv[4]); MM=json.load(open(D+'/meta.json'))['MM']
rt=json.load(open(D+'/rt.json')); T=[tuple(e) for e in rt['rt1']+rt['rt2']+rt['rt3'] if e[1]>=6]
def scan(res,tag):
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
    fn=f'{D}/q_probe_{tag}.lean'; open(fn,'w').write(src)
    out=subprocess.run([LEAN,'--root=.',fn],cwd=D,env=dict(os.environ,LEAN_PATH=D+':'+LP),capture_output=True,text=True).stdout
    return {int(m.group(1)):(int(m.group(2)),int(m.group(3))/1000.0) for m in re.finditer(r'RES (\d+) (\d) (\d+)',out)}
allr=list(range(MM))+[MM]; parts=[allr[i::3] for i in range(3)]; t0=time.time(); sc={}
with ThreadPoolExecutor(3) as ex: [sc.update(d) for d in ex.map(lambda a: scan(a[1],f'{K}_{t}_{a[0]}'),enumerate(parts))]
found=sorted(k for k,v in sc.items() if v[0])
print('K',K,'t',t,'scanned',len(sc),'of',MM+1,'| circuit exists at hash values:',found,'| time',round(sum(v[1] for v in sc.values())),'s, wall',round(time.time()-t0),'s',flush=True)
