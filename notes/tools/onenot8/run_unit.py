"""Pipeline for the 'one NOT gate saves nothing on an 8-vertex graph' family.
usage: run_unit.py <unit number> [stage]   (needs .pnp/L-meta-<unit>.json from `tools/pnp.sh next`)
Writes everything into gen/u<unit>/ and prints a feasibility report."""
import sys, os, json, subprocess, time, re
G = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, G)
unit = sys.argv[1]; D = f'{G}/u{unit}'; os.makedirs(D, exist_ok=True)
LP = open(G + '/leanpath.txt').read().strip(); LEAN = open(G + '/leanbin.txt').read().strip()
def sh(cmd, **kw): return subprocess.run(cmd, shell=True, text=True, capture_output=True, **kw)
t0 = time.time()
if not os.path.exists(f'{D}/Eng{unit}.olean'):
    r = sh(f'python3 {G}/mkeng.py {unit} {D}'); print(r.stdout.strip(), r.stderr.strip()[-300:], flush=True)
    r = sh(f'LEAN_PATH={D}:{LP} {LEAN} --root=. -o Eng{unit}.olean Eng{unit}.lean', cwd=D)
    err = [l for l in r.stdout.split('\n') if 'error' in l]
    print('engine compiled', round(time.time() - t0, 1), 's', 'ERRORS ' + str(err[:5]) if err else 'ok', flush=True)
    if err or not os.path.exists(f'{D}/Eng{unit}.olean'): sys.exit(1)
if not os.path.exists(f'{D}/rt.json'):
    r = sh(f'python3 {G}/oracle.py {unit} {D}'); print(r.stdout.strip()[-700:], r.stderr.strip()[-300:], flush=True)
    if not os.path.exists(f'{D}/rt.json'): sys.exit(1)
rt = json.load(open(f'{D}/rt.json')); meta = json.load(open(f'{D}/meta.json'))
print('rt1', rt['rt1'], 'tables time', round(time.time() - t0, 1), flush=True)
if not os.path.exists(f'{D}/wit.json'):
    from sop import sop
    E = [tuple(e) for e in meta['E']]; lo = max(L for _, L in rt['rt1'])
    wit = None
    for s in range(lo, 17):
        for k in range(1, (s + 1) // 2 + 1):
            n1 = s - (2 * k - 1)
            if n1 < 0: continue
            c = sop(E, n1, k)
            if c: wit = c; break
        print('witness search s =', s, 'found' if wit else 'none', round(time.time() - t0, 1), flush=True)
        if wit: break
    json.dump(wit, open(f'{D}/wit.json', 'w'))
wit = json.load(open(f'{D}/wit.json')); s = len(wit)
print('witness size s =', s, flush=True)
if s > 15: print('s > 15: engine limit'); sys.exit(1)
from chunk import run_chunk, MM
T = [tuple(e) for e in rt['rt1'] + rt['rt2'] + rt['rt3']]
FF = 2 ** MM - 1
from concurrent.futures import ThreadPoolExecutor
jobs = [(s - 2, t) for t in range(s - 2, -1, -1)] + [(s - 1, t) for t in range(s - 1, 0, -1)]
CAP = int(os.environ.get('CAP', '8500')); TMAX = int(os.environ.get('TMAX', '150'))
res = {}
with ThreadPoolExecutor(2) as ex:
    futs = {(K, t): ex.submit(run_chunk, unit, D, T, K, t, FF, 1, CAP, TMAX, f'f_{K}_{t}') for K, t in jobs}
    for (K, t), f in futs.items():
        res[(K, t)] = f.result(); print(f'root K={K} t={t}:', res[(K, t)], flush=True)
bad = {k: v for k, v in res.items() if v[0] != 'none'}
json.dump({f'{K},{t}': v for (K, t), v in res.items()}, open(f'{D}/feas.json', 'w'))
print('FEASIBLE' if not bad else 'NOT FEASIBLE: ' + str(bad), 'total root time', round(sum(v[1] for v in res.values()), 1), 'max peak MB', max(v[2] for v in res.values()), flush=True)
if not bad:
    r = sh(f'python3 {G}/mkfull.py {unit} {D} {D}/L_meta_{unit}.lean'); print(r.stdout.strip(), r.stderr.strip()[-300:], flush=True)
