# Inside a matrix cell

Open [index.html](index.html) from disk in a current browser. Everything runs
locally, including edits. The two examples are constructed. This illustrates
[the occurrence rule](../condition/plan.md) for the
[paper’s signed distances](../../../symbols.md#4-combining-the-matrices). There
is no scoring, ranking or document independence check.

## Try the old mill

1. Start with 31 possible origins in five lines. Click the cell at `−1 old` and
   `+2 quiet`. Both surviving occurrences are `bank`. Open the list of 29
   removed occurrences and compare 2.3 with 2.8. The first `mill` has `old` on
   the left. The second has `quiet` two steps to the right. Pooling by word
   would admit `mill` and also `barn`, whose evidence spans two lines.
2. Open the diagonal `+3 .`. Only the first `bank` survives. Return to the root
   via the trail. Compare `−1 old` with `+2 quiet` on the diagonal. Each has
   four witnesses, with different IDs. By contrast, `−1 old` and the pair
   `−2 the × −1 old` select exactly the same four IDs.
3. Select a different word in the question to change the hidden origin. To
   change the sources, expand the editor. Tokens compare literally, with spaces
   separating punctuation. Only tokens composed of Unicode letters can be
   origins. The hidden token provides no label.

## Why the nesting stops giving new evidence

Every matrix uses the same axes. A label is a displacement from the gap together
with the token at that displacement. Start with every alphabetic occurrence. A
cell keeps the occurrences where both labels hold, relative to that very
occurrence. A diagonal applies one test. The surviving IDs determine the entire
next matrix. The path separately records the conditions actually requested. Even
two paths sharing a matrix can admit different words under pooling.

For a fixed question with `n` labels, there are at most `2^n` different nonempty
matrices. Repeating a test cannot change the surviving IDs. The explorer visits
diagonal transitions breadth first and shares equal ID lists. Each pair lookup
follows two diagonal transitions. You can keep opening a matrix even when it
returns itself.

Choose **Build for depth** and select a depth `d` from 2 through 6. There are
`2d − 1` numbered labels. Two `yes` examples have them all. For each number, one
`no` example lacks exactly that number. Every subset therefore leaves a
different set of origins, and any omitted number keeps a `no` alive. Each cell
can add at most two labels. Taking fresh pairs and a final diagonal isolates
`yes` in exactly `d` steps. The construction works for any positive depth. The
editor caps questions at 12 labels to keep the exponential example small.

## Checks

Run `node ai/training/allpairs/explorer/test.mjs` from the repository root with
Node 22 or newer. The tests read the model from the page, compare all subsets
and cell transitions with direct scans on four small inputs, check pooling on
different paths to a shared matrix, and verify all five depth settings. No
packages or corpus files are needed.
