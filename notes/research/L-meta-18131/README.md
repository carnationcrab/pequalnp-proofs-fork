# L-meta-18131: notes (unit handed back as missing_lemma, not proved)

Statement (G11, 11 vertices, 16 edges, cover number 7): for every least top-form circuit C with
size <= 21, at least 3 junk ANDs, |U*| >= 4 and D < 2|U*|, where
D = 2|centreless| + |junk| + |orN \ lam|, and for each of 100 listed vertex sets m (none holds
vertex 10) whose inside edges all lie in U*: |U*| + |m| <= D + 4.

What it is: step 1 of 2 of a cut of L-meta-7463. The parent says: if every minimum cover K of
G - U* has |K| + D <= 6 + |U*|, then False. With |K| = 11 - |m| for m independent in G - U*,
that is exactly |U*| + |m| <= D + 4. So this unit is the parent restricted to the sets m without
vertex 10; the cut splits a table, not the difficulty.

Why handed back: the claim is a lower bound on D in terms of |U*| (every edge outside the stars
has to be paid for by junk ANDs, centreless tops or OR gates outside Lambda), for the generic case
|U*| >= 4 with 3 or more junk ANDs. Nothing on main gives such a bound. The sibling cases of the
grandparent (L-meta-7465, L-meta-7467: |U*| = 3 with U* from a short list) took proofs of
150 KB and 48 KB, and the unit imports PEqualNP.Defs only, so all of that would have to be
rebuilt in one file on top of a new argument. The accounting inequalities that appear as
hypotheses elsewhere (e.g. in L-meta-2264: 17 + |tops \ centreless| + 2|centreless| + |orN \ lam|
<= size + |U*|) bound D from above, which is the wrong direction here.

The lemma that is missing: for a least top-form circuit on a graph with no 4-cycle,
a bound of the shape |U*| + alpha(G - U*) <= D + const when D < 2|U*|.

Table check: the 100 sets have (size, edges inside) in
{(4,0), (5,1), (6,2), (6,3), (7,3..6), (8,5..8), (9,8..10), (10,12)}.
