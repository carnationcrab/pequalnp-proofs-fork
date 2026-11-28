import sys, json, subprocess, os, re, itertools, time
G = os.path.dirname(os.path.abspath(__file__))
LP = open(G + '/leanpath.txt').read().strip(); LEAN = open(G + '/leanbin.txt').read().strip()
def pairs(T): return '[' + ', '.join('(%d, %d)' % e for e in T) + ']'
def run_queries(D, unit, tag, T, queries, cap=15):
    """queries: list of (name, Z, start). For each, find max L<=cap with okE [] (pr T Z) (Z, L) = true. returns dict Z->L"""
    src = f"""import Eng{unit}
open Lean Meta Elab Command PEqualNP.Outside.L_meta_{unit}
def TBL : List (ℕ × ℕ) := {pairs(T)}
def pr (T : List (ℕ × ℕ)) (Z : ℕ) : List (ℕ × ℕ) := T.filter (fun e => Nat.beq (Nat.land Z e.1) Z && !Nat.beq Z e.1)
noncomputable def qq (Z L : ℕ) : Bool := okE [] (pr TBL Z) (Z, L)
def zs : List (Nat × Nat) := {pairs(queries)}
run_cmd liftTermElabM do
  for (Z, st) in zs do
    let mut L := st
    let mut go := true
    while go && L < {cap} do
      let e := mkApp2 (mkConst ``qq) (mkNatLit Z) (mkNatLit (L+1))
      let r ← ofExceptKernelException (Kernel.whnf (← getEnv) {{}} e)
      if r.isConstOf ``Bool.true then L := L + 1 else go := false
    IO.println s!"RES {{Z}} {{L}}"
"""
    fn = f'{D}/q_{tag}.lean'
    open(fn, 'w').write(src)
    env = dict(os.environ, LEAN_PATH=D + ':' + LP)
    return subprocess.Popen([LEAN, '--root=.', fn], cwd=D, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
def collect(procs):
    res = {}
    for p in procs:
        out = p.communicate()[0]
        for m in re.finditer(r'RES (\d+) (\d+)', out): res[int(m.group(1))] = int(m.group(2))
        bad = [l for l in out.split('\n') if l and not l.startswith('RES')]
        if bad: print('LEAN OUTPUT:', '\n'.join(bad[:15]), flush=True); raise SystemExit(1)
    return res
def level(D, unit, tag, T, Zs, start=1, nproc=4):
    def st(Z):
        s = [L for (Z2, L) in T if (Z2 & Z) == Z and Z2 != Z]
        return max(s + [start - 1, 0])
    qs = [(Z, st(Z)) for Z in Zs]
    chunks = [qs[i::nproc] for i in range(nproc)]
    t0 = time.time()
    procs = [run_queries(D, unit, f'{tag}_{i}', T, c) for i, c in enumerate(chunks) if c]
    res = collect(procs)
    print(tag, 'done in', round(time.time() - t0, 1), 's', flush=True)
    return sorted(res.items())
if __name__ == '__main__':
    unit = sys.argv[1]; D = sys.argv[2]
    meta = json.load(open(D + '/meta.json')); E = [tuple(e) for e in meta['E']]
    def alive(Z): return any(not (Z >> a) & 1 and not (Z >> b) & 1 for a, b in E)
    Z3 = [sum(1 << v for v in c) for c in itertools.combinations(range(8), 3)]; Z3 = sorted(z for z in Z3 if alive(z))
    Z2 = sorted(sum(1 << v for v in c) for c in itertools.combinations(range(8), 2))
    Z1 = [1 << v for v in range(8)]
    rt3 = level(D, unit, 'rt3', [], Z3); print('rt3', rt3, flush=True)
    rt2 = level(D, unit, 'rt2', rt3, Z2); print('rt2', rt2, flush=True)
    rt1 = level(D, unit, 'rt1', rt2 + rt3, Z1); print('rt1', rt1, flush=True)
    json.dump(dict(rt3=rt3, rt2=rt2, rt1=rt1), open(D + '/rt.json', 'w'))
