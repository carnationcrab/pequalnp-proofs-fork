# One-NOT eight-vertex units: quick triage results

Units of the family "at fan-in two, one NOT gate saves nothing on edges" that were
taken, measured with `notes/tools/onenot8/run_unit.py`, and handed back as `out_of_time`
without a proof. One line per unit in `triage.tsv`:

    unit, edge list, size of the best AND/OR witness found, rt1 bound table, verdict

How to read the verdict:

- `s > 15: engine limit`: the best witness found has 16 gates, and the kernel search
  engine used by every merged proof of this family only handles bounds up to 15.
- `NOT FEASIBLE: {(K, t): (result, seconds, peak MB)}`: the root search with gate budget
  K and t NOT gates was stopped by the memory cap (8500 MB resident, which is already
  above the checker's stated limit of about 6.5 GB) or the time cap (150 s). `KILLED`
  means the cap was hit; `ERR` means Lean itself ran out of memory.

| unit | witness | verdict |
|---|---|---|
| L-meta-36034 | 16 gates | over the engine limit |
| L-meta-33559 | 15 gates | size-14 root searches (1, 2, 3 NOTs) each over 8.5 GB in about 33 s |
| L-meta-33569 | 15 gates | size-14 root searches (1, 2, 3 NOTs) each over 8.5 GB in about 40 s |

What this does not say: none of these statements is shown false, and no 14-gate circuit
was found for the 15-gate ones. The same wall as L-meta-34244, 33505, 33096 and 32137
(see their folders): a 15-gate witness needs the exhaustive search one level deeper than
the merged 14-gate proofs, and that level does not fit the checker's memory.
