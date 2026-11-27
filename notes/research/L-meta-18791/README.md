# L-meta-18791: notes (range 8 of 9 searched, empty)

Statement: some 10-gate AND/OR/NOT circuit of fan-in at most two computes the 7-cycle function,
lists x_0 in exactly one gate, that gate is OR(x_0, h) and is read by a later AND, and h is true at
some input with x_0 = x_1 = x_6 = 0.

Range 8 (verification phase): the OR is gate 8, so the AND is gate 9.

Result: range 8 holds no witness. Program: `range8.py`, sha256
`19a17f469d53f829fd8886fd62bc9e74b5a574c696eb5bd448becc40cfeb645a`.

How the range was searched:
- The output must be gate 9 and gate 9 = AND(gate 8, w), so f = (x_0 OR h) AND w with h, w wires of
  gates 0..7 or inputs x_1..x_6, none depending on x_0.
- x_0 = 1 gives w = x_1 OR x_6 OR P; x_0 = 0 gives h AND w = P, with
  P = x1x2 OR x2x3 OR x3x4 OR x4x5 OR x5x6. So h = 1 on P, h = 0 where P = 0 and (x_1 or x_6),
  free elsewhere. The clause "h true with x_0 = x_1 = x_6 = 0" then holds by itself (x_2 = x_3 = 1).
- Degenerate gates (no input, one input, repeated input, a wire that does not exist yet, the unused
  input of a NOT) are folded away: gates 0..7 become at most 8 proper gates over x_1..x_6.
- For N = 1..8 a SAT solver (CaDiCaL 1.5.3 through PySAT) is asked for N proper gates with gate wires
  h and w as above, every gate read later or equal to h or w. All eight answers: no circuit
  (N = 8 takes about 30 s on one core).

Check of the program (`sanity.py`): for N = 9 the same encoder finds a circuit, and plain
evaluation confirms it: w and h are right and (x_0 OR h) AND w is the 7-cycle function on all 128
inputs. So this shape needs 11 gates when the OR is the second-to-last gate.

Not checked here: the other eight ranges, and the solver's answer itself (no proof log was kept).
