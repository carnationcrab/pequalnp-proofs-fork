# L-meta-47155: six-input table 4276677312 * 2^32 + 3970490496

Same family as L-meta-48081 (see that folder and `notes/tools/mono6/`). Solid, 33 points.
Handed back as `out_of_time`, no proof.

Minimal true points: 012, 023, 123, 014, 024, 134, 125, 035, 2345.

## Established with the kernel search (`root_checks.txt`)

- No circuit with 10 or fewer gates, any number of NOT gates.
- No circuit with 11 gates and one or more NOT gates. (11 gates without NOT: 7 of 8 hash
  chunks empty, one over the memory cap; not needed for the proof.)

So a 12-gate AND/OR witness would have finished the proof.

## The search for a 12-gate AND/OR witness came back empty

- No 12-gate AND/OR circuit contains two gates of the form x_i AND x_j, and none contains
  two of the form x_i OR x_j: all 105 + 102 pair combinations refuted by the kernel
  search with soundly weakened tables (`hunt2.py`).
- `pin.py` (new, see below): 85 optimal 9-gate circuits of the restriction x4 = 1 tried as
  skeletons, none extends to a 12-gate circuit. The list of skeletons was not complete.

Afterwards I found another contributor's pending pull request for this unit (upstream
#55489). Its witness has 13 gates, so there is no 12-gate AND/OR circuit and the unit
needs the heavier engine of the 13-gate siblings (as L-meta-48081 does: upstream #54576
also uses a 13-gate witness). Both units of this batch that reached me were 13-gate ones.

## New tool: `pin.py`, witness search by restriction

Plain SAT does not find 12-gate witnesses here in reasonable time. This does: fix one
input to the value where the restricted function needs L gates (from the bound tables);
enumerate the optimal L-gate circuits of the restricted function (5 inputs, seconds); for
each, ask SAT for the full circuit with the extra demand that L of its gates agree with
that circuit on the restricted half, have the same gate type, and that the other K - L
gates die under the restriction. On the table of L_meta_48222 (12-gate witness known)
this finds a witness in 15 s. It only finds witnesses in which exactly K - L gates die.

## How to see pending pull requests without the GitHub API

`git ls-remote https://github.com/open-goat/pequalnp-proofs 'refs/pull/*/head'` lists
every request; fetching recent ones with `--depth=1 --filter=tree:0` gives their commit
subjects, which are the unit ids. Worth doing before spending time on a unit: both of
today's six-input units already had a request in the queue.
