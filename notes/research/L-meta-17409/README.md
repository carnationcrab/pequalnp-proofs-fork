# L-meta-17409: notes (unit handed back as missing_lemma, not proved)

Model: a gate is (AND of earlier wires) OR (AND of earlier wires), ANDs of any fan-in and free,
one constant-false wire after the inputs; the output is an AND of wires. Size = number of gates,
i.e. the number of ORs.

Statement (projective plane of order 4, 21 points and 21 lines, 105 incident pairs): if a gate
list G with output set O computes the incidence function on the 42 inputs, then there are gate
lists G6 (over the 21 line inputs, with 21 outputs h_p) and G7 (over 21 inputs y_p) with
|G6| + |G7| <= |G| such that, whenever at most one point p is on, G7 applied to
y_q = x_q AND h_q(lines) gives the same value as G.

What it is: step 1 of 3 of a cut of L-meta-4055 (toward the 125-gate bound). It reads like a
restructuring lemma, but it is the whole bound in this model:

- With one point p on, G7 sees only y_p, and with no point on it sees all-false and must say
  false. So G7 is true on every single y_p, and h_p must be exactly the OR of the 5 lines
  through p. So G6 computes the 21 line sums and G7 computes a function that is false at
  all-false and true at each single input.
- The plain choice works for every G that is large enough: G6 = for each point a chain of
  4 ORs over its 5 lines (84 gates), G7 = a chain of 20 ORs over the y_p. That is
  104 = 105 - 1 gates, and no hypothesis on G beyond |G| >= 104 is needed.
- If 84 and 20 are the least sizes for the two parts (two points share one line, so no OR of
  two lines serves two points; this is what the sibling steps should say), then the statement
  is equivalent to: every G computing the incidence function has at least 104 gates.

That is the bound "at least |E| - 1 OR gates when ANDs are free" for a graph with no 4-cycle,
the same lemma noted as missing under L-meta-17583 and L-meta-9792. A gate-by-gate simulation
does not give it: in the circuit built from line-centred stars the 84 OR gates join points and
become constants once a single point is fixed, so the 84 gates of G6 cannot be read off from
them one for one; and a wire such as (x_p OR x_l) AND (x_q OR x_m) joins two points with no OR
gate spent, so even the 20 joining gates need an argument about what it costs to cancel the
x_l x_m part later.

The lemma that is missing: in this model every circuit for the incidence function of the plane
of order 4 has at least 104 gates.
