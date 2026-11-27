# L-meta-27501: notes (unit handed back as out_of_time, not proved)

Statement: no normal-form circuit (NOT of one earlier wire, AND/OR of two earlier wires a < b,
output the last gate, every other gate read later, no gate constant or equal to an earlier wire)
with at most 12 gates computes the 3 by 3 perfect matching function and opens with
gate 0 = NOT x_0, gate 1 = OR(x_1, x_4). Twin: L-meta-27500 (such a circuit exists).

Result: not settled.
- `pm3.py N`: SAT search (CaDiCaL through PySAT, all 512 inputs) for exactly N gates with that
  opening, output last, every other gate read later. The "not constant, not equal to an earlier
  wire" clause is left out, which only widens the search.
  - N = 9: no circuit (26 s). N = 10: no circuit (405 s).
  - N = 11 and N = 12: no answer in 25 minutes each.
- `pm3.py 12 nopre` (no opening fixed): no answer in 25 minutes.

Why handed back: if the cell is empty, the statement is true, but a solver's "no" is not a proof
the kernel can replay inside the limits, and I have no argument by hand for circuits with a NOT
gate. If a circuit exists at 11 or 12 gates it proves the twin instead; none was found.

For scale: the plain formula x0(x4x8 + x5x7) + x1(x3x8 + x5x6) + x2(x3x7 + x4x6) has 14 gates.
