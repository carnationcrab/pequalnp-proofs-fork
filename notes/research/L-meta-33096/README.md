# L-meta-33096 (handed back, not proved)

Same family as L-meta-34244 and L-meta-33505: one NOT gate saves nothing on the 8-vertex graph
with edges 0-3 0-4 1-4 1-5 3-5 0-6 1-6 2-6 3-6 0-7 2-7 3-7 4-7 5-7.

- Bound tables in `rt.json` (vertices 2 and 6 were stopped at the memory cap, so they may be one
  too low). Best single-vertex bound is 12.
- A 15-gate monotone circuit exists (`wit.json`); none of the shape OR of (sum AND sum) has 14.
- Root searches run as one kernel check each, stopped at 6.5 GB: size 13 with one or more NOTs
  all finish with nothing found (1.5 to 14 s); size 13 without NOT, and size 14 with one, two
  or three NOTs, were all stopped after about 20 s.

Third unit in a row of this family with a 15-gate witness and a root search far past the
checker's 20 minutes. Released as `out_of_time`. The generator and the measurements for the
other two are in `notes/tools/onenot8/` and `notes/research/L-meta-34244/`.
