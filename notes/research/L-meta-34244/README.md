# L-meta-34244 (handed back, not proved)

Statement: on the 8-vertex graph with edges 0-3 0-4 1-4 1-5 2-5 3-5 0-6 1-6 2-6 3-6 4-6 0-7 1-7
2-7 4-7 5-7, a fan-in-2 circuit with at most one NOT gate is never smaller than the best
AND/OR circuit.

## What was established (by the merged search engine, run in Lean's kernel)

- Bound tables for every deletion of 3, 2 and 1 vertices are in `rt.json`. Deleting vertex 2
  leaves a function that needs 13 gates, so the full function needs at least 13.
- No circuit of size 13 with one or more NOT gates exists (each NOT count checked, about 1.4 s
  each).
- A 15-gate monotone circuit exists (`wit.json`): four products of sums, eight OR gates for the
  sums. No circuit of that shape has 14 gates (SAT, complete for the shape).

## What is missing

The proof needs: no 13-gate monotone circuit, and no 14-gate circuit with a NOT. Measured cost
of those searches in the kernel, split into 24 hash chunks, each stopped at 7.5 GB:

| search | CPU seen before stops | chunks stopped |
|---|---|---|
| size 14, three NOTs | 43 s, 9 GB, finished | 0 |
| size 14, two NOTs | over 309 s | 4 of 24 |
| size 14, one NOT | over 413 s | 12 of 24 |
| size 14, no NOT (is there a 14-gate monotone circuit?) | over 432 s, none found | 15 of 24 |

So the file would need well over 20 minutes, which is the upstream checker's limit. Using the
unit's "at most one NOT" hypothesis (the template ignores it and proves the claim for any
number of NOTs) would drop the two- and three-NOT searches, but the one-NOT search alone is
already too slow. An extra table for 4-vertex deletions did not speed anything up.

## If someone picks this up

- The open question is whether the monotone optimum is 14 or 15. A 14-gate monotone circuit of
  an irregular shape would make the proof cheap (everything at size 13 with a NOT is already
  excluded in seconds).
- Otherwise the engine needs a stronger pruning rule for this graph, or the search has to be
  spread over several files.
- The generator is in `notes/tools/onenot8/`.

Released as `out_of_time`.
