"""Which sets of k gates on two inputs occur together in a K-gate AND/OR witness?  Kernel search with the gates
given as free wires (engine variant 'gen' whose E entries (8+i, j) mean x_i AND x_j, (i, j) mean x_i OR x_j).
usage: triples.py <unit> <T> <base dir> <K> <k> <part> <parts>"""
import sys, os, json, subprocess, re, itertools, time
G=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,G); sys.path.insert(0,os.path.join(G,'..','gen'))
from oracle import LP, LEAN, pairs
unit=sys.argv[1]; T=int(sys.argv[2]); B=os.path.abspath(sys.argv[3]); K=int(sys.argv[4]); k=int(sys.argv[5]); part=int(sys.argv[6]); parts=int(sys.argv[7])
D=B+'/gen'; MM=json.load(open(B+'/meta.json'))['MM']; rt=json.load(open(B+'/rt.json'))
TBL=[(z,l-k) for z,l in rt['rt1']+rt['rt2']+rt['rt3'] if l-k>=6]
perms=[p for p in itertools.permutations(range(6)) if all(((T>>x)&1)==((T>>sum(((x>>i)&1)<<p[i] for i in range(6)))&1) for x in range(64))]
gates=[(op,i,j) for i,j in itertools.combinations(range(6),2) for op in ('and','or')]
def canon(tr): return min(tuple(sorted((op,min(p[i],p[j]),max(p[i],p[j])) for op,i,j in tr)) for p in perms)
classes=sorted(set(canon(tr) for tr in itertools.combinations(gates,k)))
mine=classes[part::parts]
enc=lambda g: (8+g[1],g[2]) if g[0]=='and' else (g[1],g[2])
print('symmetries',len(perms),'classes',len(classes),'this part',len(mine),flush=True)
t0=time.time(); Bsz=8
for b in range(0,len(mine),Bsz):
    cs=mine[b:b+Bsz]; lst='['+', '.join(pairs([enc(g) for g in c]) for c in cs)+']'
    src=f"""import Eng{unit}
open Lean Meta Elab Command PEqualNP.Outside.L_meta_{unit}
def TBL : List (ℕ × ℕ) := {pairs(TBL)}
def ES : List (List (ℕ × ℕ)) := {lst}
noncomputable def qt (i : ℕ) : Bool := chk (ES.getD i []) TBL 0 {K-k} 0 (2 ^ {MM} - 1) 1
run_cmd liftTermElabM do
  for i in [0:{len(cs)}] do
    let r ← ofExceptKernelException (Kernel.whnf (← getEnv) {{}} (mkApp (mkConst ``qt) (mkNatLit i)))
    IO.println s!"RES {{i}} {{if r.isConstOf ``Bool.true then 1 else 0}}"
"""
    fn=f'{D}/q_tr_{part}_{b}.lean'; open(fn,'w').write(src)
    out=subprocess.run([LEAN,'--root=.',fn],cwd=D,env=dict(os.environ,LEAN_PATH=D+':'+LP),capture_output=True,text=True).stdout
    res={int(m.group(1)):int(m.group(2)) for m in re.finditer(r'RES (\d+) (\d)',out)}
    for i,c in enumerate(cs):
        if res.get(i)==1: print('YES',json.dumps([list(g) for g in c]),round(time.time()-t0),flush=True)
        elif i not in res: print('unknown',json.dumps([list(g) for g in c]),flush=True)
    os.remove(fn)
    if b%40==0: print('done',b+len(cs),'of',len(mine),round(time.time()-t0),'s',flush=True)
