# What happens if every shared column becomes an origin?

**Keeping the two actual anchors adds nothing after one pass. Reopening every
inferred pair at all uses reaches nearly every eligible pair.** This tests the
simplest reading of column candidates in
[Similarity from Symbols](../../../symbols.md). A candidate is a symmetric
proposal to align two Masses. It makes no claim about their Meaning, exact
equivalence or preference over a third Mass.

## One precise loop

Keep the observed rows immutable. Seed the unordered pair keys with every
`{x,x}`. For any known key, take every realization at positions `i,j` in two
different rows. Give each occurrence its own coordinate zero. At every common
signed offset `d`, propose the unordered pair of Masses at `i+d,j+d`. Repeat
until no new keys appear. This is an extension of alignment by Mobility. No
transitivity rule on Masses is involved.

- If the new anchors must be those very occurrences, the next shift `e` lands at
  `i+d+e,j+d+e`, already seen from the original anchors. This holds for every
  chain by addition, provided all signed offsets are allowed.
- Reopening the pair at other uses changes the answer. In rows `xa xb ac bd`
  (one letter per token), `x` aligns `a,b`, which then align `c,d` in the last
  two rows. The latter pair has no direct shared column origin. The reverse
  shift from `c,d` yields `a,b` again. Counting walks as evidence would give
  infinite support from four rows.
- A cross-row pair has no single location on a sentence line. A same-row
  Collection can have a midpoint, with member IDs and order retained for
  interval queries. Even on one row, recursively taking midpoints of 0 and 1,
  then 0 and the last result, creates infinitely many different coordinates
  `1/2, 1/4, ...`. A finite alternative for interval questions is to key an
  occurrence by its two original endpoints. Replacing all nested Collections by
  their outer span would lose their internal weights. A comparative answer can
  select a pair to align if one specifies which roles and scope to reuse. The
  answer alone supplies no new sentence position.

For fixed rows and fixed `j-i`, all aligned columns can shift to each other.
Represent this clique by its set of pair keys, keeping the original rows to
recover occurrence IDs. The answer is exactly the connected components touching
seeds. Every new key follows an edge, and induction on path length gives the
converse. Any fair order of additions produces the same least fixed point, with
at most V(V−1)/2 new keys for V Masses. Simultaneous passes also give shortest
distances. [The implementation](run.py) retires each clique once reached. Before
deduplication the sum of clique sizes is the sum of row length products over all
row pairs, since each occurrence pair lies on exactly one diagonal. This already
grows quadratically for many equal length rows.

## Does a discovery require recycling a sentence?

For each set S of available rows store all keys reachable using each row at most
once. Include seeds, then add each clique on rows i,j in S if it intersects the
answer for S minus i,j. Splitting a proof at its last step proves the recurrence
in both directions. The table uses exponentially many row subsets.
[Replay](provenance.py) recovers every minimal supporting subset and one proof
per requested subset with both occurrence IDs and signed shifts. Freshness
concerns rows, with no assumption of statistical independence.

Keeping only the first proof makes this rule order dependent. In
`xac xb ya yb bd`, the first two rows give `a,b`, consuming the only use of `c`.
The next two give the same key and leave `xac bd` available to reach `c,d`. A
new support can matter even when the label is old.

## Exhaustive small samples

Following the [plan](plan.md), take 49 disjoint groups of eight Brown training
document openings. All offsets, casefolded tokens and punctuation participate.
Count each distinct unordered pair once per group. A confirmation is an
occurrence of each Mass in the same exact two-sided immediate frame in different
Brown test rows. These previously used test data measure a stricter observed
Mobility property. Missing confirmations are inconclusive.

| Rule                             |   Pairs | Both Masses in test | Confirmed | Matched selected |  Wins | Losses |    Ties |
| -------------------------------- | ------: | ------------------: | --------: | ---------------: | ----: | -----: | ------: |
| First pass                       |  82,207 |              61,878 |    14,482 |           32,347 | 5,936 |  4,999 | 181,514 |
| Fresh rows throughout            | 247,516 |             179,364 |    32,104 |           64,139 | 5,336 |  5,245 | 206,418 |
| Reuse across steps               | 294,919 |             212,777 |    36,572 |           56,934 | 3,537 |  3,804 | 140,700 |
| Also allow one row on both sides | 334,987 |             239,911 |    39,868 |            4,509 |   193 |    293 |   9,860 |
| Every pair                       | 340,139 |             243,495 |    40,251 |                — |     — |      — |       — |

Compare each selected pair with every omitted pair in its group with identical
sorted positive test token counts. A win means only the selected pair was
confirmed. Matched selected counts pairs with any comparison. Comparisons
overlap and the eligible pools change. The first pass shows a modest advantage
on this diagnostic. Reopening pairs finds many additional confirmations but the
advantage largely disappears with fresh rows and reverses with reuse.

[Pass counts](counts.json) show 202,016 additions on pass two with reuse, then
9,875 on pass three and only 821 more through pass eleven. A
[post hoc training check](opportunity.py) explains the ceiling. Only 300,075
pairs have uses in distinct rows. Only 298,925 share any diagonal with a
different key, necessary for a final step. Reuse reaches **98.66%** of those,
all of them in 18 groups. For this rule it matters when and how a pair was
reached. A terminal yes alone distinguishes very little. The samples cannot
establish behavior at corpus scale or assess writing.

## Reproduce

From the repository root after [Brown preparation](../../corpus/README.md),
using Python 3.12 or later, run

```sh
python3 -m unittest ai.training.allpairs.closure.test_run
python3 -m ai.training.allpairs.closure.run
python3 -m ai.training.allpairs.closure.opportunity
```

The tests include a literal shift search on all 495 multisets of four two-token
rows over three Masses under both reuse rules.
