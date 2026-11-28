import re, json, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tables import tables, big_expr
TPL_ID = '34102'
def load_tpl(path):
    L = open(path).read().split('\n')
    return L
def idx(L, pred, start=0):
    for i in range(start, len(L)):
        if pred(L[i]): return i
    raise KeyError
def fexpr(E): return ' || '.join('(x %d && x %d)' % e for e in E)
def efexpr(E):
    t = ['(rawP.getD %d 0 &&& rawP.getD %d 0)' % e for e in E]
    s = '(' * (len(E) - 1) + t[0]
    for u in t[1:]: s += ' ||| ' + u + ')'
    return s
def elist(E): return '[' + ', '.join('%d, %d' % e for e in E) + ']'
def pairs(T): return '[' + ', '.join('(%d, %d)' % e for e in T) + ']'
HDR = [
 "-- The search engine and the wrapper are copied from the merged upstream file PEqualNP/Outside/L_meta_34102.lean (Apache License 2.0),",
 "-- whose engine is adapted from PEqualNP.Outside.L_meta_1673 by Trey Kind (pull request 6929) and PEqualNP/Outside/L_meta_26893.lean, with the NOT-aware root (imp_of_live, ex_sol_not, bridge_not) of the merged L-meta-15028 (edmoreno).",
 "-- Only the data differ: the pair table, the bound tables and the monotone witness for this graph. This file declares its own data types (records for the search state and inductive predicates).",
]
def common(L, unit, E, fp):
    t = tables(E, fp)
    big = [t['AA'], t['HX'], t['HY']] + t['rawP'] + [t['TG']]
    out = []
    for ln in L:
        m = re.match(r'def bigNat_(\d+) : Nat := ', ln)
        if m: ln = 'def bigNat_%s : Nat := %s' % (m.group(1), big_expr(big[int(m.group(1))]))
        elif ln.startswith('def NN : Nat := '): ln = 'def NN : Nat := %d' % t['NN']
        elif ln.startswith('def segsX : '): ln = 'def segsX : List (ℕ × ℕ) := ' + pairs(t['segsX'])
        elif ln.startswith('def segsY : '): ln = 'def segsY : List (ℕ × ℕ) := ' + pairs(t['segsY'])
        ln = ln.replace('L_meta_' + TPL_ID, 'L_meta_' + unit)
        out.append(ln)
    # header comments: lines starting with '--' near the top
    i0 = idx(out, lambda s: s.startswith('--'))
    i1 = i0
    while out[i1].startswith('--'): i1 += 1
    out[i0:i1] = HDR
    return out, t
def eng(L, unit, E, fp):
    out, t = common(L, unit, E, fp)
    k = idx(out, lambda s: s.startswith('def rt3 : '))
    out = out[:k] + ['end PEqualNP.Outside.L_meta_' + unit, '']
    return '\n'.join(out), t
