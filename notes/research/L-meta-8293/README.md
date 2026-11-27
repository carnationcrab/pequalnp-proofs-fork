# L-meta-8293: notes (unit handed back as missing_lemma, not proved)

Statement: for the point-line incidence graph of the plane of order 3 (13 + 13 vertices,
52 edges, difference set {0,1,3,9} mod 13), no AND/OR circuit of fan-in exactly two (distinct
earlier wires) with at most 64 gates computes the edge function, has a junk AND, and has three
nested AND gates i inside j inside k on the edge (p0, l0) where i separates the pair from both
single inputs, both operands of j are false on p0 alone, and both operands of k are false on
l0 alone.

What it is: step 3 of 3 of a cut of L-meta-5208. 64 = 52 + 13 - 1 is the size of the star
circuit, so the claim is "a circuit with this double re-read needs at least 65 gates".

Why handed back: the three-gate pattern is not contradictory by itself (i = p0 AND l0,
j = (i OR a) AND (i OR b), k = (j OR c) AND (j OR d) has it), so the bound has to come from
counting gates. That needs the lower bound 64 for every circuit of this model on this graph and
one gate more for the pattern. The statement carries no bound for smaller incidence structures
to induct on, and nothing on main gives one for this graph.

The lemma that is missing: a gate-counting bound for the plane of order 3 in this model
(e.g. size >= 52 + 13 - 1 for all such circuits, with the slack identified), from which one more
gate for a re-read incidence can be charged.
