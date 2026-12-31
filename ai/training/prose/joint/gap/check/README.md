# Audit of one differing position

The [study plan](../plan.md) lets a single earlier Mass differ while keeping the
relative positions of the others. This is one way to use
[alignment of Collections](../../../../../symbols.md#alignment-of-collections).
We checked which training occurrences can vote, how the writer combines them,
and how often the search budget prevents an answer.

## Pilot verification

The [pilot](../../../files.md) uses 924,865 training Masses and 75,452
development openings. [Python](replay.py) rebuilds the vocabulary, physical
positions and one-, two- and three-Mass intervals from the two plain paragraph
files. It recomputes the longest literal width W, compares **every disjoint pair
of intervals** inside successive minimum lengths and checks the cost and
positions of the pair actually used. An absent interval costs zero.

For each possible place of the difference, the audit takes the least frequent
short interval excluding that place. Every valid placement must include that
interval. We check every occurrence against the rest of the ending, require a
real difference inside the paragraph, and extend backward until Start, a second
difference or the beginning of the opening. The [C++ probe](capture.cpp) exposes
the writer's own choices and every site before voting. There were **zero
missing, extra or duplicated sites**. All 590 placements found through both
chosen intervals contributed once. Repeated text at different physical locations
still has separate votes.

| Check                                          |             Pilot count |
| ---------------------------------------------- | ----------------------: |
| Searches admitted                              |                  68,534 |
| Combined training visits for the two intervals |               4,984,374 |
| Valid placements, counted across openings      |               1,104,153 |
| Placements extending beyond 32 positions       |                     197 |
| Openings with at least one ballot              |                  30,625 |
| Outside / inside / last free ballots           | 16,804 / 4,674 / 16,043 |
| Main / longest first ballots                   |         19,938 / 19,938 |

Python counts votes in training order, first by full continuation, then by
repeatedly filtering to the winning column. Every field of all five decisions
agreed, including the winning training addresses and tie flags. Across the
nonempty decisions, 30,857 had a whole tie and 17,614 a first-column tie. An
immediate End won 2,728 whole and 2,440 column votes. End is a choice, whereas a
missing ballot makes no assignment.

[The policy check](policies.py) recovers all 15 rules in each of two modes. All
30 complete files and all 30 lists of changes against the literal control
matched private runs of [the emitter](../emit.cpp) byte for byte. The two saved
primary outputs also agree with [the uncapped replay](bounds.py) after the
search condition is reapplied. Firm column assigned 12,603 replies, 8,674
differing from One somewhere in the six positions. Main whole assigned 19,938
replies, 14,266 differing. A difference later in a continuation need not affect
the first Mass.

[The prefix check](challenge.py) takes every 53rd cut starting at zero, makes
each visible prefix a paragraph of its own in reverse sample order, and reverses
the ID order of unseen Masses above the training vocabulary. Each new paragraph
stops immediately or receives seven alternating known and unseen decoys. Only
literal widths are supplied to the writer. One worker and two workers
respectively reproduced every lower length and ballot on all 83,414 shared
prefix steps per condition, representing 45,976 distinct original cuts. This
checks sensitivity to right context, row order and unseen numbering on those
openings.

## What the budget loses

Starting every search at W+2 without a visit or length ceiling found 71,439,187
placements. These include last-position differences used only in some controls.
The bounded search kept 1.55% of placements, 87.3% of Main assignments and 82.9%
of Firm assignments. It omitted at least one placement on 6,559 openings and
every placement on 3,723. The budget affects coverage. Whenever it leaves any
qualifying placement in a ballot, **all its longest placements survive**, since
the budget imposes a common lower length. Thus the winning votes are unchanged
on every retained ballot.

| First eligible length                    |   Cuts | Main lost | Firm lost |
| ---------------------------------------- | -----: | --------: | --------: |
| W+2 fits                                 | 62,124 |         0 |         0 |
| Need a longer ending to fit 1,024 visits |  6,410 |     2,751 |     2,455 |
| Still too costly                         |    111 |        65 |        61 |
| W+2 exceeds 32, enough visible positions |    219 |        84 |        83 |
| Too little visible text for W+2          |  6,588 |         0 |         0 |
| Total                                    | 75,452 |     2,900 |     2,599 |

Of 3,048,090 placements preserving the last Mass, 211,836 survived. To see
whether the omitted answers were useful, we scored them only after
reconstructing all pilot replies. A gain agrees with the author where the
corresponding One vote missed. A loss does the reverse. A first position
includes End. A six requires six real positions to remain. Differences below are
measured over the horizon being scored.

| Pilot comparison          | Assigned | Eligible | Different | Gains | Losses |
| ------------------------- | -------: | -------: | --------: | ----: | -----: |
| Firm retained, first Mass |   12,603 |   12,603 |     6,102 |   934 |    678 |
| Firm omitted, first Mass  |    2,599 |    2,599 |     1,265 |    84 |     70 |
| Main retained, six Masses |   19,938 |   17,288 |    12,759 |   318 |     36 |
| Main omitted, six Masses  |    2,900 |    2,626 |     2,256 |     4 |      0 |

On this small rehearsal, lifting both limits added 14 net first matches and four
net sixes. These totals describe a corpus used in design, with many overlapping
cuts from the same paragraphs. They cannot establish the cost or predictive
effect of lifting the limits on the much larger index.

[The separate score replay](score.py) reproduced all 78 pilot groups and their
paired counts, including article signs and the largest article effects. It
rebuilds the [One and Three controls](panels.py) directly from paragraphs and
article IDs. Three requires a matching ending in three different articles. The
paragraph screen checks exact overlap on the shorter of 32 positions and the
whole paragraph. The join screen asks whether the five visible Masses followed
by the **author's** next Mass ever appeared together in training. For sixes,
first-page and first-change counts in this study use the first eligible event
with six real positions remaining.

## Numeric sample

[The separate reader](sample.py) uses the common position tables and addresses
the index by binary search on pairs of preceding IDs. It checks the saved
literal width against a real witness and searches for an extension one Mass
longer. As on the raw pilot, it tries every disjoint pair of intervals at each
eligible minimum length. It groups possible differences by the least frequent
surviving interval and rechecks each candidate against the complete visible
ending. It compares the five decision records and optionally the assigned
replies and sparse changes against the stored One vote. This reader shares the
training postings and literal control file. The plain text audit above checks
those dependencies on the pilot.

The reader reproduced all 75,452 pilot openings, including both primary files
and their sparse changes. The development sample takes request numbers starting
at 421 with stride 4,093, independently of their assigned replies and outcomes.

The development audit reproduced the search minimum and all five saved ballots
or their absence on **8,427 of 34,488,176 openings**. No discrepancies appeared
in either primary output or its sparse changes. The following counts are from
the systematic sample.

| Development audit                           |           Count |
| ------------------------------------------- | --------------: |
| W+2 fits / only a longer ending fits        |   3,926 / 3,494 |
| Still too costly / W+2 above 32 / too short |  146 / 68 / 793 |
| Reconstructed placements                    |          40,092 |
| Requests with at least one active ballot    |           1,863 |
| Outside / inside / last free ballots        | 907 / 600 / 756 |
| Main / longest first ballots                |   1,341 / 1,341 |
| Firm assignments / changes from One         |       910 / 683 |
| Main assignments / changes from One         |   1,341 / 1,003 |

The numeric audit compares saved decisions. Only the pilot probe also exports
the writer's full list of discarded and retained candidates. The development
check maps the large shared files read-only and touched about 22 GiB of mapped
pages on this run.

## Reproduction

Run at the repository root with Python 3.12 or later, a little-endian system and
a C++20 compiler named `g++`. The small tests use generated rows. The other
checks use the [corpus and pilot](../../../literal/reproduce.md). Create the
shared pilot files only once.

```sh
python3 -m unittest ai.training.prose.joint.gap.check.test_replay ai.training.prose.joint.gap.check.test_panels
sha256sum -c ai/training/prose/joint/gap/before.sha256
python3 -m ai.training.prose.pilot
python3 -m ai.training.prose.literal.write dev --pilot
python3 -m ai.training.prose.overlap.run dev --pilot
python3 -m ai.training.prose.joint.gap.run write dev --pilot
python3 -m ai.training.prose.joint.gap.run emit dev --pilot
python3 -m ai.training.prose.joint.gap.run emit dev --pilot --whole
python3 -m ai.training.prose.joint.review dev --pilot --gap
sha256sum -c ai/training/prose/joint/gap/check/pilot.sha256
python3 -m ai.training.prose.joint.gap.check.replay
python3 -m ai.training.prose.joint.gap.check.policies
python3 -m ai.training.prose.joint.gap.check.challenge
python3 -m ai.training.prose.joint.gap.check.bounds
python3 -m ai.training.prose.joint.gap.check.score
python3 -m ai.training.prose.joint.gap.check.sample pilot firm.column main.whole
```

After the corresponding development files are available, repeat the numeric
audit from the repository root.

```sh
python3 -m ai.training.prose.joint.gap.check.sample dev firm.column main.whole
```