MMOD = 214
def hmask(n, i): return sum(1 << r for r in range(MMOD) if r % n == i)
def rootblock(s, plan=None):
    """plan[(kind, t)] = 0: grouped in the _hi theorem; 1: its own theorem; n >= 2: split into the
    NOT-first part and n hash chunks. kind 'r': size s-2, every t; kind 'p': size s-1, t >= 1."""
    plan = dict(plan or {})
    c = s - 1; K0 = s - 2
    D = ['set_option maxRecDepth 100000 in', 'set_option maxHeartbeats 0 in']
    o = []
    for n in sorted(set(v for v in plan.values() if isinstance(v, int) and v >= 2)):
        for i in range(n): o.append('def HM%d_%d : ℕ := %s' % (n, i, big_expr(hmask(n, i))))
    for (kind, t), v in sorted((k, v) for k, v in plan.items() if isinstance(v, (list, tuple))):
        for i, msk in enumerate(v): o.append('def HX%s%d_%d : ℕ := %s' % (kind, t, i, big_expr(msk)))
    o += D + ['theorem root_p : pOk 0 rt = true := by decide +kernel']
    def section(kind, K, L, ts):
        pre = 'root' if kind == 'r' else 'proot'
        mode = {t: plan.get((kind, t), 1 if t < 4 else 0) for t in ts}
        grp = [t for t in ts if isinstance(mode[t], int) and mode[t] == 0]
        if len(grp) == 1: mode[grp[0]] = 1; grp = []
        out = []; bul = {}
        for t in ts:
            n = mode[t]
            if isinstance(n, (list, tuple)):
                mnames = ['HX%s%d_%d' % (kind, t, i) for i in range(len(n))]
                names = ['%s_%d_m' % (pre, t)] + ['%s_%d_c%d' % (pre, t, i) for i in range(len(n))]
                out += D + ['theorem %s : chk [] rt 0 %d %d 0 1 = false := by decide +kernel' % (names[0], K, t)]
                for i in range(len(n)):
                    out += D + ['theorem %s : chk [] rt 0 %d %d %s 0 = false := by decide +kernel' % (names[i + 1], K, t, mnames[i])]
                M = '[(0, 1), ' + ', '.join('(%s, 0)' % x for x in mnames) + ']'
                out += ['set_option maxRecDepth 100000 in',
                        'lemma %s_%d_all : ∃ M : List (ℕ × ℕ), mFull M = true ∧ ∀ p ∈ M, chk [] rt 0 %d %d p.1 p.2 = false :=' % (pre, t, K, t),
                        '  ⟨%s, by decide +kernel, fun p hp => by' % M,
                        '    simp only [List.mem_cons, List.not_mem_nil, or_false] at hp',
                        '    rcases hp with %s' % ' | '.join(['rfl'] * (len(n) + 1)),
                        '    exacts [%s]⟩' % ', '.join(names)]
                bul[t] = 'exact %s_%d_all' % (pre, t)
            elif n == 1:
                out += D + ['theorem %s_%d : chk [] rt 0 %d %d FF 1 = false := by decide +kernel' % (pre, t, K, t)]
                bul[t] = 'exact one %s_%d' % (pre, t)
            elif n >= 2:
                names = ['%s_%d_m' % (pre, t)] + ['%s_%d_c%d' % (pre, t, i) for i in range(n)]
                out += D + ['theorem %s : chk [] rt 0 %d %d 0 1 = false := by decide +kernel' % (names[0], K, t)]
                for i in range(n):
                    out += D + ['theorem %s : chk [] rt 0 %d %d HM%d_%d 0 = false := by decide +kernel' % (names[i + 1], K, t, n, i)]
                M = '[(0, 1), ' + ', '.join('(HM%d_%d, 0)' % (n, i) for i in range(n)) + ']'
                out += ['set_option maxRecDepth 100000 in',
                        'lemma %s_%d_all : ∃ M : List (ℕ × ℕ), mFull M = true ∧ ∀ p ∈ M, chk [] rt 0 %d %d p.1 p.2 = false :=' % (pre, t, K, t),
                        '  ⟨%s, by decide +kernel, fun p hp => by' % M,
                        '    simp only [List.mem_cons, List.not_mem_nil, or_false] at hp',
                        '    rcases hp with %s' % ' | '.join(['rfl'] * (n + 1)),
                        '    exacts [%s]⟩' % ', '.join(names)]
                bul[t] = 'exact %s_%d_all' % (pre, t)
        if grp:
            out += D + ['theorem %s_hi : okT [] rt 0 %d %s = true := by decide +kernel' % (pre, L, '[' + ', '.join(map(str, grp)) + ']')]
            for t in grp: bul[t] = 'exact one h%d' % t
        return out, grp, bul
    sec, grp, bul = section('r', K0, c, list(range(c)))
    o += sec
    o += ['lemma iroot : Imp [] 0 %d := imp_ts (Or.inl rfl) root_p (by norm_num) ir (fun t ht => by' % c]
    if grp:
        o += ['  have h := root_hi',
              "  simp only [okT, List.all_cons, List.all_nil, Bool.and_true, Bool.and_eq_true, Bool.not_eq_true'] at h",
              '  obtain ⟨%s⟩ := h' % ', '.join('h%d' % t for t in grp)]
    o += ['  interval_cases t']
    for t in range(c - 1): o.append('  · ' + bul[t])
    o.append('  · ' + bul[c - 1] + ')')
    sec, grp, bul = section('p', c, s, list(range(1, s)))
    o += sec
    o += ['set_option maxRecDepth 100000 in',
          'lemma iroot_pos {t : ℕ} {S : Finset ℕ} (ht1 : 1 ≤ t) (hS : (S : Set ℕ) ⊆ C (mz 0) (WZ [] 0))',
          '    (hl : Live Z0 (mz 0) (tz 0) %d t S) : False := by' % c,
          '  have hmin : ∀ q < %d, ¬ Sol Z0 (mz 0) (tz 0) q (C (mz 0) (WZ [] 0)) := fun q hq => iroot q hq' % c,
          '  have hm0 : Min Z0 (mz 0) (tz 0) %d t S := ⟨hl, fun q hq hs => hmin q hq (hs.mono le_rfl (by rintro x (hx | hx); exact hS hx; exact Or.inr hx))⟩' % c,
          '  have htk : t < %d := by have := hm0.size.2; omega' % s,
          '  have hM : ∃ M : List (ℕ × ℕ), mFull M = true ∧ ∀ p ∈ M, chk [] rt 0 %d t p.1 p.2 = false := by' % c]
    if grp:
        o += ['    have h := proot_hi',
              "    simp only [okT, List.all_cons, List.all_nil, Bool.and_true, Bool.and_eq_true, Bool.not_eq_true'] at h",
              '    obtain ⟨%s⟩ := h' % ', '.join('h%d' % t for t in grp)]
    o += ['    interval_cases t']
    for t in range(1, s): o.append('    · ' + bul[t])
    o.append('  exact imp_of_live (L := %d) (Or.inl rfl) root_p (by norm_num) ir (by omega) hS hl hmin (Or.inr hM)' % s)
    return o
