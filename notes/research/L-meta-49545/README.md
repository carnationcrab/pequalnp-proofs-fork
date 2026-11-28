# L-meta-49545: one NOT gate saves nothing on a 16-edge graph on 8 vertices

Edges 0-3 1-3 0-4 1-4 0-5 2-5 3-5 0-6 2-6 3-6 5-6 1-7 2-7 4-7 5-7 6-7. Solid, 53 points.

Proof written and checked with `tools/pnp.sh check` (builds in 11 min 43 s here; the
checker's limit is 20 min). Branch `pnp/L-meta-49545` on the fork: one commit, one file,
on top of upstream main. The pull request has to be opened by hand.

## Shape of the proof

Same engine and wrapper as the merged L_meta_34102, with this graph's data
(`notes/tools/onenot8/`):

- AND/OR witness with 15 gates (`wit.json`), found by `sop.py`.
- Bound tables `rt.json`. Deleting any one of vertices 0..6 leaves a function that needs
  12 gates (vertex 7: 10). These high bounds are what makes size 14 searchable here; the
  earlier 15-gate graphs of this family had bounds of 10 to 12 and did not fit.
- No circuit of size 13 with any number of NOT gates: each check about 2 s.
- No circuit of size 14 with one or more NOT gates:
  - 3 NOT gates: one check, 18 s.
  - 2 NOT gates: 16 hash chunks, 150 s in total, largest 5.0 GB resident.
  - 1 NOT gate: 65 hash chunks (`plan.json`), about 420 s in total. One hash value (69
    mod 214) cannot be split further and takes 43 s.

## Memory

That one piece peaks at 6.56 GB resident, of which 2.61 GB is the memory-mapped library
(file-backed, reclaimable) and 3.95 GB is working memory. For comparison the heaviest
piece of the merged L_meta_34102 peaks at 5.63 GB resident on the same measure. Things
tried to shrink it, without effect: four- and five-vertex deletion tables, and a finer
hash modulus (1070 instead of 214: the weight stays in a single hash value, so it is one
first gate with a large subtree). If the checker reports a memory fault on this file,
that piece is the reason.

## Generator changes

`mk.py` now takes an explicit list of hash masks for a search (used to give the heavy
hash value its own theorem); `measure_plan.py` measures exactly the pieces that will be
in the file.

## Outcome

Not sent. At 11:11 UTC on 28 Nov 2026 the desk withdrew the unit as proved: upstream pull
request #54935 by another contributor (a 424 KB file with its own search) was merged at
11:07 UTC. That request has a number about 700 below the ones being opened when the desk
gave this unit out, so it was already waiting in the checker's queue. The proof here was
finished and checked at 10:00 UTC but its pull request had to be opened by hand and was
not open yet. Lesson: in this project a finished proof is only safe once its pull request
exists; a unit can be handed out while an older request for it is still in the queue.
