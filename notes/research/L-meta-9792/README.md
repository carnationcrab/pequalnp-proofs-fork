# L-meta-9792: notes (unit handed back as missing_lemma, not proved)

Statement: no AND/OR circuit of fan-in at most two with at most 53 gates computes the edge
function of a listed graph on 24 vertices with 44 edges. The desk says the truth is not known.

## The graph

- Bipartite: left side 0..12, right side 13..23. Left i is joined to right 13 + ((i + d) mod 13)
  for d in {2, 8, 10, 11}, whenever that right vertex exists (13..23 only). So it is the
  point-line graph of the projective plane of order 3 with two lines removed.
- No 4-cycle. Right vertices all have degree 4; left degrees are 2, 3 or 4.
- Least vertex cover 11 (the right side), largest independent set 13, 24,141 independent sets.
- Best known circuit, 54 gates: for each right vertex v, x_v AND (OR of its 4 neighbours) is
  4 gates, and 10 ORs join the 11 stars. 54 = |E| + tau - 1 with tau the least cover.

## What was tried

1. Small graphs by SAT (`mono.py`, full truth tables, every gate an AND/OR of two earlier
   wires). The least size was |E| + tau - 1 every time: P4 (4), P5 (5), triangle (4), C5 (7),
   double star (6), P6 (7), C6 (8), spider with three legs of length 2 (8). C7 has no circuit
   with 8 gates (formula gives 10; 9 was still running when the unit was handed back).
   So the statement looks true, and a circuit with 53 gates would need a trick that none of
   these graphs has.
2. Star-shaped circuits cannot do better than 54 here: with no 4-cycle two stars share at most
   one leaf, so no OR gate can be shared, and any cover by stars costs |E| + (number of stars) - 1.
3. Proofs of the same statement for smaller graphs are on main: L_meta_9728, 9730, 9732, 9734,
   9772, 9774, 9777 (12 to 14 vertices, bounds 19 to 26), 9781, 9785, 9789, 3516, 720 (10
   vertices). Each is one file of 4,600 to 9,600 lines and 220 to 517 KB, importing only
   PEqualNP.Defs. Their method (read from L_meta_9728):
   - normalise to a list of gates, each reading two different earlier wires, every wire read;
   - then gates = n - 1 + (sum over wires of fan-out - 1), so the bound is a bound on the
     total extra fan-out: at least |E| - (largest independent set);
   - the vertices that appear alone on some wire of fan-out two or more form a vertex cover,
     and each takes one unit of extra fan-out; the rest is a case split on the independent set
     of the other vertices, up to the graph's symmetries (64 cases at 14 vertices, about a
     dozen of them needing several hundred lines each).
   This does not carry over in a session: here the allowed extra fan-out is 30 instead of 12,
   there are 24,141 independent sets instead of a few hundred, and the 14-vertex files are
   already at the 512 KiB limit.

## The lemma that is missing

For a graph with no 4-cycle, every AND/OR circuit of fan-in two for its edge function has at
least |E| + tau - 1 gates. Equivalent form after normalising: the total extra fan-out is at
least |E| minus the size of the largest independent set. A general proof of that (rather than
a case split per graph) would settle this unit and the other open ones of the same family
(L-meta-9743, 9755, 9809, 9822, 9829, 9838 were offered as free at the same time).

A natural split that holds in the best known circuits: at least tau AND gates and at least
|E| - 1 OR gates. The second half is the lemma already noted as missing under L-meta-17583.

## A way to read the bound

After normalising, the circuit drawn as an undirected graph (inputs and gates as nodes, two
arcs into each gate) has cycle rank arcs - nodes + 1 = 2N - (n + N) + 1 = N - n + 1, which is
exactly the total extra fan-out. For a connected graph G the claimed bound N >= |E| + tau - 1
then reads:

    cycle rank of the circuit >= cycle rank of G + tau - 1.

So every independent cycle of G has to show up as a cycle in the circuit, and a tree still
needs tau - 1 (a path on 4 vertices is not read-once). A proof along this line would send each
edge uv of G to a walk in the circuit from x_u to x_v through the first AND gate where the two
meet, and show the induced map on cycle spaces loses nothing when G has no 4-cycle. Not done.
