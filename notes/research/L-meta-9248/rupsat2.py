import sys, itertools, time
from pysat.solvers import Cadical153

import os
M, N = int(os.environ.get("PM",5)), int(os.environ.get("PN",4))
T = int(sys.argv[1])          # number of learned clauses (last is the empty clause)
R = int(sys.argv[2])          # propagation rounds

VARS = [(i, j) for i in range(M) for j in range(N)]
LITS = [(v, b) for v in VARS for b in (True, False)]
LI = {l: k for k, l in enumerate(LITS)}
def neg(l): return (l[0], not l[1])
F = []
for i in range(M):
    F.append(frozenset(((i, j), True) for j in range(N)))
for j in range(N):
    for i in range(M):
        for i2 in range(i + 1, M):
            F.append(frozenset({((i, j), False), ((i2, j), False)}))

cnt = [0]
def new():
    cnt[0] += 1
    return cnt[0]
cls = []
c = [[new() for _ in LITS] for _ in range(T)]   # c[t][l]: literal l in learned clause t
for k in range(len(LITS)):
    cls.append([-c[T - 1][k]])                  # last clause empty
f = [[[new() for _ in LITS] for _ in range(R + 1)] for _ in range(T)]
o = {}  # o[t,r,s,k] <-> (not c[s][k]) or f[t][r][neg k]
def O(t, r, s, k):
    key = (t, r, s, k)
    if key not in o:
        x = new(); o[key] = x
        nk = LI[neg(LITS[k])]
        cls.append([-x, -c[s][k], f[t][r][nk]])
    return o[key]
for t in range(T):
    for k, l in enumerate(LITS):
        nk = LI[neg(l)]
        cls.append([-f[t][0][k], c[t][nk]])     # l assumed true <=> neg l in C_t
    for r in range(R):
        for k, l in enumerate(LITS):
            just = [f[t][r][k]]
            for D in F:
                if l in D:
                    u = new(); just.append(u)
                    for l2 in D:
                        if l2 != l:
                            cls.append([-u, f[t][r][LI[neg(l2)]]])
            for s in range(t):
                u = new(); just.append(u)
                cls.append([-u, c[s][k]])
                for k2 in range(len(LITS)):
                    if k2 != k:
                        cls.append([-u, O(t, r, s, k2)])
            cls.append([-f[t][r + 1][k]] + just)
    conf = []
    for D in F:
        u = new(); conf.append(u)
        for l2 in D:
            cls.append([-u, f[t][R][LI[neg(l2)]]])
    for s in range(t):
        u = new(); conf.append(u)
        for k2 in range(len(LITS)):
            cls.append([-u, O(t, R, s, k2)])
    cls.append(conf)
# no tautologies (harmless restriction: a tautological clause never helps propagation)
for t in range(T):
    for v in VARS:
        cls.append([-c[t][LI[(v, True)]], -c[t][LI[(v, False)]]])
print('vars', cnt[0], 'clauses', len(cls), flush=True)
t0 = time.time()
with Cadical153(bootstrap_with=cls) as S:
    res = S.solve()
    print('T', T, 'R', R, 'SAT' if res else 'UNSAT', round(time.time() - t0, 1), 's', flush=True)
    if res:
        m = set(x for x in S.get_model() if x > 0)
        for t in range(T):
            C = [LITS[k] for k in range(len(LITS)) if c[t][k] in m]
            print(t, sorted(C))
