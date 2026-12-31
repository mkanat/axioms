# Reproduce the comparisons

[Findings](README.md) · [All subsets](joint.md) ·
[Document scope](scope/README.md)

## Data

Use the [13 May 2026 English Wikipedia snapshot](../../corpus/links/README.md),
its [case-folded token tables](../../corpus/links/index/README.md) and the
[page and test token tables](../../prose/files.md). Train, development and test
are separate sets of articles. Development has no role in these counts. After
preparing the link files and occurrence index, from the repository root the
other required inputs can be made with

```sh
python3 -m ai.training.prose.prepare train --pages-only
python3 -m ai.training.prose.prepare test
```

[Preparation](prepare.py) excludes a test paragraph if the 2026 training
snapshot had the same case-folded paragraph. Within each remaining article and
task it takes the SHA-256 of the decimal article ordinal, a slash and the task
name, read as a big-endian integer modulo the number of eligible placements.
Placement order within each paragraph is left to right. For Mobility take all
adjacent pairs before all pairs separated by one token. Article order and the
choice of placement do not use outcome values. We retain **71,387** cases each
for letters and distances and **58,733** for destinations. Test spelling IDs
outside the training vocabulary are distinct from the missing-position marker.

The reference samples use
[a fixed function of the training page ordinal](reference.hpp). Each includes
the previous one. Paragraphs never cross a page boundary. No observations are
drawn from the test partition to populate reference cells. [Counts](scales.tsv)
include punctuation in the token totals. Multiple source articles can still use
the same template, shorter fragments can recur and some linked displays are
selected by how easily the source annotation could be attached to a unique
occurrence. These test articles have appeared in earlier studies. The numbers
are descriptive counts on specified data.

## Commands

Python 3.12 or later, a C++20 compiler with OpenMP and a little-endian host are
required for the full [driver](run.py). Allow about 1 GiB of additional scratch
space after preparation. The largest separate calculation used about 19 million
KiB resident including mapped files. The recorded full letter subset pass took
367 seconds using eight threads and the full distance pass 208 seconds using
five. The initial projection calculation for letters at 10% took about twelve
minutes on one thread. The driver defaults to six threads on its parallel step.
Set `OMP_NUM_THREADS` to change this.

```sh
python3 -m unittest ai.training.allpairs.distinctions.test_views ai.training.allpairs.distinctions.test_orders ai.training.allpairs.distinctions.scope.test_scope
python3 -m ai.training.allpairs.distinctions.run
node ai/training/allpairs/distinctions/test_letters.mjs
```

To repeat individual steps, append `--step` and one name from this list.

1. `prepare` writes one request file per task.
2. `original` runs [the three projections](views.cpp) on reference scales 0 and
   1 plus scale 2 for destinations, as [planned](plan.md). It indexes the
   requested columns and prefixes of the two sides or their shared occurrences.
   It checks the implications of containment on each answer. [Report](report.py)
   checks the scales and depths. An [independent scan](audit.py) of all 493,127
   paragraphs at scale 0 checks the first twelve cases per task at every depth
   using the original spellings and links.
3. `subsets` runs [all 256 subsets](order.cpp) at all three scales for all three
   questions. The [order comparison](order.md) and the full-reference letter and
   distance runs are follow-ups. A bit denotes agreement with a particular
   column of the query. For one outcome, take the union of the observed
   agreement masks from all batches. Mark every subset of every observed mask.
   Each marked subset has a witness, and every subset with a witness is marked.
   No test label is used in this step of matching.
4. `census` runs the [product equality checks](factor.cpp) on entire reference
   samples without choosing test cases. At each depth count distinct left, right
   and interleaved prefixes. The extra check with `interior=1` excludes a row if
   any of the eight clues is missing, at every depth.
5. `check` runs [the combined report](sweep.py). The separate implementations
   agree byte for byte on all 2,308,735 original article, task, scale and depth
   records. [Small tests](test_orders.py) also enumerate the subsets explicitly,
   varying the batch size. [Other tests](test_views.py) compare every candidate
   with literal sets and show where the projections disagree.
6. `eight` [re-reads](eight.cpp) the complete raw `train.txt` using a
   [Unicode table derived from Python](eight.py). It checks the total paragraph
   and letter gap counts, counts every agreement mask for the five strongest
   examples and verifies actual test and training examples by paragraph address.
   [Each saved row](eight.tsv) identifies an exact match or the omission of one
   letter counted from the left. `same` and `other` count positions differing in
   **exactly** the named places. For a total with one clue unconstrained, add
   the exact matches. In [masks.tsv](masks.tsv) the least significant bit
   represents the leftmost surrounding letter, increasing to the right and
   skipping the fixed central pair. The [offline page](letters.html) embeds
   those counts. Its [Node test](test_letters.mjs) checks all 1,280 views by
   direct summation.
7. `scope` [refines exact text groups](scope/scope.cpp),
   [rereads all paragraph conflicts](scope/other.py) and
   [compares coordinates](scope/coordinates.py). See the
   [component design](scope/plan.md), [second test](scope/other.md) and
   [coordinate follow-up](scope/coordinates.md). For each destination comparison
   an article counts at most once per group. Eight rearrangements use Python's
   `Random(20261231)` in recorded group order, articles ordered by ordinal.
   Identical article sets can be merged. A column needs at least three members
   to describe a class with three members or to supply two other articles to a
   query. [Tests](scope/test_scope.py) independently regroup every radius,
   enumerate intersections and actually hide each article in all 729 assignments
   of three labels to six instances.

## Reading the files

- [Original sizes](sizes.tsv), [original counts](measurements.tsv),
  [additional runs](additional.tsv) and [all orders](orders.tsv) use scale 0 for
  about 1%, 1 for about 10% and 2 for all reference articles. `all` uses every
  eligible query. `ambiguous` requires multiple recorded outcomes at the center
  at the current scale. `fixed` uses ambiguity at scale 0. The additional
  `interior` and `distinct` panels restrict current ambiguity to fully present
  flanks and the first article per visible input, respectively.
- `answers` sums set sizes. `retains` counts sets containing the test outcome.
  `extra_over_joint` sums the excess cardinality over Joint. `narrows` and
  `loses_actual` count strict reductions and losses of the true answer when
  moving to Joint. In the projection tables this comparison uses the same depth.
  In the order table it uses all eight positions. `pooled_only`, `joint_only`
  and `both_directions` count queries with a nonempty difference in each
  direction or both between Pooled and Joint **one level shallower**. Read these
  three only on Pooled rows with depth above zero.
- For full Joint sole correct cases, `first_sufficient` counts where that order
  first suffices, `min_one_subset` where one subset of that size first suffices
  and `unique_subset` where only one such minimum subset exists.
  `needs_more_together` counts the cases at their first sufficient order where
  the minimum single subset is larger.
- [Product equalities](factor.tsv) count groups by center and outcome. A
  `varied` column requires variation on each side.
  [Article totals](scope/scope.tsv) distinguish every repeated group from groups
  spanning articles. [Other paragraphs](scope/other.tsv) and
  [coordinates](scope/coordinates.tsv) use permutation 0 for real labels. `one3`
  and `joint3` count class sets describable with one and arbitrary conditions
  with at least three members inside and outside the class. Suffix 10 increases
  both requirements to ten. `supported` requires the true destination in at
  least two other articles.
- The per-article files and conflict members stay under
  `tmp/symbols/allpairs/distinctions/`. The driver checks
  [original digests](records.sha256), [subset digests](sweep.sha256),
  [conflict membership](scope/members.sha256) and all saved reports on rerun.
