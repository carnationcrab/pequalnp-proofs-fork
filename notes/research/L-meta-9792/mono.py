# least number of AND/OR gates of fan-in two (all gates counted) for the edge function of a small graph
import sys, itertools, time
from pysat.solvers import Cadical153
def search(n, E, N, rows=None):
    ROWS = list(range(1 << n)) if rows is None else rows
    f = [1 if any(t >> a & 1 and t >> b & 1 for a, b in E) else 0 for t in ROWS]
    nv = [0]
    def new():
        nv[0] += 1; return nv[0]
    cl = []
    val = [[new() for _ in ROWS] for _ in range(N)]
    tA = [new() for _ in range(N)]
    s1 = [[new() for _ in range(n + g)] for g in range(N)]
    s2 = [[new() for _ in range(n + g)] for g in range(N)]
    A = [[new() for _ in ROWS] for _ in range(N)]; B = [[new() for _ in ROWS] for _ in range(N)]
    def exactly_one(xs):
        cl.append(list(xs))
        for a, b in itertools.combinations(xs, 2): cl.append([-a, -b])
    for g in range(N):
        exactly_one(s1[g]); exactly_one(s2[g])
        for a in range(n + g):
            for b in range(a + 1): cl.append([-s1[g][a], -s2[g][b]])
        for ti, t in enumerate(ROWS):
            for a in range(n + g):
                for s, Z in ((s1[g][a], A[g][ti]), (s2[g][a], B[g][ti])):
                    if a < n: cl.append([-s, Z if t >> a & 1 else -Z])
                    else:
                        x = val[a - n][ti]; cl.append([-s, -Z, x]); cl.append([-s, Z, -x])
            v, a, b = val[g][ti], A[g][ti], B[g][ti]
            cl += [[-tA[g], -v, a], [-tA[g], -v, b], [-tA[g], v, -a, -b]]
            cl += [[tA[g], v, -a], [tA[g], v, -b], [tA[g], -v, a, b]]
        if g < N - 1: cl.append([s[j][n + g] for j in range(g + 1, N) for s in (s1, s2)])
    for ti, t in enumerate(ROWS): cl.append([val[N - 1][ti] if f[ti] else -val[N - 1][ti]])
    with Cadical153(bootstrap_with=cl) as S:
        if not S.solve(): return None
        m = set(x for x in S.get_model() if x > 0)
        return [('and' if tA[g] in m else 'or', [i for i in range(n + g) if s1[g][i] in m][0], [i for i in range(n + g) if s2[g][i] in m][0]) for g in range(N)]
def tau(n, E):
    for k in range(n + 1):
        for S in itertools.combinations(range(n), k):
            if all(a in S or b in S for a, b in E): return k
G = {
 'P4': (4, [(0,1),(1,2),(2,3)]),
 'P5': (5, [(0,1),(1,2),(2,3),(3,4)]),
 'P6': (6, [(0,1),(1,2),(2,3),(3,4),(4,5)]),
 'spider222': (7, [(0,1),(0,2),(0,3),(1,4),(2,5),(3,6)]),
 'P7': (7, [(i,i+1) for i in range(6)]),
 'C6': (6, [(i,(i+1)%6) for i in range(6)]),
 'C6+pendant': (7, [(i,(i+1)%6) for i in range(6)]+[(0,6)]),
 'doublestar': (6, [(0,1),(0,2),(0,3),(3,4),(3,5)]),
 'C5': (5, [(i,(i+1)%5) for i in range(5)]),
 'C7': (7, [(i,(i+1)%7) for i in range(7)]),
 'K3': (3, [(0,1),(1,2),(0,2)]),
 'C8': (8, [(i,(i+1)%8) for i in range(8)]),
}
for name in sys.argv[1:]:
    n, E = G[name]; ub = len(E) + tau(n, E) - 1
    for N in range(max(1, ub - 2), ub + 1):
        t0 = time.time(); r = search(n, E, N)
        print(name, 'E', len(E), 'tau', tau(n, E), 'N', N, 'none' if r is None else r, '%.1fs' % (time.time() - t0), flush=True)
        if r is not None: break
