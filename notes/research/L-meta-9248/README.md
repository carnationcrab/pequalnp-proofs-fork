# L-meta-9248: notes (unit handed back, not proved)

Statement: no RUP run of length <= 12 refutes PHP(5,4).

- `game.py M N`: value of the Prover-Delayer game behind L-meta-9469's method
  (a Delayer surviving k queries gives "no run of length <= k+1").
  Results: PHP(4,3) = 2, PHP(5,4) = 5. So the method only reaches "no run <= 6"
  for PHP(5,4), which is L-meta-9237; it cannot reach 12.
- `rupsat.py T R` / `rupsat2.py` (PM, PN env vars): SAT encoding (pysat, CaDiCaL) of
  "a RUP run of T clauses, the last empty, exists", R propagation rounds.
  PHP(4,3): T=5 SAT, T=4 UNSAT (matches L-meta-9208). PHP(5,4): T=7..9 and T=12
  gave no answer within 10 to 60 minutes.
- `cdcl_search.py M N TRIES SEED LIMIT`: randomized CDCL with clause minimization.
  Finds 5 on PHP(4,3) at once; on PHP(5,4) about 600k tries never got below 20.
- `check_run.py M N FILE`: independent RUP checker for a run printed by the above.
