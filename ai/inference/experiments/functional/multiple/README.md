# Discovering which function to use for each pair

We tested whether a program could find both the formulas and the parts of a rank
list where each formula applies. Seven searches ran on the same 17
[development lists](../panel/) and on 24 new lists whose generators were
withheld from the teams fitting them.

On **18 of the 24 new lists**, the smallest description among the seven searches
improved when we allowed multiple functions. The other six were three
single-rule lists and three random lists. On the 17 earlier lists the best size
improved 14 times, but the total saving was just 0.47%. Several specialized
methods outside this comparison did much better on particular lists.

## An example of automatic discovery

In one new list each Entity was numbered from 0 through 767. The program
received the 294,528 ranks and the number of Entities. It discovered the
following rule for the rank minus one, with $a<b$.

| Condition                | Value                                  |
| ------------------------ | -------------------------------------- |
| Both numbers below 220   | Remainder of $a+b+1$ on division by 16 |
| Only the first below 220 | 13                                     |
| Both at least 220        | Remainder of $b-a$ on division by 16   |

The [region search](regions/) tried cuts along both rows and columns. It spent
**six bytes** on the two tests, nine on the functions and ten on the header.
That reproduced every rank without corrections. On another list it found a
boundary at 515. Neither boundary was supplied. When we scattered the groups
throughout the list, the [group search](clusters/) recovered both clean cases in
116 bytes each, including 96 bytes for the group labels.

The earlier [mixed word experiment](../panel/) supplied the division at 3,059.
On the same list the region search found 3,059 for itself. Its best unsplit
description cost 85,892 bytes. Splitting reduced this to 39,981 bytes, including
all 28,760 changes to accommodate the original word data. This comparison uses
the same coding options on both sides. Most of the difference from the earlier
104,548-byte result with a supplied division comes from how the corrections are
represented.

## Which searches helped?

For each method we compared a restricted version to a version allowed to choose
the best of that baseline and additional combinations. The searches do different
work and have different baselines. Every column counts parameters, selectors and
corrections. In all comparisons we allow the original packed list as a fallback.
A tie means no smaller file was found.

| Method                                     | What we allowed beyond the baseline                     | Smaller on development lists, of 17 | Smaller on unseen lists, of 24 | Median percentage saved on unseen lists |
| ------------------------------------------ | ------------------------------------------------------- | ----------------------------------: | -----------------------------: | --------------------------------------: |
| [Rectangular regions](regions/)            | Learn cuts and fit separate rules                       |                                   4 |                              4 |                                   0.00% |
| [Groups of Entities](clusters/)            | Learn group labels and rules for pairs of groups        |                                   9 |                             12 |                                  19.01% |
| [Decision trees](tree/)                    | Branch on properties of the Entity numbers              |                                   8 |                             12 |                                  13.21% |
| [Functions for remaining errors](cascade/) | Add another predictor and choose where to switch        |                                   1 |                              7 |                                   0.00% |
| [Reusable rows](dictionary/)               | Choose among several previously decoded rows            |                                   6 |                              9 |                                   0.00% |
| [Algebraic combinations](algebra/)         | Combine two functions of learned numbers                |                                   6 |                              7 |                                   0.00% |
| [Adaptive prediction](adaptive/)           | Select or weight predictors using earlier decoded ranks |                                  16 |                             18 |                                   4.07% |

For each input, taking the minimum of the seven baselines and then the minimum
of the seven expanded searches gives the following totals.

| Inputs               | Best baseline per list, total bytes | Best with combinations, total bytes | Total saving | Median per-list saving |
| -------------------- | ----------------------------------: | ----------------------------------: | -----------: | ---------------------: |
| 17 development lists |                          16,231,973 |                          16,155,204 |        0.47% |                  1.97% |
| 24 unseen lists      |                             532,027 |                             502,939 |        5.47% |                 15.46% |

The [comparison](comparison.csv) is a comparison of separate programs. The
totals omit the shared readers and any outer format identifying which program to
run. A one-byte format tag per file would add 17 or 24 bytes to both sides
respectively. We measured storage. Sequential readers can require expansion of
the entire preceding stream. The experiments do not establish a fastest method,
feasibility at a million Entities, or a typical compression ratio across
naturally occurring universes.

The new cases include only three examples per family. They share rules and test
specific behaviors. They are not a random sample of independent real universes.
The six human image lists in the development set use the rounded four-bit
inputs. The [separate score experiment](distinct/) also tests the exact ordering
of the unrounded means.

## Accounting for the choice of function

Three findings affect how we would implement the search.

