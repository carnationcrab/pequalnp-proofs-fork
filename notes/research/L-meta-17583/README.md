# L-meta-17583: notes (unit handed back as missing_lemma, not proved)

Statement: for v = 0, 1, 2, 3 the edge function of G11 with x_v = 0 (10 live vertices, 14 edges)
is not the AND of wires of any circuit with at most 12 gates, where a gate is
(AND of earlier wires) OR (AND of earlier wires), ANDs of any fan-in. In words: with free ANDs,
G11 - v needs at least 13 = |E| - 1 OR gates.

Why handed back: the statement ranges over all gate lists, so it needs an argument, not a
computation the kernel can run, and the argument is not on main: a lower bound |E| - 1 on the
number of OR gates (free ANDs) for the edge function of a graph with no 4-cycle. The same thing
in dual form: the vertex-cover function AND over edges of (x_a OR x_b) needs |E| - 1 binary ANDs
when ORs are free.

What was looked at:
- On inputs with at most two ones a wire is a set of loops and pairs; AND is intersection,
  OR is union, an input x_a is "loop a and every pair at a". A product of two ORs of singletons is
  a complete bipartite graph, so with no 4-cycle the only cheap products are stars; the open part
  is ruling out wires that are too large and are cut down later by intersection.
- Per-wire measures fail (an AND of two wires can double them), and the linear span of the
  indicator functions does not grow with a union (1_g = 1_A + 1_B - 1_{A and B}), so neither gives
  the count.
- `orc.py`: SAT search for such a circuit on a set of inputs. `small.py`: on the triangle, C5,
  C6, C7, the bowtie, a triangle with three pendant edges, and two triangles joined by an edge,
  the least number of gates is exactly |E| - 1 (full truth tables). So the claim looks true.
  For G11 - 0 on the inputs with at most two ones: no circuit with 5 gates (4 s); 6 gates did not
  finish in 90 s, so 12 is out of reach this way.

The lemma that is missing: for a graph with no 4-cycle, every circuit of this kind for its edge
function has at least |E| - 1 gates (or the same for the four graphs G11 - v by a route that
restricts one vertex at a time and removes as many gates as edges).
