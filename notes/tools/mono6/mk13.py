"""Generator for the six-input family with the heavier engine (restrictions to 0 and to 1), template
= merged L_meta_44636.  Z masks: bit i (i < 6) sets input i to 0, bit 6+i sets input i to 1."""
import re, json, sys, os
G = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, G)
from tables6 import tables, big_expr
TPL = G + '/tpl13_44636.lean'; TPL_ID = '44636'
def idx(L, pred, start=0):
    for i in range(start, len(L)):
        if pred(L[i]): return i
    raise KeyError
def pairs(T): return '[' + ', '.join('(%d, %d)' % tuple(e) for e in T) + ']'
def vs(m): return [i for i in range(6) if (m >> i) & 1]
def nest(items, op):
    s = items[0]
    for u in items[1:]: s = '(' + s + ' ' + op + ' ' + u + ')'
    return s
def fexpr(mins): return nest([nest(['x %d' % v for v in vs(m)], '&&') for m in mins], '||')
def efexpr(mins): return nest([nest(['rawP.getD %d 0' % v for v in vs(m)], '&&&') for m in mins], '|||')
def tsplit(T): return '%d * 2 ^ 32 + %d' % (T >> 32, T & (2 ** 32 - 1))
def cutmasks(t):
    NN = t['NN']; FULL = (1 << NN) - 1; FP = (1 << 64) - 1; P = t['rawP']; AA = t['AA']; out = []
    for v in range(6): out.append((P[v] & FULL) | ((P[v] >> NN) & FULL))
    for v in range(6):
        X = P[v] & FULL; Y = (P[v] >> NN) & FULL
        out.append(FULL & ~((X & Y & AA) | (X & FP)))
    return out
def common(L, unit, T, MM):
    t = tables(T); big = [t['AA'], t['HX'], t['HY']] + t['rawP'] + [t['TG']]; out = []
    for ln in L:
        m = re.match(r'def bigNat_(\d+) : Nat := ', ln)
        if m: ln = 'def bigNat_%s : Nat := %s' % (m.group(1), big_expr(big[int(m.group(1))]))
        elif ln.startswith('def NN : Nat := '): ln = 'def NN : Nat := %d' % t['NN']
        elif ln.startswith('def segsX : '): ln = 'def segsX : List (ℕ × ℕ) := ' + pairs(t['segsX'])
        elif ln.startswith('def segsY : '): ln = 'def segsY : List (ℕ × ℕ) := ' + pairs(t['segsY'])
        elif ln.startswith('def cutMasks : '): ln = 'def cutMasks : List ℕ := [' + ', '.join('(' + big_expr(m) + ')' for m in cutmasks(t)) + ']'
        elif ln.startswith('def MM : ℕ := '): ln = 'def MM : ℕ := %d' % MM
        out.append(ln.replace('L_meta_' + TPL_ID, 'L_meta_' + unit))
    return out, t
def eng(unit, T, MM):
    L = open(TPL).read().split('\n'); out, t = common(L, unit, T, MM)
    k = idx(out, lambda s: s.startswith('def row3g0 : '))
    return '\n'.join(out[:k] + ['end PEqualNP.Outside.L_meta_' + unit, '']), t
D2 = ['set_option maxRecDepth 100000 in', 'set_option maxHeartbeats 0 in']
GS = {3: 4, 2: 4, 1: 1}
def groups(T, n=4): return [T[i:i+n] for i in range(0, len(T), n)] or [[]]
def tabledefs(rt3, rt2, rt1):
    o = []
    for lvl, T in ((3, rt3), (2, rt2), (1, rt1)):
        gs = groups(T, GS[lvl])
        for i, g in enumerate(gs): o.append('def row%dg%d : List (ℕ × ℕ) := %s' % (lvl, i, pairs(g)))
        o.append('def rt%d : List (ℕ × ℕ) := ' % lvl + ' ++ '.join('row%dg%d' % (lvl, i) for i in range(len(gs))))
    return o
