"""Witness extraction with the kernel search.  Fix some gates (they become extra free wires of the engine),
scan the root search for the remaining gate count by hash value, and list which next gates are compatible
with the hash values where the search succeeds.
usage: chain.py <unit> <T> <base dir> <K total> '<json list of fixed gates [op,a,b]>'  (wires 0..5 inputs, 6.. fixed gates in order)"""
import sys, os, json, subprocess, re, time, itertools
G=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,G); sys.path.insert(0,os.path.join(G,'..','gen'))
import mk13
from tables6 import tables, big_expr
from oracle import LP, LEAN, pairs
from concurrent.futures import ThreadPoolExecutor
unit=sys.argv[1]; T=int(sys.argv[2]); B=os.path.abspath(sys.argv[3]); K=int(sys.argv[4]); fixed=[tuple(g) for g in json.loads(sys.argv[5])]
MM=json.load(open(B+'/meta.json'))['MM']; rt=json.load(open(B+'/rt.json')); k=len(fixed)
TBL=[(z,l-k) for z,l in rt['rt1']+rt['rt2']+rt['rt3'] if l-k>=6]     # a free wire saves at most one gate
t=tables(T); NN=t['NN']; P=list(t['rawP']); FULL=(1<<NN)-1
def row(a,b,op):
    return (P[a]&P[b]) if op=='and' else (P[a]|P[b])     # bitwise on the coordinate vectors (X part and Y part alike)
for op,a,b in fixed: P.append(row(a,b,op))
mask=t['AA']|((1<<64)-1)|(t['AA']<<NN)
code=[p&mask for p in P]
tag='c'+''.join('%s%d_%d'%(op[0],a,b) for op,a,b in fixed) if fixed else 'c0'
D=B+'/'+tag; os.makedirs(D,exist_ok=True)
if not os.path.exists(f'{D}/Eng{unit}.olean'):
    e,_=mk13.eng(unit,T,MM); L=e.split('\n')
    i=[j for j,l in enumerate(L) if l.startswith('def rawP : List ℕ := ')][0]
    extra=['def xrow%d : ℕ := %s'%(j,big_expr(P[6+j])) for j in range(k)]
    L[i]='def rawP : List ℕ := [bigNat_3, bigNat_4, bigNat_5, bigNat_6, bigNat_7, bigNat_8'+''.join(', xrow%d'%j for j in range(k))+']'
    L[i:i]=extra
    open(f'{D}/Eng{unit}.lean','w').write('\n'.join(L))
    r=subprocess.run(f'LEAN_PATH={D}:{LP} {LEAN} --root=. -o Eng{unit}.olean Eng{unit}.lean',shell=True,cwd=D,capture_output=True,text=True)
    if 'error' in r.stdout or not os.path.exists(f'{D}/Eng{unit}.olean'): print('ENGINE FAILED',r.stdout[-600:]); sys.exit(1)
Kr=K-k
def scan(res,stag):
    src=f"""import Eng{unit}
open Lean Meta Elab Command PEqualNP.Outside.L_meta_{unit}
def TBL : List (ℕ × ℕ) := {pairs(TBL)}
noncomputable def qt (m ph : ℕ) : Bool := chk [] TBL 0 {Kr} 0 m ph
def rs : List Nat := {res}
run_cmd liftTermElabM do
  for x in rs do
    let t0 ← IO.monoMsNow
    let r ← ofExceptKernelException (Kernel.whnf (← getEnv) {{}} (mkApp2 (mkConst ``qt) (mkNatLit (2 ^ x)) (mkNatLit 0)))
    let t1 ← IO.monoMsNow
    IO.println s!"RES {{x}} {{if r.isConstOf ``Bool.true then 1 else 0}} {{t1 - t0}}"
"""
    fn=f'{D}/q_scan_{stag}.lean'; open(fn,'w').write(src)
    out=subprocess.run([LEAN,'--root=.',fn],cwd=D,env=dict(os.environ,LEAN_PATH=D+':'+LP),capture_output=True,text=True).stdout
    return {int(m.group(1)):(int(m.group(2)),int(m.group(3))/1000.0) for m in re.finditer(r'RES (\d+) (\d) (\d+)',out)}
# only hash values that some pair of current wires can produce need scanning
n=6+k; byres={}
for a,b in itertools.combinations(range(n),2): byres.setdefault((code[a]+code[b])%MM,[]).append((a,b))
NT=int(os.environ.get('THREADS','3'))
res=sorted(byres); parts=[res[i::NT] for i in range(NT)]; t0=time.time(); sc={}
with ThreadPoolExecutor(NT) as ex: [sc.update(d) for d in ex.map(lambda a: scan(a[1],f'{a[0]}'),enumerate(parts))]
found=sorted(x for x,v in sc.items() if v[0])
cands=[p for x in found for p in byres[x]]
print(json.dumps(dict(fixed=fixed,remaining=Kr,scanned=len(sc),of=len(res),found=found,next_pairs=cands,secs=round(time.time()-t0))),flush=True)
