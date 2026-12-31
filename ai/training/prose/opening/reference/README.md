# What does a returning Mass refer to?

The [opening writer](../README.md) can place a word or phrase at a second
position in the same paragraph. Two questions remain. When we can inspect both
uses, do they stand for the same thing? When two earlier uses compete, can we
use observed Mobility to choose between them, then use that choice to write? We
test the
[paper's proposed reciprocal process](../../../../symbols.md#a-recursive-process-for-learning)
within articles.

Editorial links in the [source](../../../corpus/links/README.md) mark
Collections and destinations selected by contributors. They give one check on
what an occurrence refers to. Distinct destinations can be closely related.
Redirects can have distinct pages. A Mass embedded in a longer name can identify
one aspect of that name. These links provide selective observations and have no
role in training.

## Development audit of returned Masses

Take
[the 3,634 correctly placed returns](../README.md#does-it-know-where-to-put-x)
in 3,142 articles. We use the first proposal for each position and width. Each
occurrence of X can match a verified or unverified label exactly, lie inside a
longer one, have some other overlap, or be absent from the labels.

| Relation to a retained link                 | Opening X | Later X |
| ------------------------------------------- | --------: | ------: |
| Whole label                                 |         8 |       6 |
| Inside a longer label                       |        15 |     486 |
| Other overlap                               |         8 |      29 |
| No overlap                                  |     3,603 |   3,113 |
| Of the first two rows, verified destination |        23 |     444 |

Only **four** pairs have two usable destinations. All four occur inside longer
labels and all four point to different pages. In
[one example](../examples.md#same-mass-in-a-different-collection), `Sumter`
belongs to a school district's name at the start and to the school's name later.
The writer gets the entire six-position continuation right.

Why so few comparable labels? A retained display must occur **once as a
substring** of the paragraph supplied by the publisher. Repeated text is
inherently difficult to attach to one position in these files. We
[replayed the extraction](reproduce.md#return-events) on original revisions to
identify where a label exactly spanning X could qualify.

- The two original substrings are identical before case folding in 3,387 events.
  In 247 events their normalized Masses match despite different raw text.
- In **3,413** events neither substring could pass the uniqueness check. One
  endpoint could pass in 64 events and both in 157. Even a short word embedded
  in a longer spelling can fail this check.
- In 713 events we found at least one actual candidate English article link
  whose repeated display could cover an endpoint. Both endpoints had such a
  candidate in 671 events and one in another 42. These include candidates
  spanning longer Collections. Several possible positions can explain one
  display. We leave those destinations unassigned.

A separate paragraph offers another chance for an unambiguous link. In other
paragraphs of the same articles, 639 events have at least one verified
occurrence of X inside a label. Of these, 397 have a single observed destination
and 242 have several. Requiring at least **two distinct verified labels** leaves
284 events, of which 42 have a common destination. Another 2,204 events have a
spelling match without a verified enclosing label and 791 have no match
elsewhere. Comparing the nearest verified earlier and later occurrences, 23 of
90 pairs agree. These comparisons concern the surrounding **other** paragraphs.
They cannot establish what the author meant at either placement under study.

The first replay stopped on a `Help:IPA/English` link that the source parser
accepted but the publisher removed. The
[corrected audit](reproduce.md#the-publication-step) applies the publisher's
title check. It reproduces every retained span on the inspected paragraphs. This
changes only the check for discarded displays. Writing, placement and the
comparison below are independent of it. The [original checksum](design.sha256),
[change](publication.diff) and [current checksum](publication.sha256) are all
retained.

[Design](placement.md) · [Observed labels](results/dev.labels) ·
[Replayed displays](results/dev.displays)

## Three uses, two earlier choices

The [second study](roles.md) starts over. Consider a single alphabetic Mass X
occurring fewer than 100,000 times in training. Let A, B and C be the first uses
of X in the first three distinct paragraphs containing it. In the **ordinary
text task**, predict what comes after C by picking A or B and reading up to six
subsequent positions there. The decision can see six positions to the **left**
of each use. The earlier continuations are looked up only after the choice. This
task has no requirement for different meanings or links.

For an **editorial check** take only verified uses and select the first such use
in each of the first three paragraphs containing them. Require different
destinations at A and B and one of those destinations at C. Ask which prior
destination matches. The comparison receives only the three addresses and
normalized text. It knows which positions to consider. A separate check gives it
six positions **each side**. The latter cannot serve as prefix completion.

### A concrete test of inferred similarity

Put X at zero. For a nearby alphabetic Mass U at h with 1 to 99,999 training
observations, form a column of alternatives Z. A Z qualifies if `−h` is in
`M(Z, U)` on at least three different training articles. Keep other alphabetic Z
below the same frequency threshold, excluding X itself. At each use retain all Z
satisfying the most such columns, requiring at least one. Which pair, C with A
or C with B, has the larger fraction of their union in common?
[Worked examples](examples.md) trace the choice through the counts.

Development asked for 523,786 signed columns including the reversed positions,
involving 112,203 distinct U. We used all 522,220,860 training occurrences of
those U. Of 529,770,743 distinct occupied entries across columns, 52,828,266 had
support from at least three articles before excluding X.
[The matrix](results/dev.matrix) is limited to requested columns for storage.
The number of training observations at a requested position is unrestricted.

A second, simpler account is that the same neighbors appear next to X because
the same Collection occurs again. We compare identical Masses in adjacent runs,
identical Masses at any equal signed position, and shared cue spellings
irrespective of their positions. We also reverse signs **only when looking up
Z**. This retains the cue identities and their distances while asking which
other Masses occur on the other side.

### Development editorial choices

Of 3,518 questions across 2,403 articles, 2,077 favor A and 1,441 favor B. Ties
count as half correct. Immediate agreement compares the one available adjacent
position on the left or both adjacent positions in the two-sided view. An
adjacent run extends this comparison continuously up to six positions in each
permitted direction. Punctuation counts in either.

| Decision                                           |  Left only | Both sides |
| -------------------------------------------------- | ---------: | ---------: |
| Always A                                           |     59.04% |     59.04% |
| Immediate agreement                                |     69.49% |     81.40% |
| Longer adjacent run                                | **72.65%** | **84.84%** |
| More identical Masses at the same signed positions |     71.69% |     82.33% |
| Shared cue spellings                               |     60.67% |     69.78% |
| Shared alternatives Z                              |     58.66% |     62.31% |
| Reverse all signs for Z                            |     58.78% |     63.06% |
| Require just one article for Z                     |     59.31% |     64.64% |
| Omit adjacent positions for Z                      |     55.17% |     56.40% |
| Adjacent run, then Z on ties                       |     73.12% |     85.50% |
| Adjacent run, then reversed signs                  |     73.34% |     85.76% |
| Adjacent run, then shared cue spellings            |     73.25% |     86.06% |

The left-only Z choice commits correctly on 656 of 2,077 A cases and incorrectly
on 287, leaving 1,134 ties. On B cases it commits correctly on 459, incorrectly
on 219 and ties on 763. Choosing A on every tie gives 2,249 correct answers. The
direct adjacent run with the same convention gets 2,693 correct answers, and
using Z to resolve its ties before resorting to A gets 2,660.

Most of these questions involve repeating a name. Only 84 have single-token
displays at all three uses. In just 494 the entire normalized display at C
differs from both earlier ones. In these 494 the left-only adjacent run gets
283.5 points and Z gets 259. When all three have a cue, C shares no cue with
either earlier use and there is no literal agreement at any equal signed
position, Z gets **135 of 268** points on the left and **77.5 of 142** with both
sides. Reversed signs get 140.5 and 75 respectively. Evidence distinguishing the
proposed signed alternatives from simple recurrence here is weak.

[Left results](results/dev.linked.editorial) ·
[Both sides](results/dev.both.editorial)

### Development writing decisions

The main comparison asks whether **using alternatives Z when literal runs tie**
improves the next position, including End, over taking A in that tie. All other
unresolved ties in this task go to A. Ordinary text supplies 239,302 questions
across 36,805 articles. The author supplied six real positions after C in
222,169 of them.

| Source for writing                                               | Correct next | Correct six |
| ---------------------------------------------------------------- | -----------: | ----------: |
| A                                                                |       58,312 |       1,977 |
| B                                                                |       59,054 |       1,947 |
| Immediate agreement                                              |       62,047 |       2,522 |
| Alternatives Z alone                                             |       59,544 |       2,351 |
| Adjacent run, then A                                             |       62,692 |       2,749 |
| Adjacent run, then Z                                             |   **62,791** |   **2,748** |
| Adjacent run, then reversed signs                                |       62,809 |       2,749 |
| Adjacent run, then shared cue spellings                          |       62,897 |       2,774 |
| Adjacent run, then identical Masses at the same signed positions |       63,114 |       2,790 |
| Adjacent run, then B                                             |       63,373 |       2,718 |
| [One](../../literal/plan.md) over all training text              |       58,852 |      10,700 |

Using Z changes the first position 22,609 times with 2,581 gains and 2,482
losses, **+99**. Across articles 1,636 are up and 1,631 down. The first question
per article gives 131 gains and 131 losses. Reversing the signs gives +117
overall. When a different nearest left neighbor is present at C from both A and
B, the two changes are +165 and +183 over 124,227 questions. On the 34,214
questions with cues at all three uses, no shared cue with C and no signed
agreement with C, the changes are +75 and +61. The 207,199 questions without a
complete paragraph or 32-position training match in any of A, B or C give +79
and +129. For six positions overall, the primary comparison gains 53 and
loses 54.

This leaves two distinct observations. Local repetitions help the next position
on these prompts, while the larger literal training pool recovers many more
complete sixes. The proposed rule using alternative occupants gives little
reason to prefer the actual signed positions over their reversal in deciding
between earlier uses.

One last diagnostic uses the **hidden destination** to choose which earlier
occurrence to read. On the linked questions it gives 2,099 correct next
positions against 1,712 for the adjacent run and 1,710 for the run with Z. On
the 494 questions where the display at C differs, this drops to 162 against 134
and 129. Even a correct editorial choice can transfer an inappropriate
continuation. Knowing the destination can help, particularly with the rest of a
repeated display. Inferring that choice from Z remains open.

[Ordinary text](results/dev.plain.writing) ·
[Linked questions](results/dev.linked.writing) · [Checks](results/dev.check) ·
[Reproduction instructions](reproduce.md)
