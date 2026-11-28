# L-meta-49225: six-input table 4276676776 * 2^32 + 3934822400

Same family and tools as L-meta-49289. 34 points. Handed back as `out_of_time`.

Minimal true points: 023, 014, 034, 015, 025 and all five 4-subsets of {1,..,5}.
So f = x0 AND C5 OR T4, where C5 is "contains an edge of the 5-cycle 2-3-4-1-5" and T4 is
"at least four of x1..x5". Since every 4-subset contains an edge, f = C5 AND (x0 OR T4).
T4 needs 10 gates and C5 needs 7 (both confirmed by the bound tables in `rt.json`); written
naively f takes 18.

Established with the kernel search:

- no circuit with 12 gates or fewer of any kind (the 12-gate AND/OR scan takes 23 s);
- no 13-gate AND/OR circuit contains three gates that each read two inputs: all 452
  triples (up to the 10 symmetries of the 5-cycle) answered no, about 28 minutes. The
  probe was validated on the table of L-meta-47155, where it says yes for the gates of two
  real witnesses and no for a wrong triple.
- pairs of such gates could not be decided (the searches run out of memory).

Also none within two gate changes of any merged sibling's witness (7,060 starts).

A 13-gate circuit with at most two input-level gates would be unusual; more likely the
AND/OR size is 14, and then the proof needs size-13 searches with NOT gates, which do not
fit in the checker's memory with this engine.
