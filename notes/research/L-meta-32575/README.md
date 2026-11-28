# L-meta-32575: signed tests on optimal equality circuits as one weighted matching polynomial

Hard unit, 474 points, reductions closed. Taken, studied, handed back without a proof.
Nothing below is checked by Lean except where a merged file is named.

## What the statement asks, in plain terms

`fits f` = f is computed by an AND/OR circuit (at most two inputs per gate) with at most
2n-1 gates that is the equality function on one-hot inputs, and f passes the tests:
`f(1_R, 0) = true` for every positive set R (at most 3 elements, every index in at most
two triples) and `f(1_A, 1_B) = false` for every negative pair (A, B).

The merged proof L_meta_32576 already shows (first 2,100 lines, lemma family `matchFn`)
that the circuit part means: f = f_M for a matching M of the complete graph on n
vertices, where f_M(x, y) is true when x and y share an index or some edge of M lies
inside x or inside y. `size f` is the number of edges of M. Brute force agrees for the two
smallest cases (`brute.py`): n = 2 gives 2 functions, sizes 0 and 1; n = 3 gives 4
functions, one of size 0 and three of size 1.

So `hist s` counts matchings M with s edges such that every positive set contains an edge
of M, and no negative pair has a common index or contains an edge of M on either side.

The unit asks for three things at once:

1. `hist s = mult * (matchings with s - shift edges of a graph on k <= n vertices, counted
   with vertex weight a_i for every unmatched vertex and edge weight w_ij)`, with
   `1 <= a_i <= n`, `w_ij <= 5 a_i a_j`, `shift <= n/2`.
2. A polynomial-time Turing machine (`Turing.TM2ComputableInPolyTime`, finite alphabets)
   that writes k, shift, mult, a and w from the encoded tests.
3. A second polynomial-time machine that writes the parity of `hist s` for all s.

Worked example of 1 (by hand): n = 5 and one positive triple {0,1,2}. An edge inside the
triple is forced, three ways, leaving one triple vertex free. `hist = [0, 3, 9]`. This is
shift = 1, mult = 1, k = 3 (the triple as one vertex with a = 3, and vertices 3 and 4
with a = 1), w(triple, 3) = w(triple, 4) = 3, w(3, 4) = 1.

## What main already has, and why it is not enough

| piece | where | state |
|---|---|---|
| fits f is exactly f_M for a matching M | L_meta_32576, lines 1 to 2200 | proved, but every lemma is `private` |
| reduction of the triple constraints to a matching polynomial | L_meta_32576 `reduce_ZPoly` and its four step lemmas, lines 2700 to 4800 | proved only as "there exist real weights"; no formula for the graph, no bounds, nothing a machine could write |
| parity of the counts as a determinant over GF(2)[X] | L_meta_32064 (pair tests only, no weights, no triples) | proved, `private`, and only as an identity, not as a machine |
| polynomial-time machines from a small expression language | L_meta_33604, lines 1 to 3700 | proved, `private`; the language has map and any but no loop with state |

Missing, as far as I could find on main:

- a constructive version of `reduce_ZPoly`: the graph (k, shift, mult, a, w) given by an
  explicit procedure on the triple structure (trees and one-cycle components of triples,
  twin triples sharing two indices, forced pairs, forbidden edges from the negative tests),
  with the bounds `a_i <= n` and `w_ij <= 5 a_i a_j`;
- the weighted determinant identity mod 2 for that graph;
- a machine for a determinant over GF(2)[X] (needs a loop; the expression language in
  L_meta_33604 has none) and a machine for the graph writer, each with its proof.

Size. The two neighbours are 320 KB and 334 KB, and the limit for one file is 512 KiB.
Since their lemmas are private, a proof of this unit has to carry its own copy of the
classification (about 110 KB), the machine layer (about 165 KB), and then the three new
parts. I do not see this fitting one file without a much tighter rewrite, and the unit
does not take cuts.

## Verdict

Not attempted beyond this study: no part of the proof was written. Handed back as
`missing_lemma`. The natural smaller units would be the constructive reduction (item 1
alone, no machines) and a polynomial-time determinant over GF(2)[X].
