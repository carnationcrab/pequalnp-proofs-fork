# L-meta-4147: plane of order 3, the open core (step 2 of 2 of a cut of L-meta-2063)

Solid, 62 points. Handed back as `missing_lemma` after a map of what main has. No proof
written.

## Statement in plain terms

Circuits here are AND/OR, fan-in two, on 26 inputs (13 points, 13 lines of the
projective plane of order 3, Singer lines {0,1,3,9}+w), reading every gate back, true on
every incident (point, line) pair and false on every quadrangle row (4 points in general
position together with the lines missing all four).

Call an AND gate *inner* when it lies in the cone of another AND gate. The unit says: if
the circuit has an inner AND gate, and every inner AND gate (a) is true on some quadrangle
row and (b) switching it off makes the circuit wrong on at least two incident pairs, then
the circuit has at least 64 gates.

## Where it sits

Proved on main:

| unit | says |
|---|---|
| L_meta_4145 | any valid circuit under 64 gates can be normalised (no larger) into one with the properties (a) and (b) above: the sibling step |
| L_meta_5158 | valid and no nested AND pair: at least 64 gates |
| L_meta_5162 | valid, of least size, exactly one nested AND pair: at least 64 gates |
| L_meta_5160 | if some inner AND gate is false on every quadrangle row, there is a valid circuit that is smaller, or as large with fewer nested AND pairs |
| L_meta_17597 | valid with line degree 1 on the line inputs: at least 64 gates |

So this unit is exactly the case nobody has closed: two or more nested AND pairs where
every inner gate is really used. With L_meta_4145 it would give the full bound of 64 for
this plane.

Checked cuts of this unit on main: R_meta_4147_1 (four cases by the shape of the set of
incident pairs an inner gate owns: one point, one line, crossed, uncrossed), R_meta_4147_2
and _65 (first gate AND or not), R_meta_4147_3 (last gate AND or not), R_meta_4147_234
(relabelling lemma plus "some inner gate is true on the quadrangle {0,1,2,5}", cut
further in R_meta_7792_*). I searched main for a proof of any of their pieces and found
none; every piece still ends in "at least 64 gates" for an open family of circuits.

## Verdict

No glue proof is possible from what is on main, and I have no new argument for the
general case. A real attempt would start from R_meta_4147_1: the "one point" and "one
line" cases look like the natural next targets, since L_meta_5162 already handles one
nested pair by a star argument.
