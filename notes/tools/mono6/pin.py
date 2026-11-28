"""Witness search by restriction.  Fix input v to c.  If the restricted function f1 needs L gates and
the full function has a K-gate circuit C, then C restricted to v=c computes f1 with at most K-1
gates.  When exactly K-L gates die, the surviving L gates are an optimal circuit of f1.  So:
  1. enumerate optimal circuits of f1 (5 inputs, fast SAT), keep their sets of gate functions;
  2. for each set, SAT for C with the extra demand that L of its gates agree with those functions
     on the half v=c.  Any circuit found is checked on all 64 inputs.
usage: pin.py <T> <K> <v> <c> <L> [max sets]"""
import sys, os, time, json, itertools
from pysat.solvers import Solver
from pysat.card import CardEnc
def tab(T): return [(T >> x) & 1 for x in range(64)]
def build(tg, rows, inputs, s, ordering=True):
    """generic AND/OR circuit encoding on the given rows (list of 6-bit inputs) and input wires"""
    R = len(rows); nin = len(inputs); vid = [0]
    def nv(): vid[0] += 1; return vid[0]
    cl = []; TRUE = nv(); cl.append([TRUE])
    val = [[TRUE if (rows[r] >> j) & 1 else -TRUE for r in range(R)] for j in inputs]
    def add(c):
        c2 = []
        for l in c:
            if l == TRUE: return
            if l == -TRUE: continue
            c2.append(l)
        cl.append(c2)
    sel = []; typ = []
    for g in range(s):
        n = nin + g; tv = nv(); typ.append(tv); v = [nv() for _ in range(R)]
        P = {(j, k): nv() for k in range(n) for j in range(k)}
        sel.append(P); lits = list(P.values()); cl.append(lits)
        prev = None
        for x in lits:
            a = nv(); cl.append([-x, a])
            if prev is not None: cl.append([-prev, a]); cl.append([-x, -prev])
            prev = a
        for (j, k), sv in P.items():
            for r in range(R):
                a = val[j][r]; b = val[k][r]; o = v[r]
                add([-sv, -o, a, b]); add([-sv, o, -a, -b]); add([-sv, -tv, o, -a]); add([-sv, -tv, o, -b]); add([-sv, tv, -o, a]); add([-sv, tv, -o, b])
        val.append(v)
    for r in range(R): cl.append([val[nin+s-1][r] if tg[r] else -val[nin+s-1][r]])
    for w in range(nin + s - 1):
        cl.append([sel[h][p] for h in range(max(0, w-nin+1), s) for p in sel[h] if w in p])
    if ordering:
        for g in range(s - 1):
            n = nin + g
            for (j, k), a in sel[g].items():
                for (j2, k2), b in sel[g+1].items():
                    if k2 == n: continue
                    if (k2, j2) < (k, j): cl.append([-a, -b])
                    if (k2, j2) == (k, j): cl.append([-a, -b, -typ[g]]); cl.append([-a, -b, typ[g+1]])
    return cl, vid, sel, typ, val, TRUE
def decode(model, sel, typ, inputs, s):
    m = set(l for l in model if l > 0); nin = len(inputs); out = []
    mp = lambda x: inputs[x] if x < nin else 6 + (x - nin)
    for g in range(s):
        (j, k) = [p for p, x in sel[g].items() if x in m][0]
        out.append(('or' if typ[g] in m else 'and', mp(j), mp(k)))
    return out
def gate_tables(circ):
    var = [sum(1 << x for x in range(64) if (x >> i) & 1) for i in range(6)]; w = var[:]
    for op, a, b in circ: w.append(w[a] & w[b] if op == 'and' else w[a] | w[b])
    return w[6:]
def optimal_sets(T1, inputs, L, maxsets, tmax):
    """distinct sets of gate functions of L-gate circuits for T1 (which ignores the fixed input)"""
    rows = list(range(64)); tg = tab(T1)
    cl, vid, sel, typ, val, TRUE = build(tg, rows, inputs, L)
    sol = Solver(name='cadical153', bootstrap_with=cl); sets = {}; n = 0; t0 = time.time()
    while sol.solve() and len(sets) < maxsets and time.time() - t0 < tmax:
        model = sol.get_model(); c = decode(model, sel, typ, inputs, L); n += 1
        # the decoded circuit uses wire numbers 6.. for gates only if all 6 inputs precede; remap
        idx = {w: i for i, w in enumerate(inputs)}
        # recompute tables with our own numbering
        var = [sum(1 << x for x in range(64) if (x >> i) & 1) for i in range(6)]; w = {i: var[i] for i in inputs}
        for g, (op, a, b) in enumerate(c): w[6 + g] = (w[a] & w[b]) if op == 'and' else (w[a] | w[b])
        fs = tuple(sorted((w[6 + g], c[g][0]) for g in range(L)))
        sets.setdefault(fs, c)
        m = set(l for l in model if l > 0)
        # block this exact structure
        sol.add_clause([-x for g in range(L) for p, x in sel[g].items() if x in m] + [(-typ[g] if typ[g] in m else typ[g]) for g in range(L)])
    return sets, n
