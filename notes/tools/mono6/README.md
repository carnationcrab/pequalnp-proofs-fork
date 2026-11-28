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
