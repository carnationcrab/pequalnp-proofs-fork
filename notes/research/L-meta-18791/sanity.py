# Checks of range8.py: the encoder finds circuits when they exist, and what it finds is right by plain evaluation.
import sys
import range8 as R
def run(gates):
    out = []
    for t in R.ROWS:
        w = [R.bit(t, j) for j in range(R.NIN)]
        for op, ins in gates:
            if op == 'not': w.append(1 - w[ins[0]])
            elif op == 'and': w.append(w[ins[0]] & w[ins[1]])
            else: w.append(w[ins[0]] | w[ins[1]])
        out.append(w)
    return out
for N in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
    r = R.search(N)
    if r is None: print('N =', N, 'no circuit', flush=True); continue
    gates, h, w = r
    vals = run(gates)
    okw = all(vals[t][R.NIN + w] == R.W[t] for t in R.ROWS)
    okh = all(R.HREQ[t] is None or vals[t][R.NIN + h] == R.HREQ[t] for t in R.ROWS)
    # the full 7-input function (x0 or h) and w
    full = all((((x0 | vals[t][R.NIN + h]) & vals[t][R.NIN + w]) ==
                (1 if any(([x0] + [R.bit(t, j) for j in range(6)])[i] and ([x0] + [R.bit(t, j) for j in range(6)])[(i + 1) % 7] for i in range(7)) else 0))
               for t in R.ROWS for x0 in (0, 1))
    print('N =', N, 'FOUND', gates, 'h = gate', h, 'w = gate', w, '| w ok', okw, '| h ok', okh, '| 7-cycle ok', full, flush=True)
    break
