# L-meta-4704 (handed back, not proved)

Desk label: warmup prove, 18 points. In practice it is the open core of the
"Rung 0 target" (planes of order q need Nq/100 gates).

## Statement, in words

Plane of order q >= 200 (N = q^2+q+1 points and lines). C is an AND/OR circuit,
fan-in exactly two, that

- accepts every input {p, l} with p on l,
- rejects every false input (no point of X on a line of Y) with at most q lines on,
- is NOT read-2,
- is least among circuits computing the same function on all inputs.

Claim: N*q <= 100 * size(C).

It is step 2 of 2 of R_meta_3682_318 (step 1 is the read-2 case). It is
L-meta-3682 plus the minimality hypothesis.

## What main already has

- R_meta_3682_44: every accepted incident pair is line-single, point-single, or
  read twice on both sides.
  - line-single pairs <= 10*size: L_meta_2970, proved (needs soundness for one line only).
  - point-single pairs <= 10*size: L_meta_2972, proved (needs soundness for <= q lines).
  - double pairs <= 24*size: L-meta-2974, OPEN. Three reductions
    (R_meta_2974_1, _217, _319) split it further; none closes it.
- R_meta_4704_1 and R_meta_4704_461 reduce this unit directly; both leave the
  counting undone.

So this unit follows from: "accepted incident pairs read at least twice on both
sides number at most 80*size", where minimality may be used. (20*size from the
two proved lemmas, and N(q+1) <= 100*size is enough.) The two proved lemmas
live in Outside/, which this unit may not import; a proof here would have to
carry copies (46 KB + 52 KB, fits under 512 KiB).

## Why the single-side lemmas are provable and the double one is not (yet)

Restrict to the input {p, l}. Each wire gets the set of (i, j) = (number of
p-leaves, number of l-leaves) over its proof trees; OR is union, AND is
Minkowski sum. Line-single = some (i, 1) at the output.

- If l is read once, the proof tree is a path from y_l to the output, and every
  AND on it has a side input true on p alone. Soundness against all point sets
  then forces the point-only part of those side inputs to sit below the line
  sum OR_{p in l} x_p. No junk survives, and the classical Boolean-sum count applies.
- For a double pair both sides are built by intersections, and the gate where
  the two sides first meet can be true on many non-incident pairs that are
  filtered out later. That is the "junk AND" problem again.

## Things tried

1. First mixing gate. For each incident pair there is an AND gate u AND w on an
   accepting tree with u true on p alone and w true on l alone. Counting these
   gates alone cannot work: (OR of the points on q concurrent lines) AND
   (OR of all lines) is one gate that is the mixing gate of about q^3 pairs,
   built from about 2N gates.
2. Approximation method with 1-DNF / clause approximators, capping an OR to
   "true" once its point set cannot be covered by q lines. No negative test
   (maximal false input with <= q lines) ever errs, so every incident pair errs
   at an AND gate. But that is the mixing-gate statement again, with the same
   junk example. With 2-DNF approximators nothing errs at all, so nothing is counted.
3. Looked for a cheap circuit. None found for <= q lines. The line side cannot
   be compressed: a code for line sets that still lets a point decide "some line
   of Y passes through me" for |Y| <= q is q-cover-free, so its length is at
   least about q^2/2.

## One observation worth keeping (sketch, not machine-checked)

Soundness for a single line is NOT enough for the Nq/100 bound when q is a
large prime. With exactly one line on, OR gates over the y's give the binary
code of the line on dual rails (each bit and its complement) in O(N log q)
gates. For a fixed point p, "p.l = 0 mod q" is a function of those 3 log q bits
with a dual-rail AND/OR circuit of polylog(q) gates. OR over p of
x_p AND [p.l = 0] accepts every incident pair, rejects every false input with
at most one line on, and has N*polylog(q) gates. Every pair is point-single in
it. So:

- any proof of this unit, and of L-meta-2974, must use false inputs with at
  least two lines on;
- the "<= q lines" in L_meta_2972 cannot be weakened to "<= 1 line".

## Reason for release

missing_lemma: the bound on pairs read twice on both sides (L-meta-2974, or a
weaker 80*size version that uses minimality).
