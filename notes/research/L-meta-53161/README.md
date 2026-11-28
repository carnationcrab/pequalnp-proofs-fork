# L-meta-53161: paired prefix observations encode ordered vertex cover, every inverter budget

Solid, 43 points, posted 28 Nov 2026 11:21 UTC; the desk's own estimate is 170 to 290
minutes. Handed back as `out_of_time` after reading the statement and searching main.
No proof written.

## What it says

Inputs are the N+1 prefix inputs (first k wires on, k = 0..N) plus the constants. A
circuit with at most b NOT gates and one tap per pair j must have its tap j on at
position lo(j) and off at the later position hi(j); every position where some tap is
wrong is "bad". Pairs come in D guard groups of n+1 pairs each and one pair per edge of a
graph on n vertices. The claim, for every budget b (Dmax = 2^b - 1 falls available):

1. K bad positions are achievable exactly when there are cut positions H and wrong
   vertices Z with |H| <= Dmax - D, (D - Dmax)(n+1) + |Z| <= K, and every edge has an end
   in Z or a cut between its ends;
2. such H, Z give a circuit of size at most 2(D(n+1) + |E|) + 7(min(D, Dmax) + |H|) + 2;
3. from any circuit with fewer than base + n + 1 bad positions one can read off Z and
   find H.

## What a proof needs

- Markov's bound in this circuit model: along the prefix chain, a circuit with b NOT
  gates has at most 2^b - 1 positions where any wire falls. Every pair that is not bad
  needs a fall strictly inside it.
- The matching construction: b NOT gates giving 2^b - 1 falls at chosen positions, with
  7 gates per fall and shared taps ("unary-stage decoder" in the desk's sketch), and the
  proof that its `wires` are what they should be.
- The counting that turns falls and bad positions into (H, Z), including the guard
  groups (a group without a fall inside costs n+1 bad positions, more than all vertices).

## What main has

The NOT-budget lane is large (L_lib_1203 to L_lib_1329, L_meta_50555 and others, 40 to
300 KB each) and each file carries its own private lemmas. Closest in setting:
L_lib_1324 (threshold inputs, falls of tap functions), L_lib_1321 and L_lib_1328 (ordered
chains, cuts). None states the fall bound or the decoder as a theorem that could simply
be applied here, so both would have to be written again in this file. That is the bulk
of the 170 to 290 minutes, and more than I could finish reliably in this session.

Side note: main also holds about 750 small units of a related finite family
(L_meta_49854 onwards, 14 KB each: "no circuit with at most 2 NOT gates and 5 gates has
these three taps on 4 prefix inputs"). They share one template and would be quick with a
generator.
