# Checking the second changed position

The [study](../plan.md) asks whether changing Y to X in an opening gives us
reason to change a later Z to F. All four are different. It finds other uses of
X and Y with the same intervening words B, where B differs from Q in the
opening. A central difficulty is that the donor supplies **Y Q Z** and the new
evidence supplies **X B F**. The proposed F can have the right position relative
to X without ever occurring after the actual Q.

## Independent rehearsal

The [replay](replay.py) numbers case-folded Masses from the pilot's plain
paragraphs and reads article equality from their source IDs. It rebuilds
training occurrences in physical order. Each eligible X occurrence gets one
vote, even when many Y occurrences can witness the required positions. Different
paragraphs of the same article cannot supply the two separate articles.
Punctuation is a Mass and a paragraph boundary terminates a search.

We accept the [previously checked donor](../../gap/check/) in the first
alignment. The [reader](pilot.py) extracts just its request number, alignment
length and column address, then rediscovers the displacement from the visible
prefix. There is no need to trust a single recorded distance when different
sites in the original vote disagreed about it.

| Rehearsal check                                                                                       | Records compared | Differences |
| ----------------------------------------------------------------------------------------------------- | ---------------: | ----------: |
| All 55 integers, including 11 ballots, earliest witnesses and four evidence flags per main comparison |           12,121 |           0 |
| Original displacement, all six reply positions including End padding                                  |            1,919 |           0 |
| Changed displacement, same check                                                                      |            1,584 |           0 |
| Paired result rows                                                                                    |              156 |           0 |
| All-opening result rows                                                                               |               12 |           0 |
| [Additional article counts](../pairing.md), 16 per opening                                            |            1,919 |           0 |
| Additional score rows                                                                                 |              322 |           0 |

The [score check](scores.py) takes the literal and joint replies as given. It
rechecks paragraph overlap, six-position novelty, spelling classes and whether X
Q occurred. It counts immediate End at the first position and requires six real
positions at the longer horizon. First-per-article groups take the first
assignment before testing that longer horizon. The
[additional check](pairing.py) recounts article sets in each direction,
excluding the initial donor article and intervening Q.

The [fixtures](test_replay.py) include the constructed Madrid and Lisbon
example, all 27 article assignments for one X and two possible Y witnesses,
different orderings, duplicated witnesses, frequency limits, tied counts,
collisions with the original words and paragraph boundaries.

## A further check on Q

[The additional design](signed.md) holds every offer fixed. For F to satisfy Q
separately, each Mass of Q must occur at its signed position before F somewhere
in training. A separate question asks for an entire Q F in one row. This follows
the
[paper's construction example](../../../../../symbols.md#using-sentence-matrixes-to-construct-sentences).
We chose the analysis after seeing the original rehearsal losses.

In the pilot all 1,919 principal offers had F at the correct distance from X by
construction. Here is a partition by the evidence from Q. Each score is an exact
next position including End. The two middle rows are the main diagnostic. Both
already have the nearest position and lack a continuous Q F.

| Observed training positions                  | Offers | Z matched | F matched |
| -------------------------------------------- | -----: | --------: | --------: |
| Nearest position missing                     |    692 |       234 |         3 |
| Nearest present, another position missing    |     93 |        48 |         2 |
| All positions present separately, Q F absent |    136 |        54 |        11 |
| Q F present together                         |    998 |       282 |        94 |

There were only five correct transfers among the 785 missing one or more
positions. Even the 998 complete observations of Q F left a large advantage for
Z. These are small rehearsal counts. F was chosen before this check, and Z has
complete support by construction. Different word frequencies can also affect
which constraints pass.

[The position lookup](signed.cpp) reuses the
[shared index](../../../overlap/lookup.md) with an optional quick check of
widely spaced occurrences before the full search. An absence always requires
exhausting the candidate list or showing it is empty. An
[independent plain-text search](masks.py) verified all 2,785 pilot records where
either alignment offered a change. The [signed report](signed.py) reuses the
article counter already checked above. The [consistency checks](tables.py)
matched 60 overlapping rows and verified that the disjoint events sum correctly.
See the [pilot outcomes](results/pilot.signed.tsv) for the controls, changed
displacement, alternative comparisons and article signs. Empty subsets have no
row.

### Compare the same proposed Mass

Frequent F can have more observed positions and more chances of matching the
author. In a [second comparison](same_mass.md), we asked whether the two middle
rows still differ **for the same F and distance**. We kept the first qualifying
opening of each article within each group. A group contributes only if it
contains an article on each side.

The pilot had just six such groups out of 119. There were 47 supported and
missing article pairs, 36 from a single group. F matched only the supported
author in seven pairs and only the missing author in zero. Counting each group
once, two groups had more agreement on the supported side and four tied.
Requiring the nearest visible Mass to be identical left just one pair. The
[matched counts](results/pilot.matching.tsv) illustrate why it matters to count
both groups and pairs. The [tests](test_same_mass.py) compare direct pair
enumeration with the calculations on 243 outcome configurations.

## Reproducing the checks

Use the [rehearsal preparation](../../reproduce.md) for the gap ballots, joint
replies and the corresponding controls. Run the [slot writer](../run.py) and
[article comparison](../pairing.py) with their pilot inputs first.

```sh
d=ai/training/prose/joint/slot/check
pkg=ai.training.prose.joint.slot.check
python3 -m unittest discover -s "$d"
python3 -m "$pkg.pilot"
python3 -m "$pkg.scores"
python3 -m "$pkg.pairing"
python3 -m "$pkg.signed" write pilot
python3 -m "$pkg.masks"
python3 -m "$pkg.same_mass" report pilot
python3 -m "$pkg.same_mass" match pilot
python3 -m "$pkg.tables" pilot
sha256sum -c "$d"/question.sha256 "$d"/before.sha256 "$d"/same_question.sha256 "$d"/matched.sha256
```

The matched report command writes the same signed table as
`python3 -m "$pkg.signed" report pilot` plus a small file containing only the
relevant openings. The match command reads this file alone. For the larger
partitions only the signed support, report, match and table checks use their
respective partition names in place of `pilot` as the final argument. The
plain-text replay is intentionally confined to the rehearsal. Its exact
agreement checks the procedure on that source and cannot rule out an error on a
larger corpus.