def full(L, unit, E, fp, rt3, rt2, rt1, s, wit, stmt, plan=None):
    out, t = common(L, unit, E, fp)
    c = s - 1
    k = idx(out, lambda x: x.startswith('def rt3 : '))
    out[k] = 'def rt3 : List (ℕ × ℕ) := ' + pairs(rt3)
    out[k+1] = 'def rt2 : List (ℕ × ℕ) := ' + pairs(rt2)
    out[k+2] = 'def rt1 : List (ℕ × ℕ) := ' + pairs(rt1)
    a = idx(out, lambda x: x.startswith('theorem root_p'), k) - 2
    b = idx(out, lambda x: x.startswith('  exact imp_of_live (L := 14)'), a)
    assert out[a].startswith('set_option maxRecDepth')
    out[a:b+1] = rootblock(s, plan)
    i = idx(out, lambda x: x.startswith('def f (x : Fin 8 → Bool)'))
    out[i] = 'def f (x : Fin 8 → Bool) : Bool := ' + fexpr(E)
    assert out[i+1].startswith('def EF : ')
    out[i+1] = 'def EF : ℕ := ' + efexpr(E)
    i = idx(out, lambda x: x.startswith('theorem final : '))
    out[i] = 'theorem final : ∀ t : ℕ, PEqualNP.MetaComplexity.HasCircuitSize 8 (fun x : Fin 8 → Bool => %s) t → %d ≤ t := by' % (fexpr(E), c)
    assert out[i+3] == "  have hlt' : t < 13 := by omega"
    out[i+3] = "  have hlt' : t < %d := by omega" % c
    i = idx(out, lambda x: x.startswith('def onWit : '))
    out[i] = 'def onWit : List Gate := [' + ', '.join('⟨.%s, [%d, %d]⟩' % g for g in wit) + ']'
    i = idx(out, lambda x: x.startswith('  rcases hg with rfl'), i)
    out[i] = '  rcases hg with ' + ' | '.join(['rfl'] * s) + ' <;> simp'
    i = idx(out, lambda x: x.startswith('    Circuit.eval ⟨onWit, 21⟩'), i)
    out[i] = out[i].replace('21', str(8 + s - 1))
    i = idx(out, lambda x: x.startswith('theorem onGraphCorrect'), i)
    out[i] = re.sub(r'\[[0-9, ]+\]', elist(E), out[i])
    i = idx(out, lambda x: x.startswith('theorem onFinal'), i)
    out[i+1] = stmt + ' := by'
    j = idx(out, lambda x: x.startswith('  · have hge : 14 ≤ gates.length'), i)
    out[j] = out[j].replace('14', str(s))
    assert '13' in out[j+2] and '13' in out[j+4]
    out[j+2] = out[j+2].replace('13', str(c)); out[j+4] = out[j+4].replace('13', str(c))
    assert out[j+8].startswith('    have hw : onWit.length = 14')
    out[j+8] = out[j+8].replace('14', str(s))
    out[j+9] = out[j+9].replace('21', str(8 + s - 1))
    i = idx(out, lambda x: x.startswith('theorem PEqualNP.Outside.L_meta_' + unit), j)
    tail = out[i+2:]
    out[i+1] = stmt + ' :='
    assert out[i+2].strip() == 'PEqualNP.Outside.L_meta_%s.onFinal' % unit, out[i+1][-40:] + '|' + out[i+2]
    return '\n'.join(out), t
