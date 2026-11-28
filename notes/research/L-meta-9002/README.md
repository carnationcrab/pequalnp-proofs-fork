# L-meta-9002: planes of order q, the middle case of the Nq/100 bound (step 2 of 2 of a cut of L-meta-3310)

Solid, 79 points. Handed back as `missing_lemma` after reading it and what main has.
No proof written.

## Statement in plain terms

Projective plane of order q >= 200, N = q^2 + q + 1 points and lines. An AND/OR circuit
of fan-in two is true on every incident (point, line) pair and false on every input with
at most q lines on and no incident pair on. If its number of OR gates is at least
2q^2 + 1 and still below Nq/100 - (q+1)/2, then it has at least Nq/100 gates in all.
So in this window the AND gates have to make up the difference: about q^3/100 minus the
number of OR gates.

## What main has

- L_meta_9000, the sibling step: with soundness for one line on, q <= 2 * (AND gates) + 1.
  That is a bound of order q, far from the order q^3 needed here.
- R_meta_9002_2, _3, _64: checked cuts of this unit. Each splits off something easy (two
  lines meet in at most one point; q below or above 300) and leaves the same bound as the
  other hypothesis. None of the hard hypotheses is proved on main.

## Why the obvious argument does not close it

Every incident pair (p, l) is first produced at some AND gate whose one side is already
true on p alone and whose other side is true on l alone. If such a gate could only serve
incident pairs, its pairs would form two stars (two points share one line), at most
2(q+1) pairs per gate, and N(q+1) pairs would need about N/2 AND gates. But a gate may
well be true on non-incident pairs as long as something above it masks them, and the
soundness hypothesis only speaks about the output. Turning that into a count of AND plus
OR gates is exactly the open step, and N/2 would still be short of Nq/100 for large q.

## Verdict

This is the main case of the lane's target, not a glue step. No proof idea here beyond
the star count above.
