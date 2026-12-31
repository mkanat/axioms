# Which written reply has the stronger joint observations?

The [first exchange](../../collections/README.md) tested assignments of genuine
replies. Here one opening is fixed and two actual writers disagree. One is
[the listed proposal](../development.md), the other its literal fallback. Every
relevant signed pair must have an observation for **each** proposal. Does asking
for three simultaneous Masses, one drawn from a Collection of two, favor the
better match to the author's continuation?

The [plan](plan.md) fixes the five writers and the comparisons. Each writer
keeps its earlier sample of up to 65,536 listed openings with at least five
visible Masses. Require six real positions for the author and both candidates.
Distinct replies can start alike. First-position questions require distinct
first proposals as well.

## How to read the comparisons

- **First** uses only the first proposed Mass. Each candidate already has an
  observation at the requested displacement relative to each of the five visible
  origins. Compare all ten ways of using two visible origins together with this
  Mass. Only one of the ten triples is contiguous.
- **Whole** requires the fifteen signed positions crossing the cut with a span
  of at most five steps. Ask about all forty triples crossing the cut at this
  span, including two contiguous. Each triple can have its own witness. A single
  triple always requires a single training occurrence with every specified
  displacement intact.
- **Author** compares the author's answer in turn with both distinct proposals.
  Require all interior and crossing pairs for each of the three, an unfamiliar
  author six of familiar Masses in a clear paragraph, and a literal alignment
  shorter than five. Here the author is a third candidate.

In the recorded counts, `preference` gives **issued / tied / fallback**. For
`word`, `prefix` and `exact`, the first two counts after the sample size give
how often the issued answer or its fallback, respectively, matched better. On
each of those rows the three preference columns then count **better / tied /
worse**, reversing the comparison whenever the fallback agreed better. The three
column headings indicate which observations were counted. The author comparisons
use **author / tied / alternative**. A tie counts half when computing
percentages. Always preferring the same writer can have a score above half if
that writer often agrees better.

## Development findings

**A stronger set of crossing triples did not generally identify the author's
answer.** It sometimes helped choose the next Mass when two literal alignments
were both plausible. It often preferred the literal fallback to a correct reply
that used the visible article.

The [complete counts](results/dev.txt) give each writer's sample separately. The
openings selected by different writers overlap. In these tables `one right`
counts trials in which exactly one of the two replies agrees with the author at
the tested length. Percentages give credit to the correct proposal on those
trials, with half credit for ties. `Issued` always chooses the listed answer.
Always choosing the fallback gets the remaining percentage. These are
comparisons given two proposals, conditional on an exact choice being available.

### First Mass

| Writer           | Eligible | One right | Issued | Contiguous |   Gaps | All ten |
| ---------------- | -------: | --------: | -----: | ---------: | -----: | ------: |
| Return           |    7,577 |     2,204 | 55.63% |     53.27% | 59.23% |  59.37% |
| History          |   18,758 |     7,351 | 76.49% |     47.06% | 46.82% |  45.84% |
| Opening          |   23,751 |     5,922 | 55.67% |     49.98% | 55.45% |  55.45% |
| Selective whole  |   11,615 |     4,732 | 80.75% |     49.45% | 47.26% |  47.21% |
| Selective column |    9,137 |     2,998 | 84.86% |     48.47% | 38.69% |  38.41% |

For example, on the return choices the contiguous question tied on 1,958 of
2,204. All ten together favored the correct answer 795 times, tied 1,027 times
and favored the error 382 times. On one opening per article the difference
between using all ten and always keeping that return narrowed to 57.79% versus
57.05% on 745 cases. The one-per-article sample is taken before imposing the
first-position conditions.

Restrict to alphabetic Masses in all five visible positions, both proposals and
the reference, requiring contiguous support in both. Now **only gaps can
distinguish them**. The return comparison gave 258 correct preferences, 287 ties
and 101 incorrect, or 62.15% against 52.94% for the issued answer. For opening,
the corresponding counts were 237, 855 and 75, or 56.94% against 51.41%. Such
evidence was much less useful for the article and selective return choices. The
gapped credit for history, selective whole and selective column was 43.48%,
47.55% and 38.48% on 1,197, 1,267 and 807 cases respectively.

### Six consecutive Masses

| Writer           | Eligible | One right | Issued | Contiguous |   Gaps | All forty |
| ---------------- | -------: | --------: | -----: | ---------: | -----: | --------: |
| Return           |   38,357 |     2,484 | 38.08% |     51.67% | 62.96% |    62.96% |
| History          |   13,623 |     1,622 | 94.70% |     46.12% | 25.15% |    25.15% |
| Opening          |   29,757 |       939 | 59.42% |     50.00% | 47.76% |    47.76% |
| Selective whole  |   35,326 |     5,309 | 83.18% |     49.62% | 38.27% |    38.27% |
| Selective column |   35,953 |     4,442 | 82.94% |     49.77% | 38.37% |    38.37% |

