# Can the text choose the witnesses?

[The first transfer experiment](transfer.md) gave the system the target word and
three other words. Here the target comes alone. Can we use the training
sentences to discover which other Masses to align on, and use their Mobility to
predict one new position for the target?

## Trial design

Use the pooled Brown and books training splits. Every alphabetic Mass with at
least 32 occurrences after folding case is a possible source. Test every such
Mass absent from the two [judgment lists](README.md). Their spellings serve only
to exclude earlier targets. This is an exploratory follow-up to results on the
same documents.

For each target, keep the three other words with greatest overlap in signed
immediate positions, including all ties for third. Also try joint frames and the
same two comparisons over equal numbers of observations. Use $k=32$ uniformly so
that every eligible source contributes on the same basis. Exclude zero overlaps.

Use the [recombination rule](transfer.md) to predict one new frame per target.
Compare the unrestricted prediction, the prediction requiring any training
symbol as a witness, and the prediction requiring one of the inferred sources in
that frame. Fall back to the unrestricted choice when a restriction leaves no
eligible pair. Score ties fractionally. Compare with replacing each inferred
source by a different word of the nearest available occurrence count, repeating
five times. Compare results on the same targets, counting even targets absent
from evaluation documents. Check the method on both development and test
documents without changing the rule.

## Observed results

There were 4,359 possible source words and 3,884 targets. Each method makes at
most one proposal per target. A confirmation is worth one point. A tie between
$m$ possible proposals with $h$ confirmations earns $h/m$. Each proposal has two
independently observed neighbors of the target. Their joint frame has never
occurred with the target in training.

To rank proposals, maximize the smaller of the two training counts for these
positions, then the larger. The **Available** column counts targets with a
proposal under the specified restriction before falling back. Five targets had
no unseen recombination at all. They receive no credit. **Better** and **Worse**
count target-level changes in test credit relative to using only the target.

| Required witness    | Available | Dev points | Test points | Better | Worse |
| ------------------- | --------: | ---------: | ----------: | -----: | ----: |
| None                |     3,879 |     158.81 |      177.79 |      0 |     0 |
| Any training symbol |     3,877 |     158.31 |      177.93 |      4 |     2 |
| Adjacent            |     3,862 |     208.00 |      202.12 |     97 |    72 |
| Adjacent-k          |     3,861 |     201.83 |      186.17 |     87 |    73 |
| Frame               |     3,844 |     201.12 |      226.58 |    117 |    59 |
| Frame-k             |     3,837 |     211.20 |      223.92 |    132 |    83 |

Requiring a specific Frame witness raised test confirmation from 4.58% to 5.83%.
It helped on both splits. The highest scoring method on development was Frame-k
and the highest on test was Frame. There is little here to distinguish those two
methods. Comparing immediate signed neighbors at equal numbers of uses lost much
of its development advantage on test.

## Control for the amount of evidence

Replace each inferred source with a distinct alternative, excluding the target
and all of its inferred sources. Take the nearest available number of
occurrences, preferring the smaller on an exact tie in distance. Sample
uniformly from the resulting group, in order of the initial ranking. Use five
runs with seeds 1 to 5. All other rules, including fallback, stay the same.

| Ranking    | Test points with inferred sources | Range for control sources |
| ---------- | --------------------------------: | ------------------------: |
| Adjacent   |                            202.12 |          151.87 to 171.00 |
| Adjacent-k |                            186.17 |          141.67 to 150.53 |
| Frame      |                            226.58 |          153.25 to 175.52 |
| Frame-k    |                            223.92 |          137.52 to 148.92 |

The selection of witnesses mattered. Requiring another training occurrence of
the proposed frame with any Mass at all changed little. Requiring the frame to
be attested with words of similar frequency to the inferred sources often made
things worse than ignoring witnesses.

## What the scores count

Only 2,444 test targets had any newly observed two-sided frame made from
previously observed neighbors. This is a ceiling on the test points attainable
by this particular recombination rule. The corresponding number on development
was 2,363. Many other new frames involve a neighbor never seen beside the target
in training.

Punctuation counts as a Mass here. To check its contribution, count only
confirmations with alphabetic Masses on both sides, retaining the original
choices and fractional tie credits. The target-only rule proposed 2,018.63 such
frames and earned 74.50 points. The Frame restriction proposed 1,635.47 and
earned 95.58. Some of the gain thus survived on alphabetic endpoints. The two
rules can choose different targets for these alphabetic proposals.

The three-source rule is exact up to ties and lack of evidence. Frame used
exactly three sources for 3,625 targets, more for 254 and fewer for five. Three
of those five had no positive overlap. Frame-k used exactly three for 3,875
targets. The frequency control matches each inferred set's size.

## Examples from the Frame comparison

- For `could`, the training observations included `it could` 114 times,
  `and could` 67 times and `could see` 118 times. Neither `it could see` nor
  `and could see` occurred. The strongest independent pairing was
  `it could see`. The three inferred witnesses were `can`, `would` and `should`.
  Training included `and can see` once. This permitted `and could see`, which
  appeared once in test. The original suggestion remained unconfirmed.
- For `Tuesday`, the inferred witnesses were `Sunday`, `Monday` and `Thursday`.
  The two proposals `on Tuesday and` and `on Tuesday by` tied. The first
  appeared in test, earning half a point.
- For `cup`, the inferred witnesses were `widow`, `thief` and `file`. They
  suggested `a cup .`, unconfirmed in test. Shared frames can reflect very
  general positions. They provide weak evidence for a particular conceptual
  interpretation in cases like this.

These examples illustrate a limited reciprocal step. Start from alignment by
Mass, identify words with similar Mobility, then use their occupied frames to
restrict a new combination of the target's own positions. This can work without
establishing the words' Meanings. Even a successful prediction can be a short
fragment that tells little about what should fill a blank in a particular
sentence.

## Reproduce

After [corpus preparation](../corpus/prepare.py), run from the repository root.

```bash
python3 -m ai.training.meaning.open_transfer --show could cup tuesday
```

[The script](open_transfer.py) uses an index from each observed column to other
rows containing it. This computes the same shared counts as direct pair
comparisons. The [tests](test_run.py) check both ordinary and equal-size
rankings against direct calculations on a small inventory.
