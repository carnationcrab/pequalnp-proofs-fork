# L-meta-19517: no 10-gate AND/OR/NOT circuit found (complete search, not a proof)

Statement: the 5 by 5 bipartite graph with mask 7876468 is represented on the one-a-side
promise by an AND/OR/NOT circuit of fan-in two with at most 10 gates.

    row 0:  0 0 1 0 1
    row 1:  1 1 0 1 1
    row 2:  1 1 0 1 0
    row 3:  0 0 0 0 1
    row 4:  1 1 1 0 0        (columns 0 and 1 are equal)

Result: the search below is complete and found nothing. Under the argument in this note
there is no such circuit with 10 or fewer gates. This is a computer search with a pencil
argument around it. Nothing here is checked by Lean, so it is a report, not a proof.

The unit was handed back as `statement_seems_false`. (The desk refused the reason
`exhausted` for it: that reason is only for a range of a sharded search, and this unit
has none.) sha256 of `search.py` as run:

    6ff10c4ffe5eb36794c0e0a8dd9b4679e7f2198b5f6f663f8c4dd46a2a799c29

## Why the search covers every circuit

Inputs are 5 row wires (0..4) and 5 column wires (5..9); a promise input has exactly one
row wire and one column wire on, so only 25 inputs matter.

1. Normal form. In the repository's circuit model a gate with at most two inputs is, on
   the 25 promise inputs, a constant, a copy of an earlier wire, a NOT, or an AND/OR of two
   earlier wires (missing wires read false; NOT ignores a second input). Constants and
   copies can be removed without adding gates, and so can a NOT of a NOT, a gate equal to
   an earlier wire, and a gate nobody reads. So if a circuit with at most 10 gates exists,
   one exists with s <= 10 gates where: no wire is constant on the promise, all wires are
   different on the promise, there is no NOT of a NOT, every gate but the last is read,
   and the last gate is the output.
2. Unread inputs. If two row wires are both unread the circuit cannot tell those rows
   apart, so the rows would have to be equal; all five rows differ. The same holds for
   columns, where only columns 0 and 1 are equal. So the unread set U is one of: nothing,
   one row, one column, columns {0,1}, one row and one column, one row and columns {0,1}.
   Swapping columns 0 and 1 keeps the graph, so "column 1 unread" is covered by "column 0
   unread". That is 31 choices of U.
3. Gate count. With k inputs read, at least k-1 two-input gates are needed to join them,
   so the number t of NOT gates is at most s-(k-1). With t = 0 the circuit is AND/OR
   only, and the desk already holds a checked floor of 11 for that. With k >= 7 and
   t >= 1 this leaves s = 7, 8, 9, 10.
4. The case t = s-(k-1) (as few two-input gates as possible) forces every wire to be read
   exactly once, so the circuit is a read-once formula. `search.py ro` lists, for every
   set of at most 8 variables, every function a read-once AND/OR/NOT formula on exactly
   those variables can compute on the 25 inputs (at most 450,756 per set), and then checks
   the 9- and 10-variable sets by splitting at the top gate. The target is not among them
   for any variable set and any number of NOT gates. This takes about 30 seconds.
5. Every other case (U, t) goes to a SAT solver (CaDiCaL through python-sat), one instance
   per case, with the normal form and a standard ordering of independent gates built in.

## What was run

| gates | SAT cases (not read-once) | result | read-once cases |
|---|---|---|---|
| 7 | 0 | - | covered by step 4 |
| 8 | 5 | all UNSAT | covered by step 4 |
| 9 | 31 | all UNSAT | covered by step 4 |
| 10 | 66 | all UNSAT | covered by step 4 |

Logs: `log7.txt`, `log8.txt`, `log9.txt`, `log10.txt`, `log_read_once.txt` (columns: unread
set, NOT count, verdict, seconds). The 10-gate run took about 100 minutes on 4 cores.

Two things to know about the 10-gate log. It was produced by an earlier copy of the same
program whose case list also sent the read-once cases to the SAT solver; 27 of those 36
finished (all UNSAT, in agreement with step 4) and the last 9 were stopped once step 4
had settled them. The SAT encoding (`synth3`) is unchanged between that copy and
`search.py`. The 7, 8, 9 gate logs and the read-once log come from `search.py` itself.

Checks on the program: `control.py` plants random circuits in normal form with NOT gates
and asks the same SAT encoding to find a circuit for the planted function; 5 of 5 were
found and re-evaluated correctly (a sixth did not finish in the time given). The read-once
table agrees with the SAT solver on all 27 read-once cases that the solver finished.

## What this does not give

- No Lean proof of the negation. A kernel-checked version would need the search engine
  of the AND/OR floor rows extended to NOT gates.
- The argument in steps 1 to 3 is on paper only.
- An 11-gate AND/OR circuit exists (inputs 0..9, gates from wire 10, output wire 20):
  or(0,5) or(4,9) or(1,7) or(2,12) or(6,10) or(8,14) and(13,15) or(3,14) or(12,17)
  and(11,18) or(16,19). So for this graph a NOT gate does not get below the AND/OR
  floor of 11, if the search is right.