The strongest apparent result for a whole answer, 62.96% on returns, is close to
the 61.92% obtained simply by taking its fallback. Once both replies had all
twenty interior triples and both uninterrupted crossings, the gapped comparison
gave 50.98% on 714 cases, against 64.01% for keeping the return. The analogous
opening comparison gave 49.81% on 796 cases.

Allowing partial agreement does not reverse the main pattern. Among choices
where one reply recovered a longer uninterrupted prefix than the other, the
forty triples gave 56.22% credit to the better match on returns, 31.10% on
history, 52.25% on opening and 35.04% and 32.63% on the two selective returns.
Their corresponding numbers of trials were 5,418, 5,684, 7,176, 10,983 and
9,117.

### The same check when the author is available as a third candidate

Here require the two contiguous crossing triples and all four contiguous
interior triples in **every** candidate. All three candidates also have every
signed crossing and interior pair. Each row compares the same author answer with
two distinct alternatives. The scores give credit to the author.

| Writer           | Three choices | Against issued | Against fallback |
| ---------------- | ------------: | -------------: | ---------------: |
| Return           |         1,438 |         34.77% |           12.52% |
| History          |         1,342 |         41.73% |           13.41% |
| Opening          |         1,606 |         32.38% |           20.55% |
| Selective whole  |         1,227 |         44.09% |           19.03% |
| Selective column |         1,353 |         41.54% |           13.23% |

The opening comparison against the fallback yielded 201 wins for the author, 258
ties and 1,147 losses. This group deliberately requires an author six absent
from training. A literal fallback is already a training passage aligned with the
visible text, giving it a direct advantage on joint observations. A criterion
that can distinguish an author's continuation from one assigned to the wrong
opening can still reject it in favor of an especially familiar continuation.
These are different tests of a proposed use of Meaning.

## Checks

Use both the primary and the selective return [ledger batches](../README.md),
including their signed observations. The joint search uses the same
[three-position scanner](../../collections/observe.cpp) as the exchange. The
[audit](audit.py) reconstructs eligibility and verifies the two proposals, the
optional author, and each projected observation. It checks every positive
witness directly and compares the contiguous observations with one-site widths
where the corresponding author positions agree. For the full run, the
[compact verifier](bounded.py) invokes those checks and reads the three IDs by
[binary search](bounded.cpp) in the sorted file to reconstruct the projection
bits. This avoids building a second large dictionary in memory. The test with
all 60 bit flips checks each bit of one interior and crossing record
independently.

```bash
sha256sum --quiet -c ai/training/prose/overlap/replies/joint/before.sha256
python3 -m unittest ai.training.prose.overlap.replies.joint.test_joint
python3 -m ai.training.prose.overlap.replies.joint.run dev
python3 -m unittest ai.training.prose.overlap.replies.joint.test_bounded
python3 -m ai.training.prose.overlap.replies.joint.bounded dev
python3 -m ai.training.prose.overlap.replies.joint.report dev
python3 -m ai.training.prose.overlap.spot dev --joint
```

A [follow-up](depth/README.md) keeps the same two proposed first Masses and
extends the checked Collections to six positions. It includes separate
comparisons where an answer can be shorter than six.

The [Mobility comparison](mobility/README.md) uses the other offsets already
observed for a triple. It asks how much freedom one Mass has to move when the
other two stay fixed. The [directional check](directions.md) separates actual
gains and losses from an equally weighted comparison of the cases where each
writer was correct.

The [reader](directions.py) accepts any of the recorded depth or Mobility
reports and the names of the preference columns to compare. The first four
counts are all openings, issued only correct, rival only correct, and neither.
The next five fields report percentages. The last two are raw gains and losses.

```bash
p=ai/training/prose/overlap/replies/joint
python3 -m unittest ai.training.prose.overlap.replies.joint.test_directions
python3 -m ai.training.prose.overlap.replies.joint.directions "$p/depth/results/dev.txt" all2 all3 all4 all5 all6 --panel all
python3 -m ai.training.prose.overlap.replies.joint.directions "$p/depth/results/dev-matched.txt" near3 near4A near4B near4C near5 --panel all
python3 -m ai.training.prose.overlap.replies.joint.directions "$p/mobility/results/dev.txt" C_more Y_more X_more --panel strict
```
