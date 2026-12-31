# Can a corrected alignment teach the writer which words to skip?

**Yes for some words. The effect on open writing was small and fragile.** After
reassigning ambiguous initials, we counted omissions again. On the shared test
articles the new marks recovered 59 more spellings when told a short form
followed. They gave only four more exact two-position continuations after all
406,365 opening parentheses. Removing the changes involving one word,
`Foundation`, reverses that small gain. A simpler assignment rule gave six more
open matches than the full revision.

## What the writer learned

In `( S )`, the short form `S` is one token of two to seven ASCII capitals. A
possible projection reads those letters from the initials of selected words in
the ten positions before `(`, in order. The immediate neighbor must supply the
last letter. The signs record the initial case, a distinct mark for likely
omissions, other characters and paragraph padding.

Consider `National Aeronautics and Space Administration ( NASA )`. Reading
backward, both `and` and `Aeronautics` can supply A. They yield the same Mass,
but they teach different lessons about which words occupy the gap. Across the
training data, the nearest-first reading retained `Aeronautics` 312 times and
skipped it 768 times inside aligned intervals. Reassigning ambiguous positions
from the other half of the articles retained it 1,080 times and skipped it zero
times.

The [plan](plan.md) tests one more step of the reciprocal process in
[Similarity from Symbols](../../../../symbols.md). Use the revised alignments to
infer which words share a positional property. Then group rows by that property
and see whether the grouping helps construct the next Mass. A word gets a
distinct sign if it was omitted at least ten times and more often omitted than
retained. Only ASCII letter initials affect the signs.

- **Near** reads backward through the closest available initials.
- **Keep** favors words outside the omission set inferred from unique
  alignments.
- **Cross** uses unique alignments from the opposite half of the training
  articles to assign ambiguous ones. See the [alignment plan](../plan.md).

Cross changed 32,417 of 1,481,975 training assignments. Recounting removed 44 of
Near's 419 effective marks and added 25 others. This changed at least one of
eight signs in 48,980 aligned rows and 675,635 of the **40,287,470** training
openings. Keep changed 30,838 assignments and ended with 409 effective marks.
The [recount](recount.cpp) reproduced both original unrestricted columns
exactly. The [scorer](score.py) also checked every opening against all three
writers with Near's signs.

## Does it predict actual omissions?

Test each interior word with an ASCII initial where the abbreviation has exactly
one legal projection. A marked word predicts omission. On the
[test articles](test.txt), Cross changed just 14 of 21,648 predictions across
seven words, gaining ten and losing four. It tied Keep at 20,972 correct. Five
gains involved `Foundation`.

A small [development check](dev.txt) motivated a larger
[training-only check](disjoint-plan.md). Each quarter learned its own sets and
predicted only on the quarter that excluded its articles and short-form labels.
Each eligible target position was checked once. Repeated passages and shared
parts of longer names can remain. The last column retains just the first trial
per word and short spelling.

| Omission rule           | Correct of 2,124,294 | Correct of 533,023 distinct pairs |
| ----------------------- | -------------------: | --------------------------------: |
| Lowercase initial       |            1,906,661 |                           465,914 |
| Near                    |            2,036,985 |                           498,815 |
| Unique alignments alone |            2,037,967 |                           499,079 |
| Keep                    |            2,038,405 |                           499,372 |
| Cross                   |            2,038,470 |                           499,331 |

[Cross gained 1,649 and lost 164](disjoint.txt) against Near. All four groups
favored it. Against Keep it won 467 and lost 402. Each method led in two groups
and Cross trailed by 41 after removing repeated pairs. These results favor
revising the nearest choices. They give little reason to prefer the more
elaborate revision over Keep. A unique projection can still be accidental. These
tests address letter positions and leave identity of Meaning unresolved.

### Do readers see the same contributions?

A [post hoc check](readers.txt) uses the parent's
[blind readings](../readers.md) on ambiguous cases. Of 2,434 sampled spellings,
59 had no definite agreement on contributing words and seven agreements omitted
the required final position. The 2,368 remaining agreements supplied 4,615
interior positions with ASCII initials. Cross gained 24 and lost one against
Near. All 22 instances where Cross removed a mark appeared as contributions in
the agreed reading, including seven instances of `Foundation`.

In 965 of the 4,615 positions another legal projection spanned that word and
reversed its contribution. Near matched 912, Keep matched 933, and Cross
matched 935. Cross gained 23 and lost none against Near. The two AI readers saw
the short spelling and may share biases and prior knowledge. These scores
evaluate the plausibility of the omission marks on ambiguous names. No reader
judgment supplied a training observation.

## What happens during writing?

The [original writer](../../plan.md) compares the occurrence share of the
leading pattern of letter positions with that of the leading literal answer.
Prefer adds a separate check using other occurrences of the preceding word. The
first column of numbers below uses the known short-form diagnostic. The other
columns use only the prefix through `(` and count exact continuations across all
test openings. The positions and marks were varied independently.

