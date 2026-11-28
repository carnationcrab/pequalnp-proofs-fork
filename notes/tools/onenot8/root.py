import sys, json, subprocess, os, re, time
from oracle import *
unit = sys.argv[1]; D = sys.argv[2]
rt = json.load(open(D + '/rt.json'))
T = [tuple(e) for e in rt['rt1'] + rt['rt2'] + rt['rt3']]
t0 = time.time()
if len(sys.argv) > 3: c = int(sys.argv[3])
else:
    res = level(D, unit, 'root', T, [0], nproc=1); c = res[0][1]
print('general bound c* =', c, 'time', round(time.time() - t0, 1), flush=True)
# per-t at K = c
def tq(tag, K, ts):
    src = f"""import Eng{unit}
open Lean Meta Elab Command PEqualNP.Outside.L_meta_{unit}
def TBL : List (ℕ × ℕ) := {pairs(T)}
noncomputable def qt (K t : ℕ) : Bool := chk [] TBL 0 K t FF 1
run_cmd liftTermElabM do
  for t in {ts} do
    let e := mkApp2 (mkConst ``qt) (mkNatLit {K}) (mkNatLit t)
    let r ← ofExceptKernelException (Kernel.whnf (← getEnv) {{}} e)
    IO.println s!"RES {{t}} {{if r.isConstOf ``Bool.true then 1 else 0}}"
"""
    fn = f'{D}/q_{tag}.lean'; open(fn, 'w').write(src)
    env = dict(os.environ, LEAN_PATH=D + ':' + LP)
    return subprocess.Popen([LEAN, '--root=.', fn], cwd=D, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
ts = list(range(0, c + 1))
procs = [tq(f'rootK{c}_{i}', c, ts[i::4]) for i in range(4)]
res = collect(procs)
print('K =', c, 'per-t (1 = circuit found):', sorted(res.items()), 'time', round(time.time() - t0, 1), flush=True)
json.dump(dict(c=c, pert=sorted(res.items())), open(D + '/root.json', 'w'))
