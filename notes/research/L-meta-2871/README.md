# L-meta-2871: notes (unit handed back as statement_seems_false, not proved)

The unit is the literal negation of L-meta-2870. L-meta-2870 says: for a projective plane of
order q > 100 (N = q^2 + q + 1 points and lines), every AND/OR circuit of fan-in exactly two
on the 2N inputs that is true on every incident point-line pair and false on every input with
no incident pair and at most q lines on, and whose number of "one-sided" AND gates (all inputs
depending on the lines, or all on the points) is at least 1 and below Nq/100, has at least
Nq/100 gates.

To prove the negation one needs a counterexample: an actual plane of order q > 100, and a
circuit with fewer than Nq/100 gates that is correct in the sense above.

What was checked:
- No loophole in the hypotheses. With N = q^2 + q + 1, "every line has q + 1 points" and "two
  points lie on exactly one line" force a real projective plane. The circuit must be exactly
  the incidence function on every input with at most q lines on, in particular on every input
  with one line on, where it is the OR of that line's q + 1 points.
- The plain circuit (for each line, x_l AND the OR of its points) has about N(q + 2) gates, a
  factor 100 too many. (OR of all points) AND (OR of all lines) is small enough for q >= 200
  but is not sound. Coordinate tricks (one-hot slope and intercept) create phantom lines as
  soon as two lines are on, so they are not sound either, and done soundly they cost about q^3,
  which is Nq again.
- Two lines share one point, so no OR of two or more points can serve two lines; the bound
  Nq/100 is the kind of bound expected for such a family of sums.

So no counterexample was found and none looks likely; the positive statement L-meta-2870 looks
true (it is not proved here).
