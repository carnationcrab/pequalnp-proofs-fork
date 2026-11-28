# L-meta-18615: plane of order 3, two wires that split the quadrangles (step 2 of 2 of a cut of L-meta-6210)

Solid, 54 points. Handed back as `missing_lemma` after reading it and what main has.
No proof written.

## Statement in plain terms

One AND/OR gate list of fan-in two on the 26 inputs of the plane of order 3, and two of
its wires, the later one x2 and the earlier one x3. Both wires are true on every incident
(point, line) pair. Every quadrangle row is rejected by at least one of them, each
rejects a quadrangle row the other accepts, and x2 is true on at most 12 non-incident
pairs. Then the list has at least 63 gates. (With one more AND of the two wires this is
the 64-gate bound for circuits whose last gate is such an AND.)

## What main has

Checked cuts R_meta_18615_1, _2 and _65. Each splits on something that does not carry
the difficulty (which wire is larger than a threshold, whether x2 has zero false
positives, whether x2 < 50) and both halves end in the same "at least 63 gates". None of
those halves is proved on main. The merged 64-gate results for this plane (L_meta_5158,
5162, 17597, 1751; see `notes/research/L-meta-4147/`) all assume a circuit that rejects
every quadrangle row, which neither wire does here, so they do not apply to x2 or x3.

## Verdict

Same open core as L-meta-4147, seen from the top gate. No proof idea here.

Third unit of this lane handed to me today (with L-meta-4147 and the order-q unit
L-meta-9002). The solid units the desk has left for this account are mostly such open
cores; the families with a ready generator now need 16-gate or 13-gate witnesses that
the copied engines do not cover.
