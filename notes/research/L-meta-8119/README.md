# L-meta-8119: notes (unit handed back as missing_lemma, not proved)

Statement (point-line graph of the projective plane of order 4: 21 + 21 vertices, 105 edges,
difference set {0, 5, 7, 17, 20} mod 21): let C be an AND/OR circuit of fan-in at most two that
is true on every edge and false on every maximal independent set (so it computes the edge
function), of least size among such circuits, with at most 124 gates, in which no AND gate is
true on a single vertex. Then no AND gate of C is true on the set
S = {0, 1, 2, 6, 8, 18, 24, 31, 33, 37}.

What it is: step 4 of 4 of a cut of L-meta-4328 (toward: no circuit with at most 124 gates;
124 = 105 + 21 - 2, one below the star circuit). The siblings:
- L_meta_8113 (proved, 182 KB): every such circuit with at most 124 gates can be replaced by
  one no larger that has an AND gate true on S. Its proof shows a least circuit below 125 gates
  has a junk AND (an AND true somewhere the edge function is false), takes the first one, which
  is true on some non-adjacent pair, and moves that pair into S by a symmetry of the plane.
  S is independent (6 points, 4 lines missing all of them) and holds a pair of every kind.
- L_meta_8115 (proved, 17 KB): an AND gate true on the all-false input gives a smaller circuit.
- L-meta-8117 (open): the case of an AND gate true on a single vertex.
- this unit: everything else.

So this unit is the whole junk case of the 125-gate bound: a least circuit with a junk AND
(none true on a single vertex) has at least 125 gates. The two reductions of it on main
(R_meta_8119_1, _65) only normalise the circuit (gates read earlier wires, output is the last
gate) or split a case.

Why handed back: nothing in the hypotheses is contradictory without counting gates, and the
count needed is the open one for this whole family ("a junk AND never saves a gate" on a graph
with no 4-cycle). On the 11-vertex graph the junk cases proved so far take 400 to 500 KB each
for a single sub-case (L_meta_5228, L_meta_17253); here the graph has 42 vertices.

The lemma that is missing: in a least AND/OR circuit of fan-in two for the edge function of a
graph with no 4-cycle, a junk AND gate costs at least as many gates as it saves; equivalently
size >= |E| + cover number - 1 also for circuits with junk ANDs.
