# L-meta-20579: notes (unit handed back as out_of_time, not proved)

Statement: some AND/OR/NOT circuit of fan-in two with at most 170 gates represents a fixed
32 by 32 graph on the one-row, one-column promise. Search unit, range 5 of 65.

Result: no circuit with at most 170 gates found. Best found: 178 gates (`best178.codes`,
AND/OR only, checked on all 1,024 promise inputs by `verify.py` and by a plain pointwise replay).
The 180-gate circuit on main (L-meta-20578) was the starting point.

## What the graph is

On the promise every wire is a 32 by 32 0/1 matrix: an input is a full row or a full column,
AND and OR act cell by cell, NOT complements.

The 180-gate circuit is OR_i (P_i AND Q_i), 16 terms, where P_i and Q_i are ORs of about
4 row variables and 4 column variables each. One term covers two rectangles:
rows(P) x cols(Q) and rows(Q) x cols(P). 16 terms x 32 cells with random overlap gives
about 408 cells; the graph has 411. So the graph looks planted: a union of 16 random terms
of that shape, and the 180-gate circuit is that plant plus greedy sharing of OR gates.

Cost of this shape: (number of variable occurrences in the 32 ORs) - 1 - (gates saved by sharing).
Plant: 250 - 1 - 69 = 180.

## What was tried

- `sa.cpp` (with `greedy2.h`, `greedy3.h`): simulated annealing over covers by such terms.
  A move adds or removes one variable in one OR; the cost is the gate count after a greedy
  sharing of OR gates (most common pair first), plus a penalty for uncovered cells.
  Args: seed, seconds, init file (or `greedy`, or `-`), output file, T0, T1, period, penalty,
  slots, complement flag, init parameter, mode (1 = count occurrences only).
  - From `init180.txt` (the plant): one run reached 178 in 3 minutes; three 25-minute runs and
    four 4-minute runs with a deterministic cost stayed at 180 to 181.
  - From a greedy start: 186 to 204 after 7 minutes.
  - Occurrences only (mode 1): minimum about 240 (the plant has 250), but those covers share
    far less (about 38 gates saved), so they cost 198 to 208 gates.
  - On the complement graph (one NOT at the end): much worse (294 against 210, same budget).
- `orc.cpp`: the sharing step alone on a fixed family. 3 million randomized greedy runs never
  went below 149 OR gates for the plant (147 for the 178 family), with or without noise in the
  choice. The sharing step has no visible slack.
- `rects.py`: no planted pure rectangles. Largest all-ones rectangle has 36 cells; a greedy
  cover by maximal rectangles needs 38 of them.
- `pairilp.py`: CP-SAT model of pair-level sharing; not solved to optimality in 60 s, no use.
- Ideas checked on paper and dropped: NOT of an OR (a rectangle with two large sides; the graph
  has none), a term AND NOT a term, threshold-2 of several ORs (needs ORs that are pairwise
  compatible; a random plant has none beyond its own pairs), intersections of row sets.

## Reading

Inside the shape OR of (OR AND OR) the floor looks like 177 to 178. Reaching 170 needs a
different kind of circuit, and none was found here. The NOT signature of range 5 was not used:
every circuit found is monotone, so it would fall in range 64.

Build: `g++ -O2 -march=native -o sa sa.cpp`, then e.g. `./sa 11 170 init180.txt out.txt 0.5 0.1 3e6`,
then `python3 verify.py out.txt`.

## Second lease, 28 Nov 2026 (range 20, "NOT output mask 14", verification phase)

Two more 20-minute annealing runs started from the 178-gate cover (`terms178.txt`) ended
at 179 and 180: no improvement. No new kind of circuit was found either. Ideas gone
through on paper this time, none of which pays for a planted graph of this density (40%
ones, largest all-ones rectangle 36 cells):

- NOT as a free complement of a pure row set or pure column set (true on the promise):
  only helps for sets of more than 16 rows, and the plant's sets have about 4.
- Row sets as intersections (AND) of larger shared sets: the larger sets cost more than
  they save.
- Covering a superset with bigger rectangles and cutting the wrong cells out with one
  NOT of a union of all-zero rectangles: both sides cost about half a gate per cell, so
  the corrections eat the gain.
- Merging terms that share one side, and products of three crosses: the plant has no such
  coincidences.

Handed back as `out_of_time` again. The honest reading is unchanged: 177 to 178 looks
like the floor for covers of this shape, and 170 needs an idea I do not have.
