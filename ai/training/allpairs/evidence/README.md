# Does reopening a relationship yield new evidence?

[Similarity from Symbols](../../../symbols.md) suggests learning Mobility from
Mobility by realigning on proposed partners. Here is one way to distinguish new
consequences from multiple routes to the same consequence. **Counting distinct
witnesses modestly improved transfer over partial alignments. Simply counting
shared signed neighbors did better.**

## Trace the original observations

Use [reciprocity](../../reciprocity/README.md)'s unrestricted narrow rule on
casefolded Brown training sentences. Include punctuation. Keep each frame
`L _ R` with distinct endpoints and at most five distinct observed occupants.
Use every pair of different alphabetic occupants as a node. Two shared frames
with no common endpoint seed a link.

For each node `a,b`, match every observed `a x C` with every observed `b y C`
and likewise with C on the left. Both frames must be narrow. Draw a directed
edge to `x,y` if they share a narrow frame with neither endpoint among a, b, C.
When the source becomes linked, so does the destination. No inferred row is
inserted in the observations.

Here is one full derivation of the earlier study's example. Entries are Brown
document, zero-based training row and zero-based center position. All eight
documents differ.

| Operation | First observation                      | Second observation                        |
| --------- | -------------------------------------- | ----------------------------------------- |
| Seed      | concerned himself with (cg08 17173 18) | concerned themselves with (ch25 22273 21) |
| Seed      | committed himself to (ck08 32638 21)   | committed themselves to (ch06 23423 5)    |
| Literal   | to permit use (cj45 29542 10)          | to allow use (ch15 22097 16)              |
| Realigned | not permit himself (cn23 39610 15)     | not allow themselves (cg12 20975 24)      |

The first two alignments link `himself` to `themselves`. That link and the last
two alignments link `permit` to `allow`. The derivation survives a demand for
different documents at every position. A new observation can still invalidate
it. A sixth distinct occupant excludes a frame. Recompute the graph if training
changes. On fixed rows the link set increases monotonically and stops after at
most one successful pass per node. A cycle without a seed or incoming support
cannot start itself.

## What gets counted

- **Walks** start each pass with one vote per seed. For every edge add the
  previous pass's count at its source to its destination. Include cycles and
  count each edge by its two observed trigram types, regardless of occurrence
  counts. Measure at the last pass adding any links and two passes later.
- **Unique** counts each incoming edge from a linked node once, however many
  walks reach that node.
- **Separate** counts those edges for which we found a concrete proof using a
  different document for every trigram in the entire chain, four per step. Keep
  the first proof found at the earliest pass per node. Try every eligible
  literal frame and greedily take the first still unused document per trigram in
  input order. This gives a lower bound. Distinct proofs may share documents
  with one another. Document IDs cannot guarantee statistical independence.

Among 69,973 nodes and 1,813,819 directed edges, the cumulative numbers linked
were 5,040 → 21,898 → 25,312 → 25,584 → 25,606 → **25,607**. Of those, 22,840
had document-separated proofs. There were 1,529,755 edges from linked nodes,
including 1,348,914 with a document-separated derivation. Of the 63,760 nodes
with exactly one literal frame, the corresponding link counts were 19,660 and
17,094.

The sixth pass counted $2.71 \times 10^{17}$ walks. Two more passes counted
$2.16 \times 10^{23}$, added **zero** links and changed **6,947** transfer
decisions below. A single reachable cycle suffices for unbounded growth in
walks. Follow the path from the seed to the cycle, then go around any number of
times. Each trip ends at the same node with the same observations.

## Can the links choose a new joint position?

The [plan](plan.md) fixes the task before checking confirmations. Use the 104
other Brown documents for offers only. For every distinct `L y R` try every x
sharing exactly one narrow training frame with y. These pairs lack literal
seeds. Require `L x` or `x R` observed in training but `L x R` absent in **all**
Brown. Group by the same offer and matched training counts of x, `L x` and `x R`
separately, in bands 0, 1, 2–3, 4–7 and so on. Compare only groups with at least
two alternatives. Choose one x per group. Break all ties by the smallest SHA-256
of the space-separated proposed trigram, even if all scores are zero.

