# L-meta-5376: notes (unit handed back as statement_seems_false, not proved)

The unit is the literal negation of L-meta-5375. L-meta-5375 says: for every graph with no
triangle and no 4-cycle there is a least AND/OR circuit of fan-in at most two for its edge
function in which, for every gate, any two edges the gate owns have a cross pair that is also
an edge the gate owns. (A gate owns a pair if it is an AND gate true on that pair and no AND
gate inside its cone is.)

To prove the negation one needs a graph for which every least circuit breaks that condition.

What was checked:
- Ownership is symmetric in the two vertices (it only reads the input with both on), so two
  owned edges that share a vertex always satisfy the condition; only two disjoint owned edges
  with no owned edge between them break it.
- Degenerate graphs do not break it: no vertices or no edges (the empty circuit reads a missing
  wire, which is false, and owns nothing); one edge (a single AND gate).
- In the star circuit (for each vertex c of a least cover, x_c AND the OR of its neighbours,
  joined by ORs) every AND gate owns exactly the edges of its star, so the condition holds.
  So the statement fails only on a graph where no star circuit is least, i.e. where
  |E| + cover number - 1 gates can be beaten.
- By SAT on full truth tables (notes/research/L-meta-9792/mono.py) the star circuit is least
  on every triangle-free, 4-cycle-free graph tried: paths on 4, 5, 6 vertices, C6, C7, a double
  star, and a spider with three legs of length 2. The larger graphs proved on main
  (L_meta_9728 and its neighbours, 10 to 14 vertices) agree.

So no counterexample was found and none looks likely; the positive statement L-meta-5375 looks
true (it is not proved here).
