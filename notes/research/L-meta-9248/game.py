import sys, itertools
from functools import lru_cache
sys.setrecursionlimit(10000)
M, N = int(sys.argv[1]), int(sys.argv[2])
NV = M * N
def idx(i, j): return i * N + j
PERMS = []
for pp in itertools.permutations(range(M)):
    for hp in itertools.permutations(range(N)):
        PERMS.append([idx(pp[i], hp[j]) for i in range(M) for j in range(N)])

def closure(T, Fm, v, b):
    # T, Fm: bitmasks of true / false vars. returns (T, F) or None on conflict
    stack = [(v, b)]
    while stack:
        v, b = stack.pop()
        bit = 1 << v
        if b:
            if Fm & bit: return None
            if T & bit: continue
            T |= bit
            i, j = divmod(v, N)
            for k in range(M):
                if k != i: stack.append((idx(k, j), False))
        else:
            if T & bit: return None
            if Fm & bit: continue
            Fm |= bit
            i, j = divmod(v, N)
            row = [idx(i, h) for h in range(N)]
            if any(T >> x & 1 for x in row): continue
            unk = [x for x in row if not ((T | Fm) >> x & 1)]
            if len(unk) == 0: return None
            if len(unk) == 1: stack.append((unk[0], True))
    # final safety check (rows)
    for i in range(M):
        row = [idx(i, h) for h in range(N)]
        if any(T >> x & 1 for x in row): continue
        unk = [x for x in row if not ((T | Fm) >> x & 1)]
        if len(unk) < 2: return None
    return T, Fm

def canon(T, Fm):
    best = None
    for p in PERMS:
        t = 0; f = 0
        for x in range(NV):
            if T >> x & 1: t |= 1 << p[x]
            if Fm >> x & 1: f |= 1 << p[x]
        key = (t, f)
        if best is None or key < best: best = key
    return best

memo = {}
def val(T, Fm):
    """largest n with Game n (T,Fm); state assumed BaseSafe."""
    key = canon(T, Fm)
    if key in memo: return memo[key]
    best = None
    for v in range(NV):
        if (T | Fm) >> v & 1: continue
        r = 0
        for b in (False, True):
            c = closure(T, Fm, v, b)
            if c is not None:
                r = max(r, 1 + val(*c))
        if best is None or r < best:
            best = r
            if best == 0: break
    if best is None: best = 10 ** 9
    memo[key] = best
    return best

print(M, N, 'game value', val(0, 0), 'states', len(memo))
