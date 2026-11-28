# Generator for the "one NOT gate saves nothing on an 8-vertex graph" units

Units titled "At fan-in two, one NOT gate saves nothing on edges ..." (template
`direction4-eight-vertex-edge-exploration`). Every merged proof in this family is the same
3,700-line search engine plus data. These scripts fill in the data for a new graph.

The template is the merged upstream file `lean/PEqualNP/Outside/L_meta_34102.lean`
(engine by Trey Kind, L_meta_1673; wrapper after L_meta_26893; NOT-aware root from L-meta-15028).
Copy it somewhere and point the scripts at it (the paths written `GEN_DIR` and `SCRATCH` in the
scripts are placeholders for the working folder).

## What each piece does

- `tables.py`: the pair table. 64 random accepting inputs as fingerprints, then every pair
  (X, Y) with X accepting and Y rejecting, where either Y = X minus one vertex, or X is an edge
  and Y is empty or a maximal independent set. The pairs are listed twice: grouped by X, then
  grouped by Y, with one dead separator coordinate after each group. `selfcheck.py` confirms
  this reproduces the merged L_meta_34102 bit for bit.
- `mkeng.py`: writes the engine with the new graph's tables, cut off before the bound tables,
  so it can be compiled once (about 17 s) and imported by small query files.
- `oracle.py`: finds the bound tables (deleting 3, 2, 1 vertices) by asking Lean's kernel:
  for each vertex set it raises L until `okE` stops returning true. About 3 minutes in all.
- `sop.py`: finds a monotone witness of the shape OR of (sum AND sum) with shared sums, by SAT.
  Reproduces the known optimum 14 for L_meta_34102 in seconds.
- `chunk.py`: runs one root search `chk [] rt 0 K t H ph` in the kernel with a memory cap, and
  can split it by the engine's own hash mask H (214 residues).
- `run_unit.py`: all of the above for one unit, then a feasibility report for the root searches
  (size s-2 for every NOT count, size s-1 for NOT counts 1 and up), then the full proof file.
- `mk.py`, `mkfull.py`: write the final file from the template.

## Limits found

- Kernel memory grows by about 200 MB per second of search, so one `decide +kernel` cannot run
  much past 30 to 40 seconds. Upstream CI gives the whole file about 20 minutes.
- When the witness has 14 gates the whole file checks in about 90 seconds. When it has 15
  (L-meta-34244) the root searches at size 14 take many minutes each.

## Checker rules that bit

- 20 minutes and about 6.5 GB per file; a numeral longer than 20 digits is refused, so wide
  masks must be built from 64-bit words (`big_expr`).
- `oracle.py` runs the 1-vertex table one query per process with a cap. A stopped query leaves
  that entry one lower than it could be, which is still a valid bound.
- `mk.py` can split a root search into the NOT-first part plus n hash chunks (`plan`), each its
  own theorem, so kernel memory is freed between them.
- Two units so far (34244, 33505) have a 15-gate witness and a size-14 one-NOT search of more
  than 10 CPU-minutes. Units with a 14-gate witness should be cheap.
- Four units checked so far (34244, 33505, 33096, 32137) all have a 15-gate witness. For them
  the size-14 searches with one to three NOT gates sit in a few first-gate sub-searches of more
  than 18 s and 6 GB each, which the hash split cannot divide. See
  `notes/research/L-meta-32137/README.md`.