def tableproofs(rt3, rt2, rt1):
    o = []
    for lvl, T, sub, nxt in ((3, rt3, '[]', 'okAll (T := []) r3 (by simp)'), (2, rt2, 'rt3', 'okAll r2 i3'), (1, rt1, '(rt2 ++ rt3)', 'okAll r1 (apI i2 i3)')):
        gs = groups(T, GS[lvl])
        for i in range(len(gs)):
            o += D2 + ['theorem row%dg%dok : row%dg%d.all (fun e => okE [] (pr %s e.1) e) = true := by decide +kernel' % (lvl, i, lvl, i, sub)]
        o += ['theorem r%d : rt%d.all (fun e => okE [] (pr %s e.1) e) = true := by' % (lvl, lvl, sub),
              '  simp only [rt%d, List.all_append, Bool.and_true, %s]' % (lvl, ', '.join('row%dg%dok' % (lvl, i) for i in range(len(gs)))),
              'lemma i%d : ∀ e ∈ rt%d, Imp [] e.1 e.2 := %s' % (lvl, lvl, nxt)]
    return o
def rootblock(s, MM, plan):
    """plan[(K, t)] = list of (mask, ph) pieces covering all residues with one ph = 1; default one piece (FF, 1)."""
    c = s - 1; o = D2 + ['theorem root_p : pOk 0 rt = true := by decide +kernel']
    def sec(K, ts):
        for t in ts:
            pcs = plan.get((K, t))
            if not pcs:
                o.extend(D2 + ['theorem k%dt%dok : chk [] rt 0 %d %d FF 1 = false := by decide +kernel' % (K, t, K, t),
                               'lemma k%dt%d : ∃ M : List (ℕ × ℕ), mFull M = true ∧ ∀ p ∈ M, chk [] rt 0 %d %d p.1 p.2 = false := one k%dt%dok' % (K, t, K, t, K, t)])
                continue
            for i, (m, ph) in enumerate(pcs):
                o.append('def k%dt%dm%d : ℕ := %s' % (K, t, i, big_expr(m)))
                o.extend(D2 + ['theorem k%dt%dc%d : chk [] rt 0 %d %d k%dt%dm%d %d = false := by decide +kernel' % (K, t, i, K, t, K, t, i, ph)])
            M = '[' + ', '.join('(k%dt%dm%d, %d)' % (K, t, i, ph) for i, (m, ph) in enumerate(pcs)) + ']'
            o.extend(D2 + ['theorem k%dt%dfull : mFull %s = true := by decide +kernel' % (K, t, M),
                           'lemma k%dt%d : ∃ M : List (ℕ × ℕ), mFull M = true ∧ ∀ p ∈ M, chk [] rt 0 %d %d p.1 p.2 = false := by' % (K, t, K, t),
                           '  refine ⟨%s, k%dt%dfull, fun p hp => ?_⟩' % (M, K, t),
                           '  simp only [List.mem_cons, List.mem_singleton, List.not_mem_nil, or_false] at hp',
                           '  rcases hp with ' + ' | '.join(['h'] * len(pcs))]
                          + ['  · subst h; exact k%dt%dc%d' % (K, t, i) for i in range(len(pcs))])
    sec(c - 1, range(0, c)); sec(c, range(1, s))
    o += ['lemma iroot : Imp [] 0 %d := imp_ts (Or.inl rfl) root_p (by norm_num) ir (fun t ht => by' % c, '  interval_cases t']
    o += ['  · exact k%dt%d' % (c - 1, t) for t in range(c - 1)] + ['  · exact k%dt%d)' % (c - 1, c - 1)]
    o += ['lemma iroot_pos {t : ℕ} {S : Finset ℕ} (ht1 : 1 ≤ t) (hS : (S : Set ℕ) ⊆ C (mz 0) (WZ [] 0))',
          '    (hl : Live Z0 (mz 0) (tz 0) %d t S) : False := by' % c,
          '  have hmin : ∀ q < %d, ¬ Sol Z0 (mz 0) (tz 0) q (C (mz 0) (WZ [] 0)) := fun q hq => iroot q hq' % c,
          '  have hm0 : Min Z0 (mz 0) (tz 0) %d t S := ⟨hl, fun q hq hs => hmin q hq (hs.mono le_rfl (by rintro x (hx | hx); exact hS hx; exact Or.inr hx))⟩' % c,
          '  have htk : t < %d := by have := hm0.size.2; omega' % s,
          '  apply imp_of_live (L := %d) (Or.inl rfl) root_p (by norm_num) ir (by omega) hS hl hmin' % s,
          '  right', '  interval_cases t'] + ['  · exact k%dt%d' % (c, t) for t in range(1, s)]
    return o
