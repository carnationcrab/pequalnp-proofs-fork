# L-meta-8063 (handed back as missing_lemma, not proved)

## Statement in words

Fano plane, points 0..6 and lines 7..13 as 14 input wires, 21 incidences. Wires carry 60-bit
truth tables over fixed test inputs: 0..20 are the 21 incident pairs (accepted), 21..57 are the
37 maximal independent sets (rejected), 58 is point 0 alone, 59 is line 7 alone.

For every circuit with at most 27 AND/OR gates of fan-in two (two distinct earlier wires, gate 0
is an OR) whose gate x9 has the target table (accept exactly the 21 pairs): there is a path
from line 7 to that gate on which every AND gate has its other operand true on "point 0 alone",
or a path from point 0 to that gate on which every AND gate has its other operand true on
"line 7 alone".

Such a path is the same as the formal derivative of the circuit being 1: d(u or v) = du or dv,
d(u and v) = (du and v(a)) or (u(a) and dv), with a = point 0 alone and d(line 7) = 1 (or the
mirror image). The proved sibling L_meta_8061 is exactly that equivalence. The derivative is 0
only when every path meets an AND gate whose two operands both need the line (both false on
point 0 alone, both true on the pair): a "re-read".

## Where it sits

- 27 = 21 + 7 - 1 is the size of the star circuit, so the claim is: no circuit of optimal size
  re-reads the incidence (point 0, line 7) on both sides.
- It is step 2 of 2 of a cut of L-meta-4649, itself step 2 of 2 of a cut of L-meta-2348. The
  other steps (L_meta_4647, 4 KB; L_meta_8061) are bookkeeping, so this unit is the whole of
  L-meta-2348.
- Three reductions of it are on main (R_meta_8063_1, _2, _65). They split on the type of the
  output gate, on x1 < 50, and on extending a path by one step. None carries the difficulty.
- It is the plane of order 2 case of the open count for pairs read twice on both sides
  (L-meta-2974 in the family of L-meta-4704).

## Why handed back

- The pattern is not contradictory by itself: m = p0 AND l0, then (m OR c) AND (m OR d) with
  c, d false on both single inputs has it. So the proof must count gates: a circuit with this
  pattern needs at least 28. The statement gives no lower bound to start from, and 27 gates on
  14 inputs is far beyond exhaustive search (the kernel search engine used for the 8-vertex
  one-NOT units runs out at about 14 gates).
- Zeroing the 8 variables away from point 0 and line 7 keeps the pattern and leaves a circuit
  for the 5-edge double star, but removes far too few gates to contradict anything.

## The lemma that is missing

A gate count for the Fano plane that charges a re-read incidence: every circuit of this model
computing incidence has at least 27 gates, and one with a pair re-read on both sides has at
least 28. Equivalently, the Fano case of "a junk or repeated AND never saves a gate".
