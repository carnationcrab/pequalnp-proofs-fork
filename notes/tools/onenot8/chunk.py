import sys, json, subprocess, os, re, time
from concurrent.futures import ThreadPoolExecutor
from oracle import LP, LEAN, pairs
MM = 214
def masks(n): return [sum(1 << r for r in range(MM) if r % n == i) for i in range(n)]
def run_chunk(unit, D, T, K, t, H, ph, cap, tmax, tag):
    src = f"""import Eng{unit}
open Lean Meta Elab Command PEqualNP.Outside.L_meta_{unit}
def TBL : List (ℕ × ℕ) := {pairs(T)}
noncomputable def qt : Bool := chk [] TBL 0 {K} {t} {H} {ph}
run_cmd liftTermElabM do
  let r ← ofExceptKernelException (Kernel.whnf (← getEnv) {{}} (mkConst ``qt))
  IO.println s!"RES {{if r.isConstOf ``Bool.true then 1 else 0}}"
"""
    fn = f'{D}/q_ch_{tag}.lean'; open(fn, 'w').write(src)
    env = dict(os.environ, LEAN_PATH=D + ':' + LP)
    t0 = time.time()
    pr = subprocess.Popen([LEAN, '--root=.', fn], cwd=D, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    peak = 0; killed = False
    while pr.poll() is None:
        try: rss = int(re.search(r'VmRSS:\s+(\d+)', open(f'/proc/{pr.pid}/status').read()).group(1)) // 1024
        except Exception: rss = 0
        peak = max(peak, rss)
        if rss > cap or time.time() - t0 > tmax: pr.kill(); killed = True; break
        time.sleep(0.3)
    out = pr.communicate()[0]
    m = re.search(r'RES (\d)', out)
    res = 'KILLED' if killed else (('FOUND' if m.group(1) == '1' else 'none') if m else 'ERR ' + out[-200:].replace('\n', ' '))
    return res, round(time.time() - t0, 1), peak
def measure(unit, D, K, t, n, cap=4500, tmax=600, par=3, only=None, tbl='rt.json'):
    rt = json.load(open(D + '/' + tbl))
    T = [tuple(e) for e in rt['rt1'] + rt['rt2'] + rt['rt3'] + rt.get('rt4', [])]
    ms = masks(n)
    jobs = [(i, ms[i], 1 if i == 0 else 0) for i in range(n) if only is None or i in only]
    with ThreadPoolExecutor(par) as ex:
        futs = [(i, ex.submit(run_chunk, unit, D, T, K, t, H, ph, cap, tmax, f'{K}_{t}_{n}_{i}_{tbl[:-5]}')) for i, H, ph in jobs]
        out = []
        for i, f in futs:
            r = f.result(); out.append((i,) + r); print(f'K={K} t={t} chunk {i}/{n}:', r, flush=True)
    return out
if __name__ == '__main__':
    unit = sys.argv[1]; D = sys.argv[2]; K = int(sys.argv[3]); t = int(sys.argv[4]); n = int(sys.argv[5])
    cap = int(sys.argv[6]) if len(sys.argv) > 6 else 4500
    o = measure(unit, D, K, t, n, cap=cap)
    print('SUMMARY K', K, 't', t, 'n', n, 'total time', round(sum(x[2] for x in o), 1), 'max peak', max(x[3] for x in o), 'results', sorted(set(x[1] for x in o)), flush=True)