Three one-pass comparisons use only training positions. **Common** counts shared
signed immediate neighbors. **Partial** counts distinct signed fixed origins C
admitting a changed pair of rows with the same narrow-frame and disjointness
checks, ignoring whether a,b are linked or even share a frame. **Rows** instead
counts each such pair of rows. These controls test whether identifying which
origins to align contributes beyond counting the opportunities.

Check the first 1,218 prepared PG-19 training books, within paragraphs,
casefolded. Count a prediction confirmed when at least two books contain it.
Other studies have used these splits. Books may repeat passages, offers share
targets, and multiple groups may come from one offer. Confirmation measures
observed Mobility in this sample. Failure leaves acceptability open. Nothing
here tests preservation of Meaning.

## Transfer results

From 190,629 distinct offers, 9,649,603 proposals qualified before matching.
This left 7,988,869 choices over **1,260,742 groups**. There were 7,694,127
distinct candidate trigrams, 125,177 confirmed in the 100,039,482 book tokens.
Wins and losses compare two-book confirmations against Partial within groups.
The last column deduplicates the method's selected trigrams before counting.

| Selection              | ≥2 books |   Wins | Losses | ≥1 book | Distinct confirmed / selected |
| ---------------------- | -------: | -----: | -----: | ------: | ----------------------------: |
| Hash                   |   50,846 | 15,615 | 20,965 |  87,029 |            44,444 / 1,223,753 |
| Partial                |   56,196 |      — |      — |  96,607 |            49,617 / 1,224,988 |
| Rows                   |   54,997 | 12,085 | 13,284 |  94,359 |            49,057 / 1,229,450 |
| Walks                  |   55,245 | 14,147 | 15,098 |  94,260 |            49,948 / 1,235,468 |
| Walks two passes later |   55,218 | 14,183 | 15,161 |  94,214 |            49,932 / 1,235,464 |
| Unique                 |   56,882 | 13,187 | 12,501 |  97,274 |            50,641 / 1,229,570 |
| Separate               |   56,477 | 13,556 | 13,275 |  96,615 |            50,372 / 1,230,932 |
| Common                 |   58,813 | 10,660 |  8,043 | 100,093 |            51,698 / 1,224,768 |

Unique improved over Partial by 0.054 percentage points. Separate gave back 405
of those 686 extra confirmations. Restricting to the 1,091,903 groups with a
Separate candidate still put Common first (48,421), followed by Unique (47,515),
Separate (47,212) and Partial (46,533).

Using Unique **only to break ties for best Partial** gained 973 and lost 680. A
separate comparison matches Partial exactly even at lower scores. Split each
group by Partial score and keep subgroups of size at least two. In 1,166,042
subgroups the hash fallback confirmed 12,190, Unique 13,024, Separate 13,034 and
Common 13,793. So the proofs contain information missed by that particular
partial count. This experiment does not establish added value over direct signed
overlap or establish that further recursive depth helps.

## Reproduce

Use [prepared Brown and PG-19](../../corpus/README.md). The checked-in
[counts](counts.json) call Partial `fixed` and prefix its tie breakers with
`fixed_`. `all`, `covered` and `exact` give the three panels above. After
scoring, I changed the runner to regenerate matched groups instead of retaining
them all. The rerun gave byte-identical counts in 136 seconds with 1.96 GiB peak
resident memory on Python 3.14.

```sh
python3 -m unittest ai.training.allpairs.evidence.test_run
python3 -m ai.training.allpairs.evidence.run > tmp/evidence.json
cmp tmp/evidence.json ai/training/allpairs/evidence/counts.json
```
