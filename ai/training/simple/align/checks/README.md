# Can we reconstruct the choices independently?

The [paired openings](../../../corpus/simple/plan.md) have corresponding line
numbers in the two source files. An accidental reuse of that correspondence
would make the [identification task](../plan.md) trivial. We checked the
predictions after they were sealed. A second program could reproduce all the
sampled choices from the words in the two shuffled editions.

## Independent reconstruction

The [original protocol](plan.md) specifies the selection before reading the
observations. For each edition separately, [read the original text](spelling.py)
and reconstruct the permutation, then compare **all** public positions against
their expected printed forms. The hash permutation uses different prefixes for
English and Simple. Every article occupies one place, including articles with
empty introductions. The order settles ties. The files identifying original rows
stay separate from the public positions.

[Count with actual spellings](ground.py). For every single spelling or adjacent
pair in the sampled questions, gather every paragraph in the entire alternative
pool that contains it, including the questions from the other title group. A
repeated spelling counts once in one paragraph. Require between one and 64
observations in each edition to propose a candidate. For every proposed
candidate, intersect the original spelling sets and examine signed displacements
among first occurrences and their reflected control.

[Check the sealed decisions](verify.py) against the rebuilt ones. For each
sampled search, compare the proposed count, all 14 top scores, all 14 tie counts
and all 14 chosen addresses. These include abstentions. A reverse check uses the
independently recomputed answer if both its endpoints were sampled. The export
check separately projects the sampled ranks and stored reverse choices to the
public row addresses. It checks every exported source address in its original
order.

## Results of the reconstruction

Each run sampled 96 questions in each direction from each cohort, then repeated
the 384 questions with the opening mask. This makes 768 queries and 10,752
method decisions per run. Every sampled decision agreed, including the choices
among ties. Every input position and every sampled export also agreed.

| Run                                         |                            Positions checked | Proposed comparisons | Decisions tied | Abstentions | Sampled exports |
| ------------------------------------------- | -------------------------------------------: | -------------------: | -------------: | ----------: | --------------: |
| [Training](results/train.replay.tsv)        |     [17,320,608](results/train.coverage.tsv) |              104,660 |          1,088 |       2,592 |             768 |
| [Calibration](results/calibrate.replay.tsv) | [18,315,219](results/calibrate.coverage.tsv) |              101,307 |          1,035 |       2,833 |             576 |
| [Development](results/dev.replay.tsv)       |       [17,529,389](results/dev.coverage.tsv) |              110,733 |          1,079 |       2,515 |             576 |

The position totals include all training alternatives in each later split. The
proposed comparisons sum the numbers of candidates across sampled queries. The
tied and abstaining counts include all 14 methods. For example, the hidden
search removes all capitalized and numeric evidence. Those controls always
abstain. The exported samples cover three Simple-to-English files in each run
and both English-to-Simple files released for the
[exchange study](../../mobility/) on training. The samples share inputs and
candidates, so the 10,752 decisions per run are dependent observations.

How small a discrepancy could this miss? If the hash order acted like a uniform
sample within one direction and cohort, a defect fixed in advance affecting at
least 3.1% of its rows would escape all 96 checks with probability at most
`0.969^96`, about 4.9%. Each draw without replacement after a miss leaves a
larger fraction of defective rows. For a 1% problem the corresponding bound is
about 38%. These examples give the scale of a sample of 96. The deterministic
order supplies no guarantee against a defect related to that order, or against
the two programs sharing the same misconception.

## What masking can reveal

Spelling comparison folds case. The visible search accepts a token containing at
least one alphanumeric character. An internal apostrophe can survive. Standalone
punctuation never contributes a Mass, but leaves a position between neighboring
tokens. A gap cannot supply an adjacent pair.

The hidden search keeps only entirely alphabetic lowercase tokens. It also
suppresses the first four original positions and **every later recurrence** of
their folded spellings in the paragraph. In training, the recurrence rule
removed another 301,553 of 5,353,301 lowercase alphabetic suffix occurrences in
English (5.63%) and 238,846 of 3,688,377 in Simple (6.48%). This affected 75,579
English and 78,128 Simple introductions out of 171,811 in each edition. A match
never receives credit for two omitted words. An opening can still determine
which words in the suffix are available and how many paragraphs contain them.
Punctuation, numbers and names can change the distances between the residual
words. Lowercase names can remain.

The [suffix comparison](suffix/) tests each of these omissions separately. It
can also detect changes due entirely to decisions about other paragraphs.

Adding new rows changes the admission ceiling too. We therefore asked whether
shared origins could have qualified if **only training rows set the 64-per-side
limit**. A candidate still needs a positive match in the actual pool. In
calibration 162 of the 768 sampled searches lost at least one possible origin to
the extra rows. Four hidden searches lost all routes to the corresponding
paragraph. In development 82 of the 768 lost an origin and none lost the last
route. An origin in the replay can lead to any candidate, including an unrelated
one. The counts alone do not determine which answer the search would give with
another ceiling.

