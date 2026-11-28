# L-meta-32137 (handed back, not proved)

Same family as L-meta-34244: one NOT gate saves nothing on the 8-vertex graph with edges
0-3 0-4 1-4 1-5 2-5 0-6 2-6 4-6 0-7 1-7 3-7 4-7 5-7.

- Bound tables in `rt.json`; 15-gate monotone witness in `wit.json`; none of the usual shape
  has 14 gates.
- Every size-13 root search (any number of NOTs, including none) finishes in under 2 s with
  nothing found. So every circuit for this graph has at least 14 gates.
- Size 14 with four or more NOTs: nothing found, 1.5 to 3 s each.
- Size 14 with one, two or three NOTs: stopped at 6.5 GB after about 20 s each.

## Why splitting does not rescue it

The engine can split a root search by a hash of the first gate's two wires (214 classes). For
size 14 with one NOT, run one class per kernel check (first 21 classes measured): 16 classes
are empty, the NOT-first part takes 3 s, and the few non-empty classes each run past 18 s and
6 GB. The work sits in a few dozen first-gate sub-searches that the engine cannot divide
further, and each of them alone is over the checker's memory limit (about 6.5 GB; kernel
memory grows about 200 MB per second of search).

So for the 15-gate graphs of this family the missing piece is not data but a stronger engine:
either a second level of splitting below the first gate, or a pruning rule that uses the
"at most one NOT" hypothesis (the present engine ignores it and proves the claim for any
number of NOTs).

Released as `out_of_time`.
