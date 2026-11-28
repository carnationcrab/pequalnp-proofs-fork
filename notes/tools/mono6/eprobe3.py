# Free-gate oracle, sound version.  For a free wire p the engine's check of (Z, L) is only valid for
# L up to the bound without the wire, and a free wire saves at most one gate.  So every table entry
# is either the base bound (if the check with the wire passes) or the base bound minus one.
import sys, os, json, subprocess, re, time
G=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,G); sys.path.insert(0,os.path.join(G,'..','gen'))
from oracle import LP, LEAN, pairs
import eprobe
def batch(unit, D, E, T, qs, tag):
    src=f"""import Eng{unit}
open Lean Meta Elab Command PEqualNP.Outside.L_meta_{unit}
def TBL : List (ℕ × ℕ) := {pairs(T)}
def EE : List (ℕ × ℕ) := {pairs(E)}
def pr (T : List (ℕ × ℕ)) (Z : ℕ) : List (ℕ × ℕ) := T.filter (fun e => Nat.beq (Nat.land Z e.1) Z && !Nat.beq Z e.1)
noncomputable def qq (Z L : ℕ) : Bool := okE EE (pr TBL Z) (Z, L)
def zs : List (Nat × Nat) := {pairs(qs)}
run_cmd liftTermElabM do
  for (Z, L) in zs do
    let e := mkApp2 (mkConst ``qq) (mkNatLit Z) (mkNatLit L)
    let r ← ofExceptKernelException (Kernel.whnf (← getEnv) {{}} e)
    IO.println s!"RES {{Z}} {{if r.isConstOf ``Bool.true then 1 else 0}}"
"""
    fn=f'{D}/q_b_{tag}.lean'; open(fn,'w').write(src)
    out=subprocess.run([LEAN,'--root=.',fn],cwd=D,env=dict(os.environ,LEAN_PATH=D+':'+LP),capture_output=True,text=True).stdout
    res={int(m.group(1)):int(m.group(2)) for m in re.finditer(r'RES (\d+) (\d)',out)}
    if len(res)!=len(qs): raise SystemExit('oracle failed: '+out[-400:])
    return res
def tablesE(unit, D, E, tag):
    rt=json.load(open(D+'/rt.json')); TE=[]
    for lvl in ('rt3','rt2','rt1'):
        qs=[(z,l) for z,l in rt[lvl]]
        res=batch(unit,D,E,TE,qs,lvl+tag)
        TE=[(z,l if res[z] else l-1) for z,l in qs if (l if res[z] else l-1)>=1]+TE
    return TE
def run(unit, D, E, K):
    tag='_'+'_'.join('%d%d'%tuple(p) for p in E); t0=time.time()
    T=tablesE(unit,D,E,tag)
    r=eprobe.probe(unit,D,T,E,K,tag='t%d'%K+tag)
    return r[0], [x for x in T if x[0] in (1,2,4,8,16,32)], [(x[0],x[1],x[2]) for x in r[1] if x[1]>3], round(time.time()-t0)
if __name__=='__main__':
    unit=sys.argv[1]; D=sys.argv[2]; K=int(sys.argv[3]); base=[tuple(p) for p in json.loads(sys.argv[4])]; ps=json.loads(sys.argv[5])
    for p in ps:
        r=run(unit,D,base+[tuple(p)],K)
        print('E',base+[tuple(p)],'K',K,r,flush=True)
        if r[0]=='FOUND' and os.environ.get('STOPFOUND'): break
