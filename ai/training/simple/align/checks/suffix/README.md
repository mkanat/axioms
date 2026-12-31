# What is left in the suffix?

An introduction can repeat its main subject after the opening positions. The
[original hidden view](../../direct.md) suppresses those later spellings,
including lowercase ones. It also removes numbers, capitals and mixed spellings
everywhere. We tested how much of the change in paragraph recognition occurs at
each step. This follows a [separate plan](plan.md) written after examining the
original development and calibration observations.

## Same introductions, four views

| View    | Which positions can contribute?                                                           |
| ------- | ----------------------------------------------------------------------------------------- |
| Visible | Any word containing at least one alphanumeric character.                                  |
| Suffix  | The same words from original position five onwards.                                       |
| Lower   | Keep only alphabetic, lowercase words in that suffix.                                     |
| Hidden  | Also remove every recurrence of a folded spelling from the first four original positions. |

Case folding determines spelling equality in every view. Casing tests use the
original printed word. A removed position leaves a gap. A pair of adjacent
spellings must have been adjacent in print. All views read at most 96 positions.
The lowercase restriction excludes some ordinary words containing punctuation.
Some lowercase names and identifying details can remain.

[Build both intermediate views](project.py) at once by copying the unpaired
observations. Set the first four positions to zero, leave all spelling codes and
numeric and uppercase observations in the suffix unchanged, and permit lowercase
alphabetic repetitions in the suffix. This gives the ordinary search two new
inputs. The alternate folder's files named `visible` contain **Suffix**
decisions. Its `hidden` files contain **Lower** decisions. The original folders
are unchanged. The same search recomputes the proposals at every stage.

[Check the seals and then score](assess.py). The compact `layers.tsv` files use
the [original report columns](../../direct.md) for both **places** and **bag**.
The latter counts shared words among the same proposals. The `separate` subset
uses the original text to exclude prior training overlap, any common spelling
among the first four positions, a shared six-position sequence, missing openings
and identical clipped text.

The `effects.tsv` files pair each choice with the next one on the same question.
An abstention counts as a miss. A gain corrects a miss and a loss spoils a
success. The `different` column includes switching from one miss to another. The
`routes_opened` and `routes_closed` columns concern admission of the linked
counterpart to the search itself. They count any transition from no qualifying
origin to at least one, or vice versa.

The four exposure groups for **places** partition `all`. At that transition the
visible evidence in the linked pair changed in `neither` paragraph, in the
`question` alone, in the `counterpart` alone or in `both`. Empty groups have no
row. All these checks use corresponding identities for evaluation only, after
the two searches have issued every choice.

## How much recognition survives?

**Removing the first four positions leaves more than half the subjects
recognizable in both directions.** Keeping only alphabetic lowercase words in
that suffix produces another large loss. Suppressing repeated opening spellings
in the remaining suffix produces a much smaller net loss.

The columns count correct answers among all questions, including abstentions,
for the two title cohorts combined. Each row uses the same questions across all
four views. Simple and English identify the edition supplying a question.

| Run                                         | From    | Questions | Visible | Suffix | Lower | Hidden |
| ------------------------------------------- | ------- | --------: | ------: | -----: | ----: | -----: |
| [Calibration](results/calibrate/layers.tsv) | Simple  |     9,833 |   8,290 |  5,515 | 2,486 |  2,390 |
| Calibration                                 | English |     9,833 |   7,818 |  5,204 | 2,274 |  2,185 |
| [Development](results/dev/layers.tsv)       | Simple  |     2,016 |   1,709 |  1,191 |   558 |    532 |
| Development                                 | English |     2,016 |   1,626 |  1,133 |   528 |    499 |

Suffix still allows names, numbers and shared phrases. In the different-title
group it answered 134 of 221 development questions from Simple correctly. With
Hidden, 53 of 221 were correct. Among the 55 development pairs in the stricter
`separate` group across both cohorts, the Simple questions gave 19, 14, 8 and 4
correct answers respectively. The corresponding counts in calibration were 124,
84, 38 and 25 of 270. The evidence for recognizing subjects with very different
introductions is weaker.

On Hidden the shared-word control found 2,224 Simple-to-English links in
calibration and 495 in development, compared with 2,390 and 532 for the main
choice. Both methods use the same proposals, which can already depend on
adjacency. The main choice changes the count of distinctive agreements, their
rarity and the ordering of first occurrences together. These differences alone
cannot tell us how much order contributed.

## What the last restriction changes

On the Simple questions the [calibration changes](results/calibrate/effects.tsv)
from Lower to Hidden included 69 gains and 165 losses. The corresponding
[development changes](results/dev/effects.tsv) included 14 gains and 40 losses.
Many more choices changed than the net loss suggests.

| Run         | No change in either linked text | Different choice | Gains | Losses | Newly admitted links |
| ----------- | ------------------------------: | ---------------: | ----: | -----: | -------------------: |
| Calibration |                           4,121 |              164 |    16 |      2 |                   17 |
| Development |                             892 |               39 |     4 |      2 |                    4 |

This last table restricts the same Simple questions to pairs where **neither
paragraph lost a word** in that step. Some choices therefore changed solely
because of other paragraphs. A new admission in this subset has a specific
explanation. The corresponding paragraphs already shared an origin. Removing
occurrences in other paragraphs brought its counts on both sides within the
64-row ceiling. A changed final choice can also involve competitors gaining or
losing evidence or a change in how rare the shared origins are.

## Why an unchanged paragraph can gain a match

A [planted check](test_projection.py) puts the same short text `! ? . , abc` in
both editions. In each edition 64 other paragraphs contain `abc` near their
start. With 65 occurrences in different paragraphs the word alone cannot propose
a match under the 64-row ceiling. The first four positions of the two questions
contain only punctuation. After removing the first four positions of **all**
paragraphs, each of these questions keeps its sole lexical word. The 64 other
occurrences disappear. The word now proposes exactly the linked counterpart.

A gain can therefore come entirely from changes elsewhere in the candidate pool.
Removing words can change which alternatives the search sees and how many
paragraphs supply each piece of evidence. This test uses one sequence of
interventions. It does not isolate every interaction.

## Reproduction

Run the [original searches and scoring](../../direct.md) for the indicated
splits first. From the repository root, use Python 3.12 or later and a C++20
compiler. The small fixtures include a comparison where masking changes no
positions and the two runs agree byte for byte.

```sh
study=ai/training/simple/align
checks="$study/checks/suffix"
work=tmp/symbols/simple/align/checks/suffix
sha256sum -c "$study/direct.sha256" "$checks/before.sha256" "$checks/frozen.sha256"
python3 -m unittest ai.training.simple.align.checks.suffix.test_projection
for split in dev calibrate
do
    python3 -m ai.training.simple.align.checks.suffix.project "$split"
    python3 -m ai.training.simple.align.checks.suffix.assess "$split"
    for file in sealed.sha256 layers.tsv effects.tsv
    do
        cmp "$work/$split/$file" "$checks/results/$split/$file"
    done
done
```

The sealed digest covers the two replacement observation files, the private
counts of positions changed and all four decision files. Only the two
observation files go to the search. The comparison against the recorded
summaries uses exact counts and deterministic tie resolution in the original
permutations.
