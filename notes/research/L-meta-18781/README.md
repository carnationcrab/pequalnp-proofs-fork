# L-meta-18781: plane of order 4, no AND gate fires on a non-incident pair (step 2 of 2 of a cut of L-meta-17619)

Solid, 57 points. Handed back as `missing_lemma`. No proof written.

Statement: an AND/OR circuit of fan-in two with at most 124 gates that computes the
point-line incidence of the projective plane of order 4 (21 points, 21 lines, difference
set {0,5,7,17,20}) on all inputs has no AND gate that is true on the input "point 0 and
line 1" (a non-incident pair).

124 is one below the star circuit (105 incidences + 21 - 1 = 125 gates). The parent chain
ends in "no circuit with at most 124 gates computes this incidence", so the hypothesis is
expected to be empty, and proving that is the lane's open lower bound. Read directly, the
claim is not a general fact either: a correct monotone circuit may have an AND gate that
is true on a non-incident pair as long as a gate above masks it. The checked cuts
R_meta_18781_1, _2, _65 exist on main; I did not find a proved piece that closes any of
them.