| Assigned positions | Omission marks | Given form of 25,699 | Next token, Prefer | Next pair, Prefer |
| ------------------ | -------------- | -------------------: | -----------------: | ----------------: |
| Near               | Near           |               12,973 |             93,832 |            77,899 |
| Near               | Cross          |               13,024 |             93,827 |            77,904 |
| Keep               | Near           |               12,988 |             93,835 |            77,901 |
| Keep               | Keep           |               13,035 |             93,845 |            77,911 |
| Cross              | Near           |               12,982 |             93,835 |            77,901 |
| Cross              | Cross          |               13,041 |             93,831 |            77,905 |

The main comparison is the last row against the one above it. The conditional
spelling task gained 84 and lost 25. Of 1,145 changed open pairs, **30 improved
and 26 worsened**, on 30 and 26 different pages. There were 11 extra hits on
actual short forms and seven fewer elsewhere. Development had gained 14 pairs.
The test result is about one extra exact pair per 100,000 openings.

| What changed in the test pair | Changed | Gained | Lost |
| ----------------------------- | ------: | -----: | ---: |
| Different letters written     |      23 |      6 |    1 |
| Began writing initials        |     151 |     20 |   10 |
| Stopped writing initials      |      76 |      2 |    7 |
| Changed literal fallback      |     895 |      2 |    8 |

Keeping the original literal fallback gave a net gain of ten pairs. Without
Prefer's extra check, recounting gained 17 pairs. At one position, Prefer lost
four after recounting. At two positions it made 921 proposals absent from
training after folding case, up from 893. Both writers got 70 of the 456 actual
examples right. The [full tables](test.txt) include all nine combinations, the
fixed fallback controls labeled `old`, and `pair.fixed` using the original
trigger of each assignment.

## Why a better spelling may leave the text unchanged

The [traces](trace.txt) below were selected **after scoring** from the
[2023 English Wikipedia snapshot](../../../corpus/articles/README.md). Links
identify the articles by page ID. Examples are credited to Wikipedia
contributors under [CC BY-SA](https://creativecommons.org/licenses/by-sa/4.0/).

- [NASA](https://en.wikipedia.org/?curid=4079196) changed from proposed `NSA` to
  `NASA`. Literal already supplied `NASA )` with 593 of 618 observations. Both
  open writers kept it.
- [Assassination and Archives Research Center](https://en.wikipedia.org/?curid=4714713)
  changed from `ARC )` to the author's `AARC )` when `Archives` lost its
  omission mark.
  [Malaysian Red Crescent Society](https://en.wikipedia.org/?curid=73649911)
  went the other way. Marking `Crescent` changed a correct `MRCS )` to `MRS )`.
- The same prefix signs can receive different support. In
  [one opening](https://en.wikipedia.org/?curid=4913016), the projected letters
  `BBWO` had 57 witnesses both times. Other training rows left that column, so
  its denominator fell from 120 to 79. The share overtook the correct literal
  `LWO )` at 13 of 22. Across 795 changed pairs with unchanged visible signs the
  revision lost four on balance.
- Where the signs did change, 29 changed pairs included a changed mark on
  `Foundation`. Those gained nine and lost two. Excluding these 29 leaves a net
  loss of three across the other openings.

## Reproduction

Run from the repository root after the [parent study](../plan.md) has produced
its alignments, training cells and both writing files. The Bash step needs G++
with C++20 and GNU sort. Temporary material goes under
`tmp/symbols/initial-realign/marks/`. The plans and
[pretest code hashes](before.sha256) precede test scoring. The traces, reader
check and unit tests were added afterward. The reader check requires the
parent's `ratings.tsv`. A fresh run with a different Python hash seed reproduced
every material hash and result table exactly.

```bash
root=ai/training/initials/realign/marks
method=ai.training.initials.realign.marks
work=tmp/symbols/initial-realign/marks
sha256sum -c "$root/plan.sha256" "$root/disjoint-plan.sha256" "$root/before.sha256"
python3 -m unittest "$method.test_marks"
python3 -m "$method.assign"
bash "$root/recount.sh"
python3 -m "$method.disjoint" > "$work/disjoint.txt"
for split in dev test; do python3 -m "$method.write" "$split"; done
sha256sum -c "$root/material.sha256"
for split in dev test; do
    python3 -m "$method.score" "$split" > "$work/$split.txt"
    python3 -m "$method.interior" "$split" >> "$work/$split.txt"
    cmp "$root/$split.txt" "$work/$split.txt"
done
python3 -m "$method.trace" > "$work/trace.txt"
cmp "$root/trace.txt" "$work/trace.txt"
cmp "$root/disjoint.txt" "$work/disjoint.txt"
python3 -m "$method.readers" > "$work/readers.txt"
cmp "$root/readers.txt" "$work/readers.txt"
```
