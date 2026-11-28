# Oracle: with the wire x_i OR x_j given for free (the engine's E argument), is there an AND/OR
# circuit with K further gates?  Uses the kernel search, split into hash chunks, stops at the first hit.
import sys, os, json, subprocess, re, time, itertools
G=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(G,'..','gen'))
from oracle import LP, LEAN, pairs
from chunk import masks
from concurrent.futures import ThreadPoolExecutor
def q(unit, D, T, E, K, t, H, ph, cap, tmax, tag):
    src=f"""import Eng{unit}
open Lean Meta Elab Command PEqualNP.Outside.L_meta_{unit}
def TBL : List (ℕ × ℕ) := {pairs(T)}
noncomputable def qt : Bool := chk {pairs(E)} TBL 0 {K} {t} {H} {ph}
run_cmd liftTermElabM do
  let r ← ofExceptKernelException (Kernel.whnf (← getEnv) {{}} (mkConst ``qt))
  IO.println s!"RES {{if r.isConstOf ``Bool.true then 1 else 0}}"
"""
    fn=f'{D}/q_e_{tag}.lean'; open(fn,'w').write(src)
    env=dict(os.environ,LEAN_PATH=D+':'+LP); t0=time.time()
    pr=subprocess.Popen([LEAN,'--root=.',fn],cwd=D,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    peak=0; killed=False
    while pr.poll() is None:
        try: rss=int(re.search(r'VmRSS:\s+(\d+)',open(f'/proc/{pr.pid}/status').read()).group(1))//1024
        except Exception: rss=0
        peak=max(peak,rss)
        if rss>cap or time.time()-t0>tmax: pr.kill(); killed=True; break
        time.sleep(0.3)
    out=pr.communicate()[0]; m=re.search(r'RES (\d)',out)
    res='KILLED' if killed else (('FOUND' if m.group(1)=='1' else 'none') if m else 'ERR '+out[-300:].replace('\n',' '))
    return res, round(time.time()-t0,1), peak
def probe(unit, D, T, E, K, n=32, cap=6000, tmax=400, tag=''):
    ms=masks(n); log=[]
    for i in range(0,n,2):
        r=q(unit,D,T,E,K,0,ms[i],1 if i==0 else 0,cap,tmax,f'{tag}_{i}'); log.append(r)
        if r[0]=='FOUND': return 'FOUND', log
    return ('none' if all(r[0]=='none' for r in log) else 'UNKNOWN'), log
if __name__=='__main__':
    unit=sys.argv[1]; D=sys.argv[2]; K=int(sys.argv[3]); base=json.loads(sys.argv[4]) if len(sys.argv)>4 else []
    rt=json.load(open(D+'/rt.json')); T=[tuple(e) for e in rt['rt1']+rt['rt2']+rt['rt3']]
    order=[(1,2),(3,5),(4,5),(3,4),(1,5),(1,3),(2,4),(2,3),(0,1),(0,2),(0,3),(0,4),(0,5),(1,4),(2,5)]
    cands=[p for p in order if list(p) not in base]
    def work(p):
        r=probe(unit,D,T,[tuple(e) for e in base]+[p],K,tag='%d_%d_%d'%(K,p[0],p[1]))
        print('E',base+[list(p)],'K',K,r[0],[(x[0],x[1],x[2]) for x in r[1]],flush=True); return p,r[0]
    with ThreadPoolExecutor(int(os.environ.get('PAR','2'))) as ex: res=list(ex.map(work,cands))
    print('FOUND pairs',[p for p,r in res if r=='FOUND'],flush=True)
