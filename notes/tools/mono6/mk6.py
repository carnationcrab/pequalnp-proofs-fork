import re, json, sys, os
G = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, G)
from tables6 import tables, big_expr, info
import importlib.util
_spec = importlib.util.spec_from_file_location('mk8', os.path.join(G, '..', 'gen', 'mk.py')); mk8 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(mk8)
rootblock = mk8.rootblock
TPL_ID = '48222'
def idx(L, pred, start=0):
    for i in range(start, len(L)):
        if pred(L[i]): return i
    raise KeyError
def pairs(T): return '[' + ', '.join('(%d, %d)' % tuple(e) for e in T) + ']'
def vs(m): return [i for i in range(6) if (m >> i) & 1]
def fexpr(mins): return ' || '.join('(' + ' && '.join('x %d' % v for v in vs(m)) + ')' for m in mins)
def efexpr(mins):
    def term(m):
        v = vs(m); s = 'rawP.getD %d 0' % v[0]
        for u in v[1:]: s = '(' + s + ' &&& rawP.getD %d 0)' % u
        return s
    t = [term(m) for m in mins]
    s = '(' * (len(t) - 1) + t[0]
    for u in t[1:]: s += ' ||| ' + u + ')'
    return s
def tsplit(T): return '%d * 2 ^ 32 + %d' % (T >> 32, T & (2 ** 32 - 1))
HDR = [
 "-- The generic text of this file (the kernel-run search and its soundness proof, the circuit bridge, the six-input wrapper) is copied",
 "-- from the merged PEqualNP.Outside.L_meta_48222 (Apache License 2.0), which copies it from PEqualNP.Outside.L_meta_30723 (xyzzyy, pull request 43863).",
 "-- Sibling files credit the search to PEqualNP.Outside.L_meta_1673 by Trey Kind (pull request 6929) and the",
 "-- NOT-aware root to L-meta-15028 (edmoreno). Only the data differ: the sample positions, the bound tables, the root checks and",
 "-- the monotone witness of this table. This file declares its own data types (records for the search state and inductive predicates).",
]
def common(L, unit, T):
    t = tables(T)
    big = [t['AA'], t['HX'], t['HY']] + t['rawP'] + [t['TG']]
    out = []
    for ln in L:
        m = re.match(r'def bigNat_(\d+) : Nat := ', ln)
        if m:
            k = int(m.group(1))
            if k >= 10: continue
            ln = 'def bigNat_%d : Nat := %s' % (k, big_expr(big[k]))
        elif ln.startswith('def NN : Nat := '): ln = 'def NN : Nat := %d' % t['NN']
        elif ln.startswith('def segsX : '): ln = 'def segsX : List (ℕ × ℕ) := ' + pairs(t['segsX'])
        elif ln.startswith('def segsY : '): ln = 'def segsY : List (ℕ × ℕ) := ' + pairs(t['segsY'])
        ln = ln.replace('L_meta_' + TPL_ID, 'L_meta_' + unit)
        out.append(ln)
    i0 = idx(out, lambda s: s.startswith('--')); i1 = i0
    while out[i1].startswith('--'): i1 += 1
    out[i0:i1] = HDR
    return out, t
def eng(L, unit, T):
    out, t = common(L, unit, T)
    k = idx(out, lambda s: s.startswith('def rt3 : '))
    return '\n'.join(out[:k] + ['end PEqualNP.Outside.L_meta_' + unit, '']), t