def pinned(T, K, v, c, fs, solver='cadical153'):
    rows = list(range(64)); tg = tab(T); inputs = list(range(6))
    cl, vid, sel, typ, val, TRUE = build(tg, rows, inputs, K)
    def nv(): vid[0] += 1; return vid[0]
    half = [r for r in rows if ((r >> v) & 1) == c]; L = len(fs)
    M = [[nv() for j in range(L)] for i in range(K)]
    for j in range(L):
        fn, op = fs[j]
        cl.append([M[i][j] for i in range(K)])
        for i in range(K):
            cl.append([-M[i][j], typ[i] if op == 'or' else -typ[i]])
            for i2 in range(i): cl.append([-M[i][j], -M[i2][j]])
            for r in half:
                bit = (fn >> r) & 1; x = val[6 + i][r]
                cl.append([-M[i][j], x if bit else -x])
    for i in range(K):
        for j in range(L):
            for j2 in range(j): cl.append([-M[i][j], -M[i][j2]])
        # a gate matched to nothing dies under the restriction: constant c there, or a copy of one of its inputs
        one = nv(); cp = nv()
        cl.append([M[i][j] for j in range(L)] + [one, cp])
        for r in half: cl.append([-one, val[6 + i][r] if c else -val[6 + i][r]])   # constant c on the restricted half
        for (a, b), sv in sel[i].items():
            ea = nv(); eb = nv(); cl.append([-cp, -sv, ea, eb])
            for r in half:
                x = val[6 + i][r]
                for e, src in ((ea, val[a][r]), (eb, val[b][r])):
                    if src == TRUE: cl.append([-e, x])
                    elif src == -TRUE: cl.append([-e, -x])
                    else: cl.append([-e, -x, src]); cl.append([-e, x, -src])
    sol = Solver(name=solver, bootstrap_with=cl)
    if not sol.solve(): return None
    return decode(sol.get_model(), sel, typ, inputs, K)
def check(T, circ):
    for x in range(64):
        w = [(x >> i) & 1 for i in range(6)]
        for op, a, b in circ: w.append(w[a] & w[b] if op == 'and' else w[a] | w[b])
        if w[-1] != (T >> x) & 1: return False
    return True
if __name__ == '__main__':
    T = int(sys.argv[1]); K = int(sys.argv[2]); v = int(sys.argv[3]); c = int(sys.argv[4]); L = int(sys.argv[5]); mx = int(sys.argv[6]) if len(sys.argv) > 6 else 200
    T1 = sum(1 << x for x in range(64) if (T >> ((x | (1 << v)) if c else (x & ~(1 << v)))) & 1)
    inputs = [i for i in range(6) if i != v]; t0 = time.time()
    cache = os.environ.get('SETS'); stride = int(os.environ.get('STRIDE', '1')); off = int(os.environ.get('OFF', '0'))
    if cache and os.path.exists(cache): sets = {tuple(tuple(y) for y in x): None for x in json.load(open(cache))}; n = len(sets)
    else:
        sets, n = optimal_sets(T1, inputs, L, mx, 600)
        if cache: json.dump([[list(y) for y in x] for x in sets], open(cache, 'w'))
    print('restricted function x%d=%d: %d circuits with %d gates enumerated, %d distinct gate-function sets' % (v, c, n, L, len(sets)), round(time.time() - t0, 1), 's', flush=True)
    for k, fs in enumerate(sets):
        if k % stride != off: continue
        t1 = time.time(); C = pinned(T, K, v, c, fs)
        print('set', k, 'SAT' if C else 'unsat', round(time.time() - t1, 1), 's', flush=True)
        if C:
            print(json.dumps(dict(ok=check(T, C), circ=C)), flush=True)
            if check(T, C): break
