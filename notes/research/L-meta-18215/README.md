# L-meta-18215: notes (unit handed back as missing_lemma, not proved)

Statement (G11: 11 vertices, 16 edges, cover number 7, no 4-cycle, three triangles): let C be a
least top-form circuit (AND/OR, fan-in exactly two) of size exactly 21 with two junk ANDs
x4 < x5, where x4 is (OR of inputs) AND (OR of inputs) and x5 is the same shape except that an
operand may also OR in x4, and D < 2|U*| with D = 2|centreless| + |junk| + |orN \ lam|. Then for
some vertex v among 0, 1, 2, 3 (the four vertices of degree 2) there are three gates that each
agree with an earlier wire on every input with x_v = 0.

What it is: step 2 of 2 of a cut of L-meta-8203 (the size-exactly-21 half; the sibling
L-meta-18213 is size <= 20). The three reductions of this unit on main (R_meta_18215_1, _2,
_65) only split cases (centreless empty or not, x4 < 50 or not) or unpack the hypotheses.

What the conclusion means: with x_v = 0 the three gates can be dropped, leaving 18 gates for
G11 - v, which the parent plays against a lower bound for G11 - v. In the 22-gate star circuit a
degree-2 vertex is read by two OR gates and exactly two gates drop, so "three" is the whole
content: it says a 21-gate circuit of this kind cannot exist.

What is cheap:
- every gate reading x_v drops (an OR becomes its other operand, an AND becomes x_v, which is
  false), and so does every gate reading a dropped AND;
- so three gates drop unless x_v has (a) one OR reader, (b) two OR readers, or (c) one AND
  reader that itself has one OR reader. In those cases the third gate has to come from the junk
  structure, and nothing short gives it.
- The hypothesis D < 2|U*| is what the gate count leaves: with star tops needing
  7 - |U*| centres, their leaf ORs, and |tops| - 1 ORs above the tops, size 21 forces
  D <= 2|U*| - 1. So it does not narrow the cases by itself; |U*| >= 2 and any larger value
  stays possible.

Why handed back: the proved statements nearest to this one on main (L_meta_5228 and
L_meta_17253: two junk ANDs, one inside the other, |U*| = 3) are single files of 412 KB and
501 KB built on a full case deck. This unit is the general two-junk case with no bound on |U*|,
imports PEqualNP.Defs only, and would need a classification of that size or larger.

The lemma that is missing: in a least top-form circuit for G11 with two junk ANDs of these
shapes and D < 2|U*|, some degree-2 vertex is read (directly, or through a dropped AND) by three
gates; or, the same thing, no such circuit has 21 gates.
