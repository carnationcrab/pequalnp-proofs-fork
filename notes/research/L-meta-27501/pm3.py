# L-meta-27501 / 27500: normal-form circuits (NOT of one earlier wire; AND/OR of two earlier wires a<b) for the
# 3x3 perfect matching function, N gates, output = last gate, every other gate read later.
# Optional prefix: gate 0 = NOT x0, gate 1 = OR(x1, x4).
import sys, itertools, time
from pysat.solvers import Cadical153
NIN = 9
ROWS = list(range(1 << NIN))
def bit(t, j): return t >> j & 1
PMS = [(0,4,8),(0,5,7),(1,3,8),(1,5,6),(2,3,7),(2,4,6)]
def F(t): return int(any(all(bit(t, i) for i in p) for p in PMS))
def search(N, prefix=(('not',(0,)),('or',(1,4))), rows=ROWS, distinct=False):
    nv = [0]
    def new():
        nv[0] += 1; return nv[0]
    cl = []
    R = len(rows)
    val = [[new() for _ in range(R)] for _ in range(N)]
    def lit(w, ti):
        if w < NIN: return ('c', bit(rows[ti], w))
        return ('v', val[w - NIN][ti])
    tN = [new() for _ in range(N)]; tA = [new() for _ in range(N)]; tO = [new() for _ in range(N)]
    s1 = [[new() for _ in range(NIN + g)] for g in range(N)]
    s2 = [[new() for _ in range(NIN + g)] for g in range(N)]
    A = [[new() for _ in range(R)] for _ in range(N)]; B = [[new() for _ in range(R)] for _ in range(N)]
    def exactly_one(xs):
        cl.append(list(xs))
        for a, b in itertools.combinations(xs, 2): cl.append([-a, -b])
    for g in range(N):
        exactly_one([tN[g], tA[g], tO[g]])
        exactly_one(s1[g])
        cl.append([tN[g]] + s2[g])
        for a, b in itertools.combinations(s2[g], 2): cl.append([-a, -b])
        for b in s2[g]: cl.append([-tN[g], -b])
        for a in range(NIN + g):
            for b in range(a + 1): cl.append([-s1[g][a], -s2[g][b]])
        for ti in range(R):
            for a in range(NIN + g):
                k, x = lit(a, ti)
                for s, Z in ((s1[g][a], A[g][ti]), (s2[g][a], B[g][ti])):
                    if k == 'c': cl.append([-s, Z if x else -Z])
                    else: cl.append([-s, -Z, x]); cl.append([-s, Z, -x])
            v, a, b = val[g][ti], A[g][ti], B[g][ti]
            cl += [[-tN[g], -v, -a], [-tN[g], v, a]]
            cl += [[-tA[g], -v, a], [-tA[g], -v, b], [-tA[g], v, -a, -b]]
            cl += [[-tO[g], v, -a], [-tO[g], v, -b], [-tO[g], -v, a, b]]
        if g < N - 1:
            cl.append([s[j][NIN + g] for j in range(g + 1, N) for s in (s1, s2)])
    for ti in range(R):
        v = val[N - 1][ti]; cl.append([v if F(rows[ti]) else -v])
    for g, (op, ins) in enumerate(prefix or ()):
        cl.append([{'not': tN, 'and': tA, 'or': tO}[op][g]]); cl.append([s1[g][ins[0]]])
        if len(ins) > 1: cl.append([s2[g][ins[1]]])
    if distinct:   # every gate differs from every earlier wire somewhere, and is not constant
        for g in range(N):
            for w in range(NIN + g):
                ds = []
                for ti in range(R):
                    k, x = lit(w, ti); v = val[g][ti]
                    if k == 'c': ds.append(-v if x else v)
                    else:
                        d = new(); cl += [[-d, v, x], [-d, -v, -x]]; ds.append(d)
                cl.append(ds)
            cl.append([val[g][ti] for ti in range(R)]); cl.append([-val[g][ti] for ti in range(R)])
    S = Cadical153(bootstrap_with=cl)
    ok = S.solve()
    if not ok: S.delete(); return None
    m = set(x for x in S.get_model() if x > 0); S.delete()
    gates = []
    for g in range(N):
        op = 'not' if tN[g] in m else 'and' if tA[g] in m else 'or'
        gates.append((op, [i for i in range(NIN + g) if s1[g][i] in m] + [i for i in range(NIN + g) if s2[g][i] in m]))
    return gates
def run(gates, t):
    w = [bit(t, j) for j in range(NIN)]
    for op, ins in gates:
        w.append(1 - w[ins[0]] if op == 'not' else (w[ins[0]] & w[ins[1]]) if op == 'and' else (w[ins[0]] | w[ins[1]]))
    return w
if __name__ == '__main__':
    N = int(sys.argv[1]); pre = None if (len(sys.argv) > 2 and sys.argv[2] == 'nopre') else (('not',(0,)),('or',(1,4)))
    t0 = time.time(); r = search(N, pre)
    print('N', N, 'prefix', pre, '->', r, '%.0fs' % (time.time() - t0), flush=True)
    if r: print('valid', all(run(r, t)[-1] == F(t) for t in ROWS))
