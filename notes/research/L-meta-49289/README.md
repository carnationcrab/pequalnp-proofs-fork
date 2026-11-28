# L-meta-49289: six-input table 4008241320 * 2^32 + 3903367296

Family "each AND/OR/NOT circuit has an AND/OR one no larger" (tools: `notes/tools/mono6/`).
43 points. Handed back as `out_of_time`: everything is in place except the witness.

Minimal true points: 012, 013, 023, 014, 024, 015, 025, 1234, 1235, 1245, 0345, 1345.
Useful form: f = g AND (x0 OR x1 T3(x2,x3,x4,x5)) with g the threshold
2x1 + 2x2 + x3 + x4 + x5 >= 3.

Established with the kernel search (bound tables in `rt.json`):

- no circuit with 11 gates or fewer, any number of NOT gates;
- no circuit with 12 gates and one or more NOT gates (4 pieces, about 1 minute);
- no AND/OR circuit with 12 gates (all 212 hash values scanned, 121 s).

So the proof needs a 13-gate AND/OR witness and nothing else; the root checks fit in
about 2.5 minutes. The witness was not found:

- editing merged siblings' witnesses: 7,068 starts (every 12- and 13-gate sibling, three
  relabellings each), all circuits within two gate changes: none;
- SAT, at most 3 changed gates from each of the 400 closest siblings: none; at most 4
  changed gates: 700 of 1,700 starts done, none;
- kernel search with the input-level gates of the 49 closest siblings fixed: none;
- plain SAT at 13 gates, 35 minutes on two solvers: no answer.

Either the 13-gate circuits of this table look unlike its neighbours', or its AND/OR
size is 14 and the proof would need the size-13 searches with NOT gates, which do not fit
(one hash value of a size-13 search is over 7 GB).