def full(unit, T, MM, rt3, rt2, rt1, wit, stmt, plan):
    L = open(TPL).read().split('\n'); out, t = common(L, unit, T, MM); s = len(wit); c = s - 1; mins = t['mins']
    a = idx(out, lambda x: x.startswith('def row3g0 : ')); b = idx(out, lambda x: x.startswith('def pr '), a)
    out[a:b] = tabledefs(rt3, rt2, rt1)
    a = idx(out, lambda x: x.startswith('theorem row3g0ok ')) - 2; b = idx(out, lambda x: x.startswith('lemma ir '), a)
    assert out[a].startswith('set_option'); out[a:b] = tableproofs(rt3, rt2, rt1)
    a = idx(out, lambda x: x.startswith('theorem root_p')) - 2; b = idx(out, lambda x: x.startswith('open PEqualNP.CircuitLowerBounds PEqualNP.MetaComplexity'), a)
    assert out[a].startswith('set_option'); out[a:b] = rootblock(s, MM, plan)
    i = idx(out, lambda x: x.startswith('def f (x : Fin 6 → Bool)'))
    out[i] = 'def f (x : Fin 6 → Bool) : Bool := ' + fexpr(mins); assert out[i+1].startswith('def EF : '); out[i+1] = 'def EF : ℕ := ' + efexpr(mins)
    i = idx(out, lambda x: x.startswith('def target : '), i)
    out[i] = 'def target : (Fin 6 → Bool) → Bool := fun x => Nat.testBit (%s) (∑ i : Fin 6, if x i then 2 ^ (i : ℕ) else 0)' % tsplit(T)
    i = idx(out, lambda x: x.startswith('def witness : Circuit :='), i)
    out[i+1] = '  ⟨[' + ', '.join('⟨.%s, [%d, %d]⟩' % tuple(g) for g in wit) + '], %d⟩' % (6 + s - 1)
    i = idx(out, lambda x: x.startswith('  have hws : witness.size = 13'), i); out[i] = out[i].replace('13', str(s))
    i = idx(out, lambda x: x.startswith('  · have hge : 13 ≤ gates.length'), i); out[i] = out[i].replace('13', str(s))
    j = idx(out, lambda x: 'hlt2 : gates.length < 12' in x, i); out[j] = out[j].replace('12', str(c))
    j = idx(out, lambda x: 'heq : gates.length = 12' in x, j); out[j] = out[j].replace('12', str(c))
    i = idx(out, lambda x: x.startswith('theorem PEqualNP.Outside.L_meta_' + unit), j)
    tail = out[i+1:]; out[i] = stmt + ' := by'
    return '\n'.join(out), t, tail
if __name__ == '__main__':
    # self-check on the template: regenerate it from its own data and report the differing lines
    import dec, difflib
    src = open(TPL).read(); L = src.split('\n'); s_, big, NN, sx, sy, T = dec.load(TPL)
    MM = int(re.search(r'^def MM : ℕ := (\d+)', src, re.M).group(1))
    def rows(l): return [e for m in re.finditer(r'^def row%dg\d+ : List \(ℕ × ℕ\) := (.*)$' % l, src, re.M) for e in eval(m.group(1))]
    wit = [(m.group(1), int(m.group(2)), int(m.group(3))) for m in re.finditer(r'⟨\.(and|or), \[(\d+), (\d+)\]⟩', L[idx(L, lambda x: x.startswith('def witness'))+1])]
    stmt = L[idx(L, lambda x: x.startswith('theorem PEqualNP.Outside.L_meta_44636'))]; stmt = stmt[:stmt.rindex(' := by')]
    out, t, tail = full('44636', T, MM, rows(3), rows(2), rows(1), wit, stmt, {})
    O = out.split('\n'); d = [x for x in difflib.unified_diff(L, O, lineterm='', n=0) if not x.startswith(('---', '+++', '@@'))]
    core = [x for x in d if not re.match(r'^[+-](theorem k1|lemma k1|  · subst|  refine|  simp only \[List.mem_cons|  rcases hp|set_option|def k1)', x)]
    print('template', len(L), 'regenerated', len(O), 'changed', len(d), 'outside root checks', len(core)); print('tail', tail[:3])
    for x in core[:14]: print(x[:200])
