# Changing the middle Mass as well as its position

[Return to the participant experiment](README.md)

The first pass discovered `X M Y` ↔ `Y was M by X` by holding three Masses
fixed. Can we **hold the new positions fixed instead** and read off a fourth
Mass? If `X M Y` and `Y was N by X` recur with the same endpoints, `M` and `N`
are now candidates for a shared Meaning. They might also describe different
stages of a familiar event.

Use the [prepared observations](README.md#reproduce-the-full-study) to try the
sentence edits and the prefix completion described below. The sentence option
needs only the WikiText observations. The prefix option also uses the opposite
half of Structured articles.

```sh
python3 -m ai.training.participants.variation --ask 'Danaher acquired NDC in 2001 .' 'Jones was dismissed by Wednesday in December 2013 .'
python3 -m ai.training.participants.variation --held 0 --prompt 'Linspire was bought by'
```

## Derive the proposals from WikiText

[Variation](variation.py) considers all ordered pairs of **different** middle
Masses among the 769 already seen independently in both positions. Apply the
same left-end restriction to `X` in the short arrangement as in the earlier
experiments. Count distinct ordered pairs `X,Y` supporting each change, and
separately count those with the endpoints fixed in the long arrangement.

There were 194 pairs of middles with at least one exchanged witness (213
witnesses in all) and 161 with at least one fixed witness (174 in all). Require
at least two distinct exchanged witnesses and zero fixed. This exploratory
threshold leaves eleven proposals. For example `attacked` → `defeated` has five
exchanged witnesses and is excluded because it also has one fixed witness. We
deliberately restricted both middles to established positions, so this does not
solve the general problem of differently spelled forms of a word. We inspected
broader counts of aligned middles in the other training collections during
exploration. The threshold is exploratory and the displayed proposals come only
from WikiText.

The last six columns count _new_ endpoint pairs in other training texts. Each
entry gives exchanges / fixed arrangements using precisely the same test and
excluding any endpoint pair extracted from WikiText. “Converse” interchanges the
two **middle spellings** before looking for either order.

| Short M    | Long N    | Wiki exchanges | Structured | Converse | PG-19 | Converse | Tatoeba | Converse |
| ---------- | --------- | -------------: | ---------: | -------: | ----: | -------: | ------: | -------: |
| acquired   | bought    |              3 |      5 / 0 |    6 / 0 | 0 / 0 |    0 / 0 |   0 / 0 |    0 / 0 |
| announced  | released  |              2 |      0 / 0 |    0 / 0 | 0 / 0 |    0 / 0 |   0 / 0 |    0 / 0 |
| challenged | attacked  |              2 |      0 / 0 |    0 / 0 | 0 / 0 |    0 / 0 |   0 / 0 |    0 / 0 |
| criticized | defeated  |              2 |      0 / 0 |    0 / 0 | 0 / 0 |    0 / 0 |   0 / 0 |    0 / 0 |
| invaded    | occupied  |              2 |      1 / 0 |    0 / 0 | 1 / 0 |    1 / 0 |   0 / 0 |    0 / 0 |
| offered    | hired     |              2 |      0 / 0 |    0 / 0 | 0 / 0 |    0 / 0 |   1 / 1 |    0 / 0 |
| released   | announced |              2 |      0 / 0 |    0 / 0 | 0 / 0 |    0 / 0 |   0 / 0 |    0 / 0 |
| released   | developed |              2 |      1 / 0 |    0 / 0 | 0 / 0 |    0 / 0 |   0 / 0 |    0 / 0 |
| removed    | bowled    |              2 |      0 / 0 |    0 / 0 | 0 / 0 |    0 / 0 |   0 / 0 |    0 / 0 |
| removed    | dismissed |              2 |      0 / 0 |    0 / 0 | 0 / 0 |    0 / 0 |   0 / 0 |    0 / 0 |
| told       | asked     |              2 |      0 / 0 |    0 / 0 | 1 / 5 |   1 / 11 |   1 / 1 |    0 / 0 |

To keep the same two columns of Masses while breaking the proposed
relationships, cyclically shift the second column by each nonzero distance in
the order shown. Discard shifts with an identical middle on both sides, a
duplicate pair or an original proposed pair. All six remaining controls had zero
exchanged witnesses on Structured and PG-19. One had one witness on Tatoeba.
This small comparison measures recurrence. A change of action can still look
perfectly plausible.

## Actually change the words

[Vary the reading](vary_read.py) applies the same exchange to all inputs. Use
either the original middle, its proposed partner, or its partner from the first
surviving rotation. Each goes in the new position. For a long input use the
proposed short middle, and vice versa.

The inputs are a fresh hash-ordered sample of 12 per proposed pair, retaining
the first matching pair with room when a word participates in several. Use both
directions, retaining the
[original exterior and endpoint checks](README.md#what-can-move). Pool
Structured training articles and Tatoeba test groups. One input per page or
group, excluding pages, groups and case-folded source sentences used in either
previous reading. This gave 131 Structured inputs and one Tatoeba input.
Structured training had already been used in the recurrence check. The source
choice is exploratory. The direction counts are 79 expansions and 53
shortenings. The rotation preserves the two original columns of spellings. The
displayed frequencies differ by direction. For example, `bought` appears in 11
proposed edits and three rotated edits.

Six fresh blind AI readers rated three separate batches, one edit of each input
per batch, using the [same criteria](README.md#blind-construction-test). There
was exact agreement on 379 of 396 edits.

| Middle used     | Natural / 132 | Preserved / 132 |
| --------------- | ------------: | --------------: |
| Same as input   |            88 |              57 |
| Proposed change |            58 |              11 |
| Rotated control |            34 |               2 |

All 11 successful proposals were on inputs also preserved using the same middle.
They come from just two of the eleven pairs.

- `acquired` / `bought`, 5/12. The direction `acquired` → `bought` preserved
  5/11 and the inverse 0/1. “Danaher acquired NDC in 2001.” became “NDC was
  bought by Danaher in 2001.”
  ([Wikipedia contributors, page 48621885](https://en.wikipedia.org/?curid=48621885)).
  Acquisitions can involve more than straightforward purchases. The readers
  accepted the local substitution here. One of the five successes involved a
  clipped name. In [page 32062536](https://en.wikipedia.org/?curid=32062536) the
  period rule lost the initials before `Watson Group` in both displays.
- `removed` / `dismissed`, 6/12. The direction `dismissed` → `removed` preserved
  6/9 and the inverse 0/3. “Jones was dismissed by Wednesday in December 2013.”
  became “Wednesday removed Jones in December 2013.”
  ([Wikipedia contributors, page 1019275](https://en.wikipedia.org/?curid=1019275)).
  The rotation supplied `released` on the nine `dismissed` inputs and `bought`
  on the other three. Both successful rotated readings were on `dismissed`
  inputs.

For `invaded` / `occupied`, eight of twelve changes sounded natural and **zero**
preserved the assertion. An invasion need not lead to an occupation. A different
sense made the confusion particularly clear when occupation of Nunthorpe Hall by
a resident became an invasion of the building
([Wikipedia contributors, page 22119686](https://en.wikipedia.org/?curid=22119686)).
For `announced` / `released` both orientations had direct WikiText support but
no accepted changed-word rewrites. Even repeated, reciprocal support can join
distinct events.

## Feed the candidate Meanings back into completion

In the [prefix trial](continuation.md), try a third source of evidence only when
**both direct lookup and the joint exchange with the same middle have no
answer**. Given `X M`, look for `Y was N by X`. Given `Y was N by`, look for
`X M Y`. Use the highest number of articles for one spelling if there are
multiple possible middles. As before, share credit across tied leaders.

| Additional lookup         |        Tries | Raw whole hits | Whole hits sharing ties |
| ------------------------- | -----------: | -------------: | ----------------------: |
| Proposed                  |          694 |              6 |                    5.33 |
| Converse                  |          620 |              3 |                    3.00 |
| Six rotations, separately | 141–317 each |         0 each |                  0 each |

The converse is a separate trial. Its successes should not be added to the
proposed count. The changes give different numbers of attempts and overlapping
prompts. Five of the six proposed hits involved `acquired` / `bought`. Two are
opposite directions of the same claim. For example the evidence
[`Xandros acquired Linspire`](https://en.wikipedia.org/?curid=179842) supplied
`Xandros` after
[`Linspire was bought by`](https://en.wikipedia.org/?curid=2630680). The
remaining proposed hit was a three-way tie after `occupied`.

The result is compatible with the paper's
[recursive process](../../symbols.md#a-recursive-process-for-learning). Mass
first locates an exchange. Its positions expose candidate relations between
different Masses. Some of those relations permit additional placements.
Replacing words in an assertion needs a stronger check than suggesting the next
participant.

Wikipedia excerpts and adaptations are credited to Wikipedia contributors,
[Structured snapshot](../corpus/README.md),
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Punctuation
spacing is normalized.
