# Witness hunting with several free input-pair gates at once (cheap searches at small K).
# Tables are weakened by the number of free wires (always sound), answers "yes" are candidates
# for the SAT step.  usage: hunt2.py <unit> <dir> <K> <nfree> [skip-json]
import sys, os, json, subprocess, re, itertools, time
G=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(G,'..','gen'))
from oracle import LP, LEAN, pairs
unit=sys.argv[1]; D=sys.argv[2]; K=int(sys.argv[3]); nf=int(sys.argv[4]); skip=[tuple(p) for p in json.loads(sys.argv[5])] if len(sys.argv)>5 else []
rt=json.load(open(D+'/rt.json')); T=[(z,l-nf) for z,l in rt['rt1']+rt['rt2']+rt['rt3'] if l-nf>=1]
ps=[p for p in itertools.combinations(range(6),2) if p not in skip]
combos=list(itertools.combinations(ps,nf))
def batch(cs, tag):
    lst='['+', '.join(pairs(c) for c in cs)+']'
    src=f"""import Eng{unit}
open Lean Meta Elab Command PEqualNP.Outside.L_meta_{unit}
def TBL : List (ℕ × ℕ) := {pairs(T)}
def ES : List (List (ℕ × ℕ)) := {lst}
noncomputable def qt (i : ℕ) : Bool := chk (ES.getD i []) TBL 0 {K} 0 (2 ^ 214 - 1) 1
run_cmd liftTermElabM do
  for i in [0:{len(cs)}] do
    let r ← ofExceptKernelException (Kernel.whnf (← getEnv) {{}} (mkApp (mkConst ``qt) (mkNatLit i)))
    IO.println s!"RES {{i}} {{if r.isConstOf ``Bool.true then 1 else 0}}"
"""
    fn=f'{D}/q_h2_{tag}.lean'; open(fn,'w').write(src)
    return subprocess.Popen([LEAN,'--root=.',fn],cwd=D,env=dict(os.environ,LEAN_PATH=D+':'+LP),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
B=int(os.environ.get('BATCH','12')); t0=time.time(); found=[]
for b in range(0,len(combos),B):
    cs=combos[b:b+B]; pr=batch(cs,'%d_%d_%d'%(K,nf,b)); out=pr.communicate()[0]
    res={int(m.group(1)):int(m.group(2)) for m in re.finditer(r'RES (\d+) (\d)',out)}
    if len(res)!=len(cs): print('batch',b,'incomplete:',out[-200:].replace('\n',' '),flush=True)
    for i,v in res.items():
        if v: found.append(cs[i]); print('FOUND',cs[i],round(time.time()-t0),'s',flush=True)
    print('done',b+len(cs),'of',len(combos),round(time.time()-t0),'s',flush=True)
    if len(found)>=int(os.environ.get('STOP','3')): break
print('RESULT',found,flush=True)
