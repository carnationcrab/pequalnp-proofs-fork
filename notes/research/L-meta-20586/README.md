# L-meta-20586 (handed back, not proved)

Statement: some AND/OR/NOT circuit of fan-in two with at most 800 gates represents a fixed
128 by 128 graph on the one-row, one-column promise (the k = 7 graph of the candidate family).
On main for the same graph: 2046 gates (L_meta_19035), 1900 (L_meta_19357), 1500 (L_meta_19358).

## What the graph is

`analyze.py` reads the 1500-gate circuit from L_meta_19358 and recovers its shape: an OR of 64
terms P AND Q, where P and Q are each an OR of 8 row inputs and 8 column inputs. One term
covers two 8 by 8 rectangles, rows(P) x cols(Q) and rows(Q) x cols(P). The union of the 128
rectangles is exactly the graph (6,485 ones, density 0.40, which is what 128 random 8 by 8
rectangles give).

The 256 sets look random: no two have the same pattern of differences (XOR or mod 128), each
row lies in 1 to 15 of the row sets, and pairs of rows share a set about as often as chance
predicts (2,222 pairs once, 527 twice, 87 three times, 12 four times).

## Why 800 was not reached

- The cost of this shape is the 2,048 variable occurrences minus what OR gates can be shared.
  A plain "most common pair first" sharing gives 1,538 gates in all; the merged circuit has
  1,500. Sharing on rows and columns separately is worse (1,695).
- Rough count: 128 random 8 by 8 rectangles carry about 9,600 bits, and a circuit of g gates on
  256 inputs carries about 13.5 bits per gate, so about 700 gates is the floor for a typical
  graph of this kind even with perfect compression. 800 would need a circuit within 15 percent
  of that floor, which no sharing heuristic gets near. This is an estimate, not a proof for
  this particular graph.
- The desk's sketch says the graph comes from a rule with rounds and keys. Nothing in the 256
  sets shows that structure; if the rule were known, its key schedule might give the reuse the
  sketch describes.

Compare `notes/research/L-meta-20579/` (the k = 5 graph: 180 on main, 178 found, 170 asked).

Released as `other`.