## Linked pairs across the whole split

These observations motivated a [further check](counterpart.md). For every pair
in each scored split the [second pass](counterpart.py) independently recomputes
the 14 scores of the corresponding pair, including zeros, and checks the scoring
key. It reconstructs all counts for each complete cohort, direction, projection
and method from the sealed choices. This includes how many reciprocal winners
return uniquely and how much credit remains if an answer tied with `k` total
alternatives earns `1/k`. The whole-split pass relies on the published winning
scores and tie counts. Only the sampled replay reruns the search for alternative
winners.

All 5,142,480 corresponding-pair scores across the three runs agreed, and all
336 complete cohort reports agreed. The linked scores use one calculation per
pair, projection and method. Both search directions use that same score.

Count pairs that share at least one spelling after projection, then ask how many
share a one-word or two-word origin appearing in at most 64 paragraphs per side.
Vary the paragraphs contributing to the ceiling. "One pair added" means adding
just the two paragraphs being compared to the training pool, with each counted
once. "All" uses the actual search pool.

| Run                                              | Projection |   Pairs | Common spelling | Training only | One pair added |     All |
| ------------------------------------------------ | ---------- | ------: | --------------: | ------------: | -------------: | ------: |
| [Training](results/train.counterpart.tsv)        | Visible    | 171,811 |         171,538 |       168,165 |        168,165 | 168,165 |
| [Training](results/train.counterpart.tsv)        | Hidden     | 171,811 |         168,432 |        66,687 |         66,687 |  66,687 |
| [Calibration](results/calibrate.counterpart.tsv) | Visible    |   9,833 |           9,816 |         9,635 |          9,632 |   9,627 |
| [Calibration](results/calibrate.counterpart.tsv) | Hidden     |   9,833 |           9,655 |         3,914 |          3,900 |   3,865 |
| [Development](results/dev.counterpart.tsv)       | Visible    |   2,016 |           2,011 |         1,975 |          1,975 |   1,975 |
| [Development](results/dev.counterpart.tsv)       | Hidden     |   2,016 |           1,985 |           843 |            841 |     839 |

Of 9,833 calibration pairs, adding the two compared paragraphs closed the last
route for 14 hidden pairs. Adding all the other incoming rows then closed it for
another 35. Most of the restriction already came from frequencies in training.
More than half the pairs shared words after masking yet failed to share a single
qualifying origin. The development sample missed a small effect that the full
check caught. Four of 2,016 hidden pairs lost their last route as the pool grew.

The order of this accounting matters. If the other calibration rows enter first,
adding the compared pair **last** closes the final route in 12 hidden cases,
recorded as `closed_by_self`. Starting from training plus the compared pair and
adding the other rows yields `closed_by_others`. The two counts can overlap.
These structural checks use the known correspondence after prediction. They do
not tell us which competing alternative would win.

## Reciprocity

In training, none of the independently selected source questions picked a
destination in the sample of the opposite edition. A
[follow-up check](reverse.md) uses the actual selected destinations as extra
questions and [replays the reverse choices](reverse.py) from the original words.
The new rows depend on the original choices. They help verify returns on
specific links. Reusing those rows as an independent sample of accuracy would
favor the more popular destinations.

## Reproduction

Run from the repository root. The planted checks use Python 3.12 or later and a
C++20 compiler. They exercise independent permutations, renumbered spellings,
changed masked symbols, omitted positions, truncation, ties, repeated rows,
input and output corruption and the 64-to-65 change. The raw replay uses the
standard library and the existing outputs of the [alignment search](../). Run
the [search, export and score steps](../direct.md) there first.

```sh
checks=ai/training/simple/align/checks
sha256sum -c "$checks/before.sha256" "$checks/frozen.sha256"
sha256sum -c "$checks/extension.sha256" "$checks/validation.sha256"
sha256sum -c "$checks/return-plan.sha256" "$checks/reverse.sha256"
python3 -m unittest ai.training.simple.align.checks.test_ground \
    ai.training.simple.align.checks.test_counterpart \
    ai.training.simple.align.checks.test_reverse
for split in train calibrate dev
do
    python3 -m ai.training.simple.align.checks.verify "$split"
    python3 -m ai.training.simple.align.checks.counterpart "$split"
    python3 -m ai.training.simple.align.checks.reverse "$split"
    for file in "$checks/results/$split".*.tsv
    do
        cmp "$file" "tmp/symbols/simple/align/checks/${file##*/}"
    done
done
```

The replay writes aggregate counts in `tmp/symbols/simple/align/checks/`.
Compare the corresponding files against [the recorded tables](results/). The
checks establish consistency with the specified observations. Individual article
links can still be imperfect. The supplied sets contain counterparts for one
another and the results alone do not establish interchangeability of words or
identity of Meaning.
