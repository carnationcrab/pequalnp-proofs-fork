import sys, ast
# usage: check_run.py M N file   (file: one clause per line, as a python list of ((i,j),bool), oldest first)
M, N = int(sys.argv[1]), int(sys.argv[2])
run = [frozenset(ast.literal_eval(l.split(' ', 1)[1])) for l in open(sys.argv[3]) if l[0].isdigit()]
F = [frozenset(((i, j), True) for j in range(N)) for i in range(M)]
F += [frozenset({((i, j), False), ((k, j), False)}) for j in range(N) for i in range(M) for k in range(i + 1, M)]
def neg(l): return (l[0], not l[1])
def rup(G, C):
    forced = set(neg(l) for l in C)
    while True:
        new = set()
        for D in G:
            for l in D:
                if l not in forced and all(neg(l2) in forced for l2 in D if l2 != l):
                    new.add(l)
        if not new: break
        forced |= new
    return any(all(neg(l) in forced for l in D) for D in G)
G = list(F)
for k, C in enumerate(run):
    ok = rup(G, C)
    print(k, 'RUP' if ok else 'FAIL', sorted(C))
    if not ok: sys.exit(1)
    G.append(C)
print('length', len(run), 'empty in run', frozenset() in run)
