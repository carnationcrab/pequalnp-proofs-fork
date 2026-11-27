import sys, random, time
M, N = int(sys.argv[1]), int(sys.argv[2])
TRIES = int(sys.argv[3]); SEED = int(sys.argv[4]); BEST = int(sys.argv[5]) if len(sys.argv) > 5 else 99
random.seed(SEED)
V = [(i, j) for i in range(M) for j in range(N)]
def neg(l): return (l[0], not l[1])
F = [frozenset(((i, j), True) for j in range(N)) for i in range(M)]
F += [frozenset({((i, j), False), ((k, j), False)}) for j in range(N) for i in range(M) for k in range(i + 1, M)]

def up(G, A):
    """unit propagation from literal set A (true). returns (forced set, conflict?)"""
    forced = set(A)
    for l in A:
        if neg(l) in forced: return forced, True
    changed = True
    while changed:
        changed = False
        for D in G:
            unk = None; cnt = 0; sat = False
            for l in D:
                if l in forced: sat = True; break
                if neg(l) not in forced:
                    cnt += 1; unk = l
                    if cnt > 1: break
            if sat or cnt > 1: continue
            if cnt == 0: return forced, True
            forced.add(unk); changed = True
            if neg(unk) in forced: return forced, True
    return forced, False

def is_rup(G, C):
    return up(G, [neg(l) for l in C])[1]

def minimize(G, C):
    C = list(C); random.shuffle(C)
    i = 0
    while i < len(C):
        T = C[:i] + C[i + 1:]
        if is_rup(G, T): C = T
        else: i += 1
    return frozenset(C)

def one_run(limit):
    L = []
    while len(L) < limit:
        G = F + L
        if up(G, [])[1]:
            L.append(frozenset()); return L
        dec = []
        while True:
            forced, conf = up(G, dec)
            if conf: break
            free = [v for v in V if (v, True) not in forced and (v, False) not in forced]
            v = random.choice(free)
            b = random.random() < PTRUE
            dec.append((v, b))
        C = minimize(G, [neg(l) for l in dec])
        L.append(C)
    return None

PTRUE = 0.5
best = None; t0 = time.time()
for t in range(TRIES):
    PTRUE = random.choice([0.2, 0.35, 0.5, 0.7])
    r = one_run(BEST if best is None else len(best) - 1)
    if r is not None and (best is None or len(r) < len(best)):
        best = r
        print('try', t, 'length', len(r), round(time.time() - t0), 's', flush=True)
        for k, C in enumerate(r): print(k, sorted(C), flush=True)
print('done best', None if best is None else len(best))
