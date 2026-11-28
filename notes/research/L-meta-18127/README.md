# L-meta-18127: Fano plane, double re-read, from shared gates to a formula (step 2 of 2 of a cut of L-meta-5270)

Solid, 57 points. Handed back as `missing_lemma`. No proof written. Same lane as
L-meta-8063 and L-meta-18514 (see those folders).

## Statement in plain terms

Circuits: at most 27 AND/OR gates, each on two distinct earlier wires, computing the
point-line incidence of the Fano plane on all 2^14 inputs. If such a circuit reads some
gate twice, and reads both input 0 (a point) and input 7 (a line) at least twice, then
there is such a circuit in which every gate is read once (a formula) that still reads
input 0 and input 7 at least twice.

## Why it is not a quick one

- Exhibiting the formula directly does not work with the obvious candidates. A formula
  made of stars needs one star per vertex of a vertex cover of the incidence graph, and
  costs 21 + (number of stars) - 1 gates. Only covers of size 7 fit in 27 gates, and the
  only covers of size 7 are "all points" and "all lines" (a mixed independent set has at
  most 5 vertices). In the first every point is read once, in the second every line is
  read once, so neither reads both input 0 and input 7 twice.
- So either the hypotheses can never hold (that is the content of L-meta-8063, still
  open) or a genuinely different 27-gate formula exists (that is L-meta-18514, also open).
- The checked cuts R_meta_18127_1, _2, _3 split on the first gate, the last gate, and on
  naming the gate that is read twice; each leaves the same claim.
