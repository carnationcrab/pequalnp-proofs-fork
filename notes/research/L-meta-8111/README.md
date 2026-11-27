# L-meta-8111: notes (unit handed back as missing_lemma, not proved)

Statement: G has every degree 0 or 3 and no cycle shorter than 7, z has degree 3,
H = G minus the edges at z, every cover of H has at least k vertices. C is a least fan-in-two
AND/OR/NOT circuit for the edge function of H. Every non-isolated vertex is read by at least 2
gates, some vertex of H-degree 3 is read by exactly 2 gates, and whenever a vertex of H-degree 3
is read by exactly 2 gates both are OR gates. Then |E(H)| + k <= size(C) + 1.

What it is: step 3 of 3 of a cut of L-meta-2638 (via the hTwo case of R_meta_2638_3). The
conclusion is the full lower bound |E(H)| + tau(H) - 1 for circuits with NOT gates. The statement
carries no induction hypothesis, and the reader conditions hold for C only, so they are lost
after any substitution.

Why handed back:
- Gate elimination at the special vertex u gives too little. Setting x_u = 0 removes its two OR
  readers, so size(H - u) <= size(H) - 2, while the bound drops by 3 or 4 (three edges, and
  possibly one cover vertex). Setting x_u = 1 leaves OR of the three neighbours OR the edge
  function of H - u, which is not of the same family.
- The reader conditions do not look contradictory by a short argument. In a star circuit a
  degree-3 vertex with exactly 2 readers has an AND reader (it is a centre and a leaf of one other
  star), so "both readers are OR" is the case that optimal star circuits avoid; showing that no
  least circuit has it, for circuits with NOT, is the missing argument.

The lemma that is missing: either "a least circuit for such an H has no degree-3 vertex read by
exactly two OR gates", or a lower bound for the restriction x_u = 1 strong enough to pay for the
difference.