1. **Give the selector freedom where formulas agree.** On u112 one formula with
   corrections used 2,352 bytes. Switching to a second formula on errors took
   509 bytes. Letting either formula supply entries where both were right
   brought the same search down to 34 bytes. A separate decision tree needed 32.
   A more accurate first formula need not leave the simplest pattern of
   corrections.
2. **Measure what grouping alone buys.** On the digit list, learning groups
   while using one formula family with different parameters reduced 5,252,138
   bytes to 3,585,013. Switching families then reduced this to 3,544,666. On the
   original two word lists the decision tree gained space from separate local
   distributions for the errors. Using different arithmetic formulas added
   essentially nothing there.
3. **Try selection during decoding.** A reader that can compute the next choice
   from ranks it has already decoded needs no separate list of those choices.
   This helped frequently but usually modestly. Keep this option separate from
   indexes meant for immediate lookup.

A [controlled selection experiment](selector/) used two supplied functions and a
mixed target. One recovered bit per Entity cost 765 bytes and predicted all but
8,848 of the choices that mattered. When the choices were randomized, the labels
became overhead. The [prior-art review](literature/) describes related searches
for partitions, formulas, reusable rules and predictions.

## Additional tests

These experiments use more information about the functions we are looking for.
Their results are **excluded from the blind comparison**.

- [Graph records](graph/) and [word-vector scores](ordinal/) improved on the
  earlier archives of the two original word lists. The first models the links
  and exceptions together. The second adjusts a calculated score using earlier
  errors. We checked each decoded list byte for byte.

  | Input        | Earlier archive | Best in this study | Matched comparison                                                                                            |
  | ------------ | --------------: | -----------------: | ------------------------------------------------------------------------------------------------------------- |
  | Graph        |          37,588 |             20,859 | 25,526 when the same predictors encode links and corrections separately                                       |
  | Word vectors |       1,722,599 |          1,502,449 | 1,626,265 without the learned adjustment at the same precision, 1,568,017 for the best fixed predictor tested |

- [Switching between scores](distinct/) recovered 2,096,128 distinct ranks in 28
  bytes, including a three-byte selector. A single swap defeated the exact fit.
- We examined three of the difficult families **after** seeing their generators.
  [Periodic exceptions](periodic/) took 14 bytes per clean sparse list.
  [Hidden groups selecting two different rules](interaction/) took 872 bytes.
  [Taking the minimum of two hidden functions](overlap/) took 775 bytes. The
  searches recovered parameters and checked all ranks. They also ran on new
  seeds. These results show what a larger collection of candidate rules could
  add. They do not show that the blind searches discovered the families.

## Unseen inputs and reproduction

The [generator](generate.cpp) and [answer key](key.csv) specify the 24 inputs. I
generated them separately in a temporary directory. The seven teams received
numbered rank files and instructions to freeze their methods before evaluation.
The generator and key were kept outside their study directories until the
searches were frozen. This was a shared workspace, not a security boundary. The
authors knew the overall question and had examples of techniques we wanted to
test.

Each list has 768 Entities and occupies 147,274 bytes in the four-bit format.
Each row below describes three inputs. The formulas give rank minus one for
zero-based $a<b$. Take remainders modulo 16 unless stated otherwise.

| Key         | How we generated the test                                                                                                                                 |
| ----------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| cut         | Two consecutive groups. Sum plus an offset within the first, gap within the second, a constant between them.                                              |
| classes     | The same three rules with a random group per Entity.                                                                                                      |
| pairgate    | If the numbers disagree at a selected binary digit use their sum, otherwise their gap.                                                                    |
| sparse      | Start with the gap. In two periodic subsets apply the sum and a constant, in that order.                                                                  |
| interaction | Give each Entity two four-bit numbers and a group. Within groups add the first numbers. Between groups use the absolute difference of the second numbers. |
| superposed  | Take the smaller of the two expressions from the interaction case on every pair.                                                                          |
| single      | Sum plus an offset.                                                                                                                                       |
| noise       | Independent pseudorandom values.                                                                                                                          |

In the third cut and classes cases we altered about 1% of the outputs. These
synthetic completions have no word-file constraints. The generator was separate
from the 17 development inputs.

Prepare the [17 original inputs](../panel/#reproduction). Then from the
repository root run

```sh
d=ai/inference/experiments/functional/multiple
out=tmp/fc-multi
mkdir -p "$out/blind"
g++ -std=c++20 -O3 "$d/generate.cpp" -o "$out/gen"
"$out/gen" "$out/blind" > "$out/key.csv"
diff "$d/key.csv" "$out/key.csv"
```

Follow the reproduction instructions in each study for the fitted models. The
[comparison script](compare.py) reads the seven sets of saved results, checks
that they cover the same 41 files, and rebuilds the combined CSV.

```sh
python3 "$d/compare.py"
```
