# L-meta-33505 (handed back, not proved)

Same family as L-meta-34244: one NOT gate saves nothing on the 8-vertex graph with edges
0-3 0-4 1-4 0-5 1-5 2-5 0-6 2-6 3-6 4-6 0-7 1-7 3-7 4-7 5-7.

## Established (merged engine, Lean kernel)

- Bound tables in `rt.json`. For vertices 3 and 4 the table says 12 because the query for 13
  was stopped at the memory cap, so those two may be one too low.
- No circuit of size 13 exists at all, with any number of NOT gates (every NOT count checked,
  about 2 s each). So every circuit for this graph has at least 14 gates.
- A 15-gate monotone circuit exists (`wit.json`); none of the shape OR of (sum AND sum) has 14.

## Missing

No 14-gate circuit with a NOT. Measured in 24 hash chunks, each stopped at 7.5 GB:

| search at size 14 | CPU seen | chunks stopped |
|---|---|---|
| three NOTs | 109 s, finished | 0 |
| two NOTs | over 409 s | 6 of 24 |
| one NOT | over 600 s | 16 of 24 |
| no NOT (is the monotone optimum 14?) | over 609 s, none found | 22 of 24 |

Too slow for the checker (20 minutes, about 6.5 GB). The unit is not open to reductions.
Released as `out_of_time`.
