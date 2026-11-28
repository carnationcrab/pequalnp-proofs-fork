# L-meta-48081: six-input table 4276677320 * 2^32 + 3940599808

Statement: every AND/OR/NOT circuit of fan-in two for this monotone six-input function has
an AND/OR circuit no larger. Solid unit, 34 points. Handed back as `out_of_time`, no proof.

Minimal true points: 013, 123, 024, 124, 034, 015, 125, 035, 1345, 2345.
Useful form: f = g AND (x0 OR Maj(x1, x2, x3 x4 x5)) with
g = x3 (x1 OR x4 OR x5) OR x1 x5 OR x2 x4. That is 15 gates written naively.

## What was established (kernel search of the merged siblings, run as an oracle)

Tools: `notes/tools/mono6/`. Bound tables: `rt.json`.

- No circuit with 10 or fewer gates, any number of NOT gates (each check about 2 s).
- No circuit with 11 gates: none with 1, 2, ..., 11 NOT gates, and none without NOT
  (8 hash chunks, all empty). So 12 gates at least, with or without NOT.
- With a placeholder witness the full proof file for "witness of 12 gates" checks in 55 s
  and fails only at the placeholder. So if a 12-gate AND/OR circuit exists, the proof is
  one file away.

## Why it stopped: there seems to be no 12-gate AND/OR circuit

Any 12-gate AND/OR circuit starts with a gate on two inputs, so it shows up as "11 more
gates suffice when x_i OR x_j (or x_i AND x_j) is given for free" for some pair. Results
are in `probes.txt`:

- AND pairs, sound tables: 14 of 15 pairs "no", pair (1,2) not decided (one chunk went
  over 6 GB).
- OR pairs, sound tables: 10 pairs "no", pair (0,1) not decided, pairs (0,4), (0,5),
  (1,4), (2,5) not run. With the cheaper base tables (which can wrongly say "no") all 15
  OR pairs and all 15 AND pairs said "no".

So the evidence is strong, not complete, that the AND/OR size is 13 or more. SAT did not
help either way: no 12-gate circuit after 25 minutes (for a while this was a bug of mine
in the search, see below, but the unrestricted search was not affected).

If the AND/OR size is 13, the statement needs "no circuit with a NOT gate has 12 gates".
With the plain engine that search does not fit: one NOT gate at size 12, cut into 32 hash
chunks, has chunks over 7 GB. Only 2 of about 1,300 merged siblings have a 13-gate
witness (L_meta_44636, L_meta_44740) and they use a heavier variant of the engine
(restrictions to 0 and to 1, extra exclusion tables, hash modulus 35). Reproducing that
variant and finding a 13-gate witness is the remaining work. If instead a 12-gate circuit
with a NOT gate exists, the statement is false; that was not found and not excluded.

## Mistakes made on the way, so they are not repeated

- The table constant was first computed with shell arithmetic and overflowed. Only the
  printed constant was wrong; the bits used by the tools were the right ones.
- The free-gate oracle was first run with bound tables that are only valid without the
  free gate. Those "no" answers are not proofs. `eprobe3.py` is the corrected version.
- The SAT search with gates fixed in advance demanded that the fixed gates be read again
  by the remaining gates, which made satisfiable cases unsatisfiable. Fixed in `synthm.py`.
