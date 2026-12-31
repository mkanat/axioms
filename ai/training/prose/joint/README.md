# Can several earlier positions choose the next words?

**Yes, with limits.** The strongest improvement came from allowing one Mass to
differ in a longer Collection, then asking for enough agreement to trust that
alignment. Merely checking which pairs of earlier positions support a candidate
could resolve many ties. A shorter continuous ending often chose better.

The
[paper's construction example](../../../symbols.md#using-sentence-matrixes-to-construct-sentences)
gives alternatives and constraints on both sides of an opening. Here every
proposal comes from the observations on the **left** and training paragraphs.
The writer can stop at End. A reader can also put its answers back into the
opening and start over.

The [five-paragraph example](demo.md) runs on a laptop without a downloaded
corpus. It shows why a writer can transfer an unseen name, lose all support
after writing it, then recover a continuation by using both occurrences.

## Questions and evidence

| Question                                                | What we did                                                                                                               |
| ------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| Can an earlier Mass help beyond the longest ending?     | [Align on a known Mass](plan.md) and compare choices on exactly the same openings below.                                  |
| Do the signs and distances matter?                      | [Rearrange earlier positions](check/), remove one at a time and seek support across articles.                             |
| Which spelling wins a first-position tie?               | [Ten triples](shapes/) with exact spacing, free spacing and direct shorter-ending controls.                               |
| Can we locate a difference anywhere in a longer ending? | [Keep one position free](gap/) and require all other Masses to align in one row.                                          |
| Can the width itself vary?                              | [Allow an extra Mass on either side](spacing/) and ask which training articles show both intervals.                       |
| Can a new continuation be written?                      | [Transfer the differing Mass](exchange/) to positions where its counterpart recurs.                                       |
| What if the next Mass differs from both?                | [Align the differing Masses again](slot/) with other words between, seeking a second substitution.                        |
| Does a decision survive writing one word at a time?     | [Realign](recur/) after appending each proposed Mass, checking the same original evidence and changed horizon separately. |
| Does a repeated Mass make a useful origin?              | [Align every occurrence together](repeat/) and ask for the next word after a generated return.                            |
| Can two occurrences move while others stay put?         | [Keep the two selected positions linked](carry/) and write up to twelve further words.                                    |
| Can both answers be observed?                           | [Look for another article](alternatives/) with the same last five positions or the same complete opening.                 |
| Does this work on books?                                | [Rebuild the observations on PG-19](books/) and compare changes by work.                                                  |

Use the [reproduction steps](reproduce.md) to run a rehearsal or reproduce the
large tables. The [interactive reader](recur/show.py) accepts ordinary prompts.
The [selected interface](live.hpp) can also borrow the existing training index
from another caller.

## What counts as a position?

The [shared corpus](../../corpus/links/README.md) supplies 3,391,170,214
training positions in 48,642,388 English Wikipedia paragraphs. A Mass here is a
case-folded spelling, including punctuation. Repeated spellings have multiple
positions. Newly seen spellings keep their separate identities. A paragraph has
one End, so evidence can extend across a period. These choices discard some Mass
distinctions, including case, which may matter to Meaning.

Take every nonempty paragraph prefix as a separate request. For the first
position include immediate End. For six require **all six real positions** and
count an early End as a miss. The writer cannot see how many positions remain,
later words, a heading, link or page identity. Article boundaries in training
allow checks on repeated evidence. Overlap and word-type checks come **after**
writing. The [common layout](../files.md) fixes the cut numbers and fallbacks.

[One and Three](../literal/) use the longest continuous ending in training
observed at least once or on three distinct articles respectively. At the next
position use the most common column entry. For six take the most common complete
reply of six or through earlier End. Earliest site decides ties. The stronger
[development-selected literal controls](../literal/controls.md) use additional
evidence from the same continuous endings. An unanswered opening counts as a
miss.

## Development

These 34,488,176 openings come from 494,077 paragraphs on 71,603 articles. The
author supplied the whole visible prefix anew at each cut. Nearby cuts overlap.
Counts of articles gaining or losing help show how much is concentrated in a few
pages. These development results were used to choose the live writer.

| Procedure                                            | Exact next out of 34,488,176 | Exact six out of 31,573,483 |
| ---------------------------------------------------- | ---------------------------: | --------------------------: |
| Three                                                |                   10,252,408 |                     957,482 |
| One                                                  |                   10,950,083 |                   1,889,376 |
| Earlier origin, original comparison over One         |                   10,957,314 |                           — |
| One free position, original comparisons over One     |                   10,992,304 |                   1,938,150 |
| Selected literal controls                            |                   11,477,984 |                   1,908,914 |
| Selected earlier origin over that literal control    |                   11,487,327 |                   1,918,186 |
| Selected one free position over that literal control |                   11,574,282 |                   1,961,129 |
| Selected combination over that literal control       |                   11,575,208 |                   1,962,721 |

### A single earlier origin

Call the longest continuous match W positions wide. Among the last eight choose
a known Mass X at distance W+2 or farther with the fewest occurrences, up to
2,048. Align all those occurrences. Prefer the most matching positions in one
row, then the longest unbroken ending, then the most common following Mass.
Require at least W+2 matches including the final Mass. Use One otherwise.

On development 3,893,437 cuts had such an origin. The writer made 169,093 offers
and changed 126,065 replies. This gained 23,325 and lost 16,094 next positions
against One, with 9,074 articles ahead and 7,336 behind. Excluding paragraphs
shared in full or sharing a run of 32 left 20,709 gains and 15,675 losses. When
the author ended immediately, there were 371 gains and 2,081 losses.

On the same 169,093 offers, the **placement** itself can be varied without
changing eligibility.

| Evidence used to choose a first Mass                                  |  Exact |
| --------------------------------------------------------------------- | -----: |
| X at its distance from this opening                                   | 16,040 |
| One                                                                   | 42,923 |
| X together with the last Mass                                         | 47,992 |
| Distinct positions supporting the same reply alongside X, across rows | 48,000 |
| Most matches in one row, then longest ending                          | 50,154 |
| Longest ending among rows with X                                      | 51,274 |
| Earlier positions reversed, keeping X and the last Mass               | 35,308 |

The longer uninterrupted match can win even after choosing openings favorable to
counting many positions. Requiring that second vote to **agree** with the
proposal helped more. The [separate investigation](check/) shows the gains and
losses including cases where neither X at that distance from the entire ending
nor the proposed Mass after that ending was observed. Its
[examples](check/examples.md) include mistakes. See the
[full comparisons](results/dev.report.tsv) and
[common scorer](results/dev.primary.checked.tsv).

### Choosing a live reply

The [choice procedure](selection.md) compared twelve earlier-origin decisions,
fifteen one-difference decisions, then six ways to combine the two winners. It
maximized exact counts separately at each horizon on development. The
[fixed implementation](selected.hpp) takes the one-difference proposal when
available, then the earlier-origin proposal, then the selected literal answer.

- The [one-difference choice](gap/select.hpp) keeps a unique winner with a
  repeated strict majority, at least three extra agreements, or two extra when
  the literal reply is tied or has just one vote. After an unknown final Mass it
  can free just that last position.
- The [earlier-origin choice](select.hpp) requires agreement on the last Mass
  and more than W matched positions. At one, require a repeated strict majority,
  or two extra agreements with a weak literal first vote. At six, a weak literal
  first vote, repeated support or two extra agreements suffice. For this
  earlier-origin writer the six words come from the first supporting site of the
  winning **next** Mass.

| Horizon | Scored offers |   Changes |   Gains |  Losses | Articles ahead | Behind |
| ------- | ------------: | --------: | ------: | ------: | -------------: | -----: |
| Next    |     2,338,332 |   974,244 | 234,359 | 137,135 |         31,874 | 15,905 |
| Six     |     1,725,050 | 1,205,974 |  70,862 |  17,055 |         13,109 |  3,685 |

The net gain is 0.282 percentage points at one and 0.170 at six over the
stronger controls. Most comes from the one-difference search. See
[all individual decisions](results/dev.rules.tsv) and
[all paired choices](results/dev.both.tsv).

Each direct answer in this table occurs somewhere in training. A **join**
between a known ending and an answer can still be new. An answer can also be
plausible and differ from the author's choice. Predicting that a Mass can occur
at a position gives evidence about Mobility. It leaves open whether different
Masses there convey the same Meaning or whether the proposed statement is true.
