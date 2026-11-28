# SAT search for an AND/OR circuit with exactly s gates for a MONOTONE table on 6 inputs.
# An AND/OR circuit computes a monotone function, so it equals the target as soon as it is true
# on every minimal true point and false on every maximal false point: 22 rows here instead of 64.
import sys, os, time, json
from pysat.solvers import Solver
from tables6 import info
def synth(T, s, solver='cadical153', outop=None, caps=None, full=False, extra=()):
    f, mins, maxz = info(T); rows = mins + maxz; tg = [1]*len(mins) + [0]*len(maxz); nin = 6
    if full: rows = list(range(64)); tg = [f(x) for x in rows]
    R = len(rows)
    vid = [0]
    def nv(): vid[0] += 1; return vid[0]
    cl = []; TRUE = nv(); cl.append([TRUE])
    val = [[TRUE if (rows[r] >> j) & 1 else -TRUE for r in range(R)] for j in range(nin)]
    for op, a, b in extra:   # gates fixed in advance: they become extra base wires
        val.append([(TRUE if ((val[a][r] == TRUE) and (val[b][r] == TRUE) if op == 'and' else (val[a][r] == TRUE) or (val[b][r] == TRUE)) else -TRUE) for r in range(R)])
    nin += len(extra); s -= len(extra)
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
    if outop is not None: cl.append([typ[s-1] if outop == 'or' else -typ[s-1]])
    usedx = set()
    for op, a, b in extra: usedx.add(a); usedx.add(b)
    for w in range(nin + s - 1):
        if w in usedx: continue   # already read by a gate fixed in advance
        cl.append([sel[h][p] for h in range(max(0, w-nin+1), s) for p in sel[h] if w in p])
    for g in range(s - 1):
        n = nin + g
        for (j, k), a in sel[g].items():
            for (j2, k2), b in sel[g+1].items():
                if k2 == n: continue
                if (k2, j2) < (k, j): cl.append([-a, -b])
                if (k2, j2) == (k, j): cl.append([-a, -b, -typ[g]]); cl.append([-a, -b, typ[g+1]])
    if caps:
        from pysat.card import CardEnc
        for i in range(6):
            lits = [sel[g][p] for g in range(s) for p in sel[g] if i in p]
            ce = CardEnc.atmost(lits=lits, bound=caps[i], top_id=vid[0]); vid[0] = max(vid[0], ce.nv); cl += ce.clauses
    sol = Solver(name=solver, bootstrap_with=cl)
    if not sol.solve(): return None
    m = set(l for l in sol.get_model() if l > 0); out = []
    for g in range(s):
        (j, k) = [p for p, x in sel[g].items() if x in m][0]
        out.append(('or' if typ[g] in m else 'and', j, k))
    return [tuple(e) for e in extra] + out
def check(T, circ):
    for x in range(64):
        w = [(x >> i) & 1 for i in range(6)]
        for op, a, b in circ: w.append(w[a] & w[b] if op == 'and' else w[a] | w[b])
        if w[-1] != (T >> x) & 1: return False
    return True
if __name__ == '__main__':
    T = int(sys.argv[1]); s = int(sys.argv[2]); t0 = time.time()
    caps = json.loads(os.environ['CAPS']) if os.environ.get('CAPS') else None
    extra = [tuple(e) for e in json.loads(os.environ['EXTRA'])] if os.environ.get('EXTRA') else ()
    c = synth(T, s, os.environ.get('SOLVER', 'cadical153'), os.environ.get('OUTOP'), caps, bool(os.environ.get('FULL')), extra)
    print(json.dumps(dict(s=s, circ=c, ok=(check(T, c) if c else None), secs=round(time.time()-t0, 1))), flush=True)
