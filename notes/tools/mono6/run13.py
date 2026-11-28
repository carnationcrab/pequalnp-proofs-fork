"""Six-input family, heavier engine: whole pipeline for one table.
usage: run13.py <unit> <T> <dir> [MM]   writes <dir>/L_meta_<unit>.lean when everything fits"""
import sys, os, json, subprocess, time
G=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,G)
import mk13, nbr
unit=sys.argv[1]; T=int(sys.argv[2]); D=os.path.abspath(sys.argv[3]); MM=int(sys.argv[4]) if len(sys.argv)>4 else 211
LP=open(G+'/leanpath.txt').read().strip(); LEAN=open(G+'/leanbin.txt').read().strip(); t0=time.time()
os.makedirs(D,exist_ok=True)
def sh(c,**k): return subprocess.run(c,shell=True,text=True,capture_output=True,**k)
if not os.path.exists(f'{D}/Eng{unit}.olean'):
    e,t=mk13.eng(unit,T,MM); open(f'{D}/Eng{unit}.lean','w').write(e); json.dump(dict(T=T,mins=t['mins'],maxz=t['maxz'],MM=MM),open(f'{D}/meta.json','w'))
    r=sh(f'LEAN_PATH={D}:{LP} {LEAN} --root=. -o Eng{unit}.olean Eng{unit}.lean',cwd=D)
    if 'error' in r.stdout or not os.path.exists(f'{D}/Eng{unit}.olean'): print('ENGINE FAILED',r.stdout[-300:]); sys.exit(1)
print('engine',round(time.time()-t0),'s',flush=True)
# witness search in parallel with the tables
wp=subprocess.Popen(f'python3 {G}/nbr2.py {T} 13 8000 2 > {D}/nbr13.log 2>&1',shell=True,cwd=G) if not os.path.exists(f'{D}/wit.json') else None
if not os.path.exists(f'{D}/rt.json'):
    r=sh(f'python3 {G}/oracle13.py {unit} {D}')
    if not os.path.exists(f'{D}/rt.json'): print('ORACLE FAILED',r.stdout[-300:],r.stderr[-300:]); sys.exit(1)
rt=json.load(open(f'{D}/rt.json')); print('tables',round(time.time()-t0),'s rt1',rt['rt1'],flush=True)
if wp:
    wp.wait(); last=open(f'{D}/nbr13.log').read().strip().split('\n')[-1]
    try: w=json.loads(last)
    except Exception: w={'circ':None}
    if w.get('circ') and w.get('ok'): json.dump(w['circ'],open(f'{D}/wit.json','w'))
if not os.path.exists(f'{D}/wit.json'): print('NO 13-GATE WITNESS FOUND',round(time.time()-t0),'s'); sys.exit(2)
wit=json.load(open(f'{D}/wit.json')); print('witness',len(wit),'gates',round(time.time()-t0),'s',flush=True)
r=sh(f'python3 {G}/feas13.py {unit} {D} {len(wit)}'); print(r.stdout.strip()[-600:],flush=True)
if 'FITS' not in r.stdout or 'DOES NOT FIT' in r.stdout: print('ROOT SEARCHES DO NOT FIT'); sys.exit(3)
plan={tuple(map(int,k.split(','))):[tuple(p) for p in v] for k,v in json.load(open(f'{D}/plan.json')).items()}
stmt=mk13_stmt=None
try:
    import mk6; stmt=mk6.stmt_of(unit)
except Exception:
    stmt='theorem PEqualNP.Outside.L_meta_%s : (∀ s : ℕ, PEqualNP.MetaComplexity.HasCircuitSize 6 (fun x : Fin 6 → Bool => Nat.testBit (%s) (∑ i : Fin 6, if x i then 2 ^ (i : ℕ) else 0)) s → ∃ C : PEqualNP.CircuitLowerBounds.Circuit, PEqualNP.MetaComplexity.Monotone2 C ∧ C.size ≤ s ∧ ∀ x : Fin 6 → Bool, C.eval (List.ofFn x) = Nat.testBit (%s) (∑ i : Fin 6, if x i then 2 ^ (i : ℕ) else 0))' % (unit, mk13.tsplit(T), mk13.tsplit(T))
src,t,tail=mk13.full(unit,T,MM,rt['rt3'],rt['rt2'],rt['rt1'],[tuple(g) for g in wit],stmt,plan)
open(f'{D}/L_meta_{unit}.lean','w').write(src); print('WROTE',f'{D}/L_meta_{unit}.lean',len(src.encode()),'bytes',round(time.time()-t0),'s',flush=True)
