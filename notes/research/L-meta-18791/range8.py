# L-meta-18791, range 8 of 9: exhaustive search by SAT.
#
# Range 8: 10 gates, AND/OR/NOT of at most two inputs; wire 0 (x_0) is listed only by gate 8; gate 8 is an OR
# listing x_0 and another wire h (h != 0, h < 15); the only later gate, gate 9, is an AND listing gate 8 (wire 15);
# the circuit computes the 7-cycle function f.
#
# Reduction used here (by hand, see notes):
#  * f depends on x_0, and x_0 reaches the output only through gate 8 and then gate 9, so the output is wire 16
#    and gate 9 lists wire 15 and one more wire w: f = (x_0 OR h) AND w. (Output wire 15 fails at x_0 alone;
#    gate 9 = [15] or [15,15] is the same; w = 15 likewise; w >= 16 or w missing reads false or gives wire 15.)
#  * w cannot be wire 0 (only gate 8 lists it), so h and w are wires 1..14: inputs x_1..x_6 or gates 0..7, and
#    gates 0..7 never list wire 0, so h and w are functions of x_1..x_6 alone.
#  * x_0 = 1 gives w = x_1 OR x_6 OR P, and x_0 = 0 gives h AND w = P, where
#    P = x1x2 OR x2x3 OR x3x4 OR x4x5 OR x5x6. So: h = 1 where P = 1, h = 0 where P = 0 and (x_1 or x_6),
#    h free where x_1 = x_6 = 0 and P = 0. (Then h is 1 at x_2 = x_3 = 1, others 0: the last clause of the
#    statement holds by itself.)
#  * Gates 0..7 may be degenerate (no input, one input, a repeated input, a wire that does not exist yet and
#    reads false, a second input of a NOT). Replacing each wire by a constant or by an earlier proper wire with
#    the same function turns them into at most 8 PROPER gates (AND/OR of two distinct earlier wires, NOT of one
#    earlier wire) over x_1..x_6 in which h and w are still wires; h and w are not constants and not inputs.
#  So range 8 holds a witness iff for some N <= 8 there are N proper gates over 6 inputs, every gate read by a
#  later gate or equal to h or w, with two gate wires h, w as above. This program asks a SAT solver for each N.
import sys, itertools
from pysat.solvers import Cadical153
NIN = 6
ROWS = list(range(1 << NIN))            # bit j of a row = x_{j+1}
def bit(t, j): return t >> j & 1
def P(t): return any(bit(t, j) and bit(t, j + 1) for j in range(5))
W = [1 if (bit(t, 0) or bit(t, 5) or P(t)) else 0 for t in ROWS]
HREQ = [1 if P(t) else (0 if (bit(t, 0) or bit(t, 5)) else None) for t in ROWS]
def search(N, want_model=False):
    nv = [0]
    def new():
        nv[0] += 1; return nv[0]
    cl = []
    nw = NIN + N
    val = [[None] * len(ROWS) for _ in range(nw)]
    for g in range(N):
        for t in ROWS: val[NIN + g][t] = new()
    def lit(w, t):                         # literal for "wire w is true at row t": ('c', 0/1) for inputs
        if w < NIN: return ('c', bit(t, w))
        return ('v', val[w][t])
    tN = [new() for _ in range(N)]; tA = [new() for _ in range(N)]; tO = [new() for _ in range(N)]
    s1 = [[new() for _ in range(NIN + g)] for g in range(N)]
    s2 = [[new() for _ in range(NIN + g)] for g in range(N)]
    A = [[new() for _ in ROWS] for _ in range(N)]; B = [[new() for _ in ROWS] for _ in range(N)]
    def exactly_one(xs):
        cl.append(list(xs))
        for a, b in itertools.combinations(xs, 2): cl.append([-a, -b])
    for g in range(N):
        exactly_one([tN[g], tA[g], tO[g]])
        exactly_one(s1[g])
        # NOT: no second operand; AND/OR: exactly one, and it comes after the first
        cl.append([tN[g]] + s2[g])
        for a, b in itertools.combinations(s2[g], 2): cl.append([-a, -b])
        for b in s2[g]: cl.append([-tN[g], -b])
        for a in range(NIN + g):
            for b in range(a + 1):
                cl.append([-s1[g][a], -s2[g][b]])
        for t in ROWS:
            for a in range(NIN + g):
                k, x = lit(a, t)
                for s, Z in ((s1[g][a], A[g][t]), (s2[g][a], B[g][t])):
                    if k == 'c':
                        cl.append([-s, Z if x else -Z])
                    else:
                        cl.append([-s, -Z, x]); cl.append([-s, Z, -x])
            v, a, b = val[NIN + g][t], A[g][t], B[g][t]
            cl += [[-tN[g], -v, -a], [-tN[g], v, a]]
            cl += [[-tA[g], -v, a], [-tA[g], -v, b], [-tA[g], v, -a, -b]]
            cl += [[-tO[g], v, -a], [-tO[g], v, -b], [-tO[g], -v, a, b]]
    ow = [new() for _ in range(N)]; oh = [new() for _ in range(N)]
    exactly_one(ow); exactly_one(oh)
    for g in range(N):
        for t in ROWS:
            v = val[NIN + g][t]
            cl.append([-ow[g], v if W[t] else -v])
            if HREQ[t] is not None: cl.append([-oh[g], v if HREQ[t] else -v])
        # every gate is h, w, or read by a later gate
        cl.append([ow[g], oh[g]] + [s[j][NIN + g] for j in range(g + 1, N) for s in (s1, s2)])
    with Cadical153(bootstrap_with=cl) as S:
        ok = S.solve()
        if not ok: return None
        m = set(x for x in S.get_model() if x > 0)
        gates = []
        for g in range(N):
            op = 'not' if tN[g] in m else 'and' if tA[g] in m else 'or'
            a = [i for i in range(NIN + g) if s1[g][i] in m]; b = [i for i in range(NIN + g) if s2[g][i] in m]
            gates.append((op, a + b))
        return gates, [g for g in range(N) if oh[g] in m][0], [g for g in range(N) if ow[g] in m][0]
if __name__ == '__main__':
    lo = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    hi = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    for N in range(lo, hi + 1):
        r = search(N)
        print('N =', N, ':', 'no circuit' if r is None else 'FOUND %r' % (r,), flush=True)
        if r is not None: break
