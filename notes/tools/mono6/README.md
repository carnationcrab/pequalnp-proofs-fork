# Tools for the six-input family "each AND/OR/NOT circuit has an AND/OR one no larger"

Statement shape (about 6,600 merged siblings, template `mono6-screened-orbits`):

    ∀ s, HasCircuitSize 6 (table T) s → ∃ C, Monotone2 C ∧ C.size ≤ s ∧ C computes T

Every merged proof is the same kernel search engine as the eight-vertex one-NOT family
(see `../onenot8/`) plus data. These scripts regenerate the data for a new table. They
need a merged sibling as template (`tpl_48222.lean` = upstream
`lean/PEqualNP/Outside/L_meta_48222.lean`), a built `PEqualNP.Defs`, `python-sat`, and the
files `leanpath.txt` / `leanbin.txt` (LEAN_PATH and the lean binary) next to the scripts.
`oracle6.py` and `eprobe*.py` also import `oracle.py` and `chunk.py` from `../onenot8/`
(they expect that folder as `../gen/`).

| script | what it does |
|---|---|
| `tables6.py` | the sample tables (NN, AA, HX, HY, rawP, TG, segsX, segsY). First 64 coordinates are the 64 inputs; then the pairs (true point, false point) exactly as in the eight-vertex family, with minimal true points in the role of edges and maximal false points in the role of maximal independent sets. `python3 tables6.py <merged file>` checks the rule against a merged sibling: it reproduces L_meta_48222, 48232 and 48448 bit for bit. |
| `dec.py` | reads the tables back out of a merged file |
| `mk6.py` | writes the engine-only file and the full proof file from the template; `python3 mk6.py` regenerates the template from its own data as a self-check |
| `mkeng6.py`, `oracle6.py` | engine file for a table, then the bound tables rt3, rt2, rt1 by asking the kernel |
| `mkfull6.py` | the final file from `meta.json`, `rt.json`, `wit.json`, optional `plan.json` |
| `synthm.py` | SAT search for an AND/OR witness on the 22 or so critical rows only (an AND/OR circuit is monotone, so minimal true points and maximal false points suffice); `EXTRA='[["or",0,2]]'` fixes gates in advance |
| `eprobe.py`, `eprobe3.py` | "free gate" oracle: is there a circuit with K more gates when x_i OR x_j is given for free? Run on the dual table it answers the same for x_i AND x_j. |

## Recipe for a unit with a 12-gate witness (the common case, about 92% of siblings)

1. `mkeng6.py`, compile the engine (30 s), `oracle6.py` (1 min).
2. Root checks with `../onenot8/chunk.py`: size 10 for every NOT count, size 11 for one
   or more NOT gates. In the dry run for L-meta-48081 the whole file checked in 55 s.
3. Witness. Plain SAT is too slow at 12 free gates (no answer in 10 minutes). With gates
   fixed in advance it is fast: 3 fixed gates 9 s, 2 fixed gates 3.5 min (measured on the
   table of L_meta_48222). The free-gate oracle finds such gates: on that table,
   "x0 OR x2 free, 11 more gates" answers yes in 39 s.
4. `mkfull6.py`, then `tools/pnp.sh check`.

## Two traps

- The free-gate oracle is only sound for "no" answers when the bound tables are redone
  for the free wire, and the engine's check with a free wire is only valid up to the
  bound without it (`eprobe3.py` does both: each entry is the base bound if the check
  passes, else base minus one). `eprobe.py` with the base tables can say "no" wrongly. A
  "yes" must always be confirmed by an actual witness.
- Shell arithmetic overflows on these tables (they are 64-bit); compute them in Python.

## Tables that need a 13-gate witness (added 28 Nov, evening)

The batch the desk has left ("Table 2") needs 13-gate witnesses and the heavier engine of the
merged L_meta_44636 (template `tpl13_44636.lean`): restrictions of an input to 0 and to 1
(Z has 12 bits), 12 cut masks, table rows in groups. Decoded and regenerated here:

| script | what it does |
|---|---|
| `dec13.py` | reads the 12 cut masks; mask i < 6 = coordinates where input i is on in X or Y, mask 6+i = everything except (pairs with input i on in both X and Y, fingerprints with it on in X). Exact on three proofs. |
| `mk13.py` | engine file and full proof file from the template; `python3 mk13.py` regenerates the template from its own data (only the layout of the root checks differs) |
| `oracle13.py` | bound tables over the 12-bit restrictions (about 2 minutes); equal to the tables in two other contributors' proofs of the same units |
| `feas13.py` | measures the root searches, scans a heavy one hash value by hash value inside one Lean process, packs the values into pieces of about 24 s, writes `plan.json`. Use a prime hash modulus (211): with an even one half the hash values are empty and the rest twice as heavy. Calibration: an accepted proof has pieces of 38 s and 6.6 GB resident on this scale. |
| `run13.py` | the whole pipeline for one table |
| `nbr.py`, `nbr2.py` | witness search by editing the witnesses of merged siblings (all relabellings, up to two gate changes, or one inserted gate) |
| `dsat.py` | the same idea with SAT: at most d gates differ from a sibling's circuit |
| `chain.py`, `sibchain.py`, `guess1.py`, `probe13.py` | the kernel search as an oracle with some gates fixed as free wires; validated: with 3 or 4 gates of a real witness fixed it answers yes and names the right next gates |

Validated end to end on the table of L-meta-47155 (already proved by someone else): the
generated 272 KB file compiles without errors in 14 minutes.

Also in `../onenot8/`: the engine's 15-gate limit is only a constant (`L ≤ 15` and
`Nat.ble e.2 15`); with 16 the soundness proof still compiles. It does not help in
practice: for the 16-gate graphs the size-15 searches run far over the time limit.

`triples.py`: the cheapest reliable oracle found so far. One engine variant (`def xw`
changed so that an E entry (8+i, j) means x_i AND x_j) takes free AND and OR gates on
inputs without recompiling. With three such gates fixed a query takes about 10 s, so all
triples can be tested (452 classes for a table with 10 symmetries, 28 minutes on 3
cores). Validated on the table of L-meta-47155. Pairs (two gates fixed) run out of memory.
