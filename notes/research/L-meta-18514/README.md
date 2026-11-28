# L-meta-18514 (handed back as other, not proved)

## Statement in words

There is a circuit for Fano-plane incidence (7 points, 7 lines, 21 incident pairs) with at most
27 AND/OR gates, each reading two distinct earlier wires, that is true on the 21 pairs, false on
the 37 maximal independent sets, and in which every proof tree at the input {point 0, line 7}
reads point 0 at least twice and every proof tree reads line 7 at least twice
(`scalarMults` is OR = minimum, AND = sum, over proof trees with leaves in {0, 7}).

If proved, it closes L-meta-1479 through L-meta-17239 and L-meta-11157; the other steps on that
branch (L_meta_11159, L_meta_11463, L_meta_17241) are already on main.

## It is the twin of L-meta-8063

L-meta-8063 (and its ancestors L-meta-4649, L-meta-2348) says no such circuit exists. The two
"re-read" notions agree: a path from the line on which every AND has its other operand true on
the point alone is a proof tree with exactly one line leaf. So at most one of the two units can
be proved, and which one depends on a question nobody has settled here: is the star circuit
(27 = 21 + 7 - 1 gates) the only kind of least circuit for the Fano plane?

## What would make this unit true

- A circuit for Fano incidence with at most 25 gates. Then two more gates give the re-read:
  A = out OR x_q for a point q other than point 0, then B = out AND A. B equals out, and every
  proof tree of B at {0, 7} contains two proof trees of out (x_q has no tree there).
- A 26-gate circuit that already has a wire w, other than the output, true on all 21 pairs and
  false on point 0 alone and on line 7 alone. Then out AND w is one more gate.
- A 27-gate circuit that is not a star circuit and re-reads the pair internally.

## Why no witness was found

- In a star circuit (the only 27-gate circuits known) the pair is read once on each side, and
  there is no spare gate. The natural construction, a 26-gate star circuit for the graph without
  the pair plus one AND of two wires true on the pair plus one OR, has 28 gates.
- The two minimum vertex covers of this graph are "all points" and "all lines", so mixed star
  circuits are larger, not smaller.
- The proved lower bound |E| + tau - 1 on main covers forests and graphs of girth at least 7
  with far-apart hubs. The Fano incidence graph (the Heawood graph) has girth 6, so neither the
  bound nor a counterexample is available.

## To settle it

Either a search for circuits of at most 26 gates for the Heawood graph (a find would also be a
counterexample to "star circuits are optimal on graphs with no 4-cycle"), or the gate-counting
lemma described in the notes for L-meta-8063.
