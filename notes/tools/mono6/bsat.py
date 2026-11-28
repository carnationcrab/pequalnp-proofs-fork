"""Witness search with the kernel's lower bounds given to the SAT solver as redundant constraints.
For a restriction (some inputs fixed) under which the function needs L gates, at most K - L gates of a
K-gate circuit may 'die' (become constant, or equal to an earlier wire, on the restricted inputs).
usage: bsat.py <T> <K> <rt.json> [max restriction size]   (Z masks: bit i input i = 0, bit 6+i input i = 1)"""
import sys, os, time, json
from pysat.solvers import Solver
from pysat.card import CardEnc
import pin
def search(T, K, table, solver='cadical153', verbose=False):
    rows = list(range(64)); tg = pin.tab(T); inputs = list(range(6))
    cl, vid, sel, typ, val, TRUE = pin.build(tg, rows, inputs, K)
    def nv(): vid[0] += 1; return vid[0]
    for Z, L in table:
        if K - L >= K - 1 or L <= 0: continue
        half = [r for r in rows if all(((r >> i) & 1) == 0 for i in range(6) if (Z >> i) & 1) and all(((r >> i) & 1) == 1 for i in range(6) if (Z >> (6 + i)) & 1)]
        dead = []
        for i in range(K):
            w = 6 + i; d = nv(); dead.append(d)
            # if not dead: not constant on the half, and different from every earlier wire there
            for cst in (True, False):
                cl.append([d] + [(-val[w][r] if cst else val[w][r]) for r in half])
            for j in range(w):
                if j < 6 and ((Z >> j) & 1 or (Z >> (6 + j)) & 1): continue      # a fixed input is a constant
                diffs = [d]
                for r in half:
                    a = val[w][r]; b = val[j][r]
                    if b == TRUE: diffs.append(-a)
                    elif b == -TRUE: diffs.append(a)
                    else:
                        x = nv(); cl.append([-x, a, b]); cl.append([-x, -a, -b]); diffs.append(x)
                cl.append(diffs)
        ce = CardEnc.atmost(lits=dead, bound=K - L, top_id=vid[0]); vid[0] = max(vid[0], ce.nv); cl += ce.clauses
    sol = Solver(name=solver, bootstrap_with=cl)
    if not sol.solve(): return None
    return pin.decode(sol.get_model(), sel, typ, inputs, K)
if __name__ == '__main__':
    T = int(sys.argv[1]); K = int(sys.argv[2]); rt = json.load(open(sys.argv[3])); mx = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    table = [tuple(e) for lvl in ('rt1', 'rt2', 'rt3')[:mx] for e in rt[lvl]]
    t0 = time.time(); C = search(T, K, table, os.environ.get('SOLVER', 'cadical153'))
    print(json.dumps(dict(K=K, restrictions=len(table), ok=(pin.check(T, C) if C else None), circ=C, secs=round(time.time() - t0, 1))), flush=True)