def full(L, unit, T, rt3, rt2, rt1, s, wit, stmt, plan=None):
    out, t = common(L, unit, T); c = s - 1; mins = t['mins']
    k = idx(out, lambda x: x.startswith('def rt3 : '))
    out[k] = 'def rt3 : List (ℕ × ℕ) := ' + pairs(rt3)
    out[k+1] = 'def rt2 : List (ℕ × ℕ) := ' + pairs(rt2)
    out[k+2] = 'def rt1 : List (ℕ × ℕ) := ' + pairs(rt1)
    a = idx(out, lambda x: x.startswith('theorem root_p'), k) - 2
    b = idx(out, lambda x: x.startswith('  exact imp_of_live (L := 12)'), a)
    assert out[a].startswith('set_option maxRecDepth')
    out[a:b+1] = rootblock(s, plan)
    i = idx(out, lambda x: x.startswith('def f (x : Fin 6 → Bool)'))
    out[i] = 'def f (x : Fin 6 → Bool) : Bool := ' + fexpr(mins)
    assert out[i+1].startswith('def EF : ')
    out[i+1] = 'def EF : ℕ := ' + efexpr(mins)
    i = idx(out, lambda x: x.startswith('def target : '), i)
    out[i] = 'def target : (Fin 6 → Bool) → Bool := fun x => Nat.testBit (%s) (∑ i : Fin 6, if x i then 2 ^ (i : ℕ) else 0)' % tsplit(T)
    i = idx(out, lambda x: x.startswith('def witness : Circuit :='), i)
    out[i+1] = '  ⟨[' + ', '.join('⟨.%s, [%d, %d]⟩' % tuple(g) for g in wit) + '], %d⟩' % (6 + s - 1)
    i = idx(out, lambda x: x.startswith('  have hws : witness.size = 12'), i)
    out[i] = out[i].replace('12', str(s))
    i = idx(out, lambda x: x.startswith('  · have hge : 12 ≤ gates.length'), i)
    out[i] = out[i].replace('12', str(s))
    assert '< 11' in out[i+2] and '= 11' in out[i+4]
    out[i+2] = out[i+2].replace('11', str(c)); out[i+4] = out[i+4].replace('11', str(c))
    i = idx(out, lambda x: x.startswith('theorem PEqualNP.Outside.L_meta_' + unit), i)
    assert out[i+1].strip() == 'exact PEqualNP.Outside.L_meta_%s.solve' % unit
    out[i] = stmt + ' := by'
    return '\n'.join(out), t
def stmt_of(unit):
    """the theorem line of the desk skeleton, without the trailing ':= by'"""
    for ln in open(os.path.join(os.environ.get('PNP_REPO', '.'), 'lean/PEqualNP/Outside/L_meta_%s.lean' % unit)).read().split('\n'):
        if ln.startswith('theorem PEqualNP.Outside.L_meta_' + unit):
            assert ln.endswith(' := by'); return ln[:-len(' := by')]
    raise KeyError
if __name__ == '__main__':
    # self-check: regenerate the template from its own data
    import dec
    src = open(G + '/tpl_48222.lean').read(); L = src.split('\n')
    s_, big, NN, sx, sy, T = dec.load(G + '/tpl_48222.lean')
    g = lambda n: eval(re.search(r'^def %s : List \(ℕ × ℕ\) := (.*)$' % n, src, re.M).group(1))
    wit = [(m.group(1), int(m.group(2)), int(m.group(3))) for m in re.finditer(r'⟨\.(and|or), \[(\d+), (\d+)\]⟩', L[idx(L, lambda x: x.startswith('def witness'))+1])]
    stmt = L[idx(L, lambda x: x.startswith('theorem PEqualNP.Outside.L_meta_48222'))][:-len(' := by')]
    out, t = full(L, '48222', T, g('rt3'), g('rt2'), g('rt1'), len(wit), wit, stmt, plan={('p', 1): 3, ('p', 2): 1})
    O = out.split('\n')
    import difflib
    d = [x for x in difflib.unified_diff(L, O, lineterm='', n=0) if not x.startswith(('---', '+++', '@@'))]
    print('template lines', len(L), 'regenerated', len(O), 'changed lines', len(d))
    for x in d[:400]:
        if 'bigNat_1' in x and x[1:].startswith('def bigNat_1'): continue
        print(x[:170])
