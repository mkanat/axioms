# What the development runs changed

These results concern the **8,806 calibration** and **1,795 development**
ordinary introductions with matching titles. Both influenced the
[final design](freeze.md). The first [questions](questions.md) were fixed before
reading the paired introductions. We added controls as weaknesses became
visible. All changes below use training counts alone. A later [screen](local.md)
asks for more precise evidence from those same counts.

## Losing X can make Y look predictable

Take two articles that each give the editor the same X and offer the same
replacement Y. We later learn that one Simple author used Y alone and the other
X alone. Which article is which? Keep the best matching ordinary positions on
each side of X, then count training Simple authors using X alone or Y alone. The
[Joint rule](measuring.md) prefers the largest **smaller** matched side and then
the largest total, stopping at three on each side. Compare the proportions
taking Y among those taking exactly one. A tie or missing evidence gives half
credit. A count that ignores the surrounding words must always tie.

| Evidence                                                                    | Calibration, 23,049 assignments | Development, 4,475 assignments |
| --------------------------------------------------------------------------- | ------------------------------: | -----------------------------: |
| Joint                                                                       |                          60.75% |                         60.99% |
| Joint after interchanging left and right                                    |                          50.67% |                         51.11% |
| One nearest position each side                                              |                          63.76% |                         64.25% |
| Joint, difference of Y-alone and X-alone counts divided by all matched uses |                          66.21% |                         67.28% |

Inspecting development suggested a problem. Just predicting the disappearance of
X, without crediting any particular Y, gave **63.47%**. It is easy to mistake
evidence that an author will drop something for evidence that the author will
say a particular other thing. The original Joint rule also had no basis for
1,578 of the 4,475 comparisons on development. In some positions the closest
group of ordinary uses was tiny, or every corresponding Simple account used both
words or neither.

We added a [rival question](rivals.md). Select two accounts dropping X with two
different alternatives, each absent from **both** ordinary articles. Require
exactly one of the offered alternatives on each Simple page. Use the same
training samples for both alternatives and forbid every proposed alternative to
X in each corresponding training ordinary article. Compare the two assignments
by the sum of the observed proportions using each alternative among those that
dropped X. The rate of dropping X alone must now tie.

| Assignment  |   Won | Tied | Missing | Lost | Credit | With sides exchanged |
| ----------- | ----: | ---: | ------: | ---: | -----: | -------------------: |
| Calibration | 1,718 |  892 |     814 |  929 | 59.06% |               50.46% |
| Development |   286 |  157 |     129 |  150 | 59.42% |               50.55% |

Using all the training observations as denominator gave 60.40% and 60.39%. On
calibration, 3,071 of the 4,353 assignments involve a later discovery and give
58.92% with the original denominator. The alternatives contain some information
about the specific wording even after requiring the loss of X. This question
still **supplies** a choice and identifies articles by what their authors did.
The editor must decide what to write without either help.

## Changing one piece

The first writer required Y alone on at least two training pages and a strict
majority among all uses with the strongest joint placement. It chose the largest
share among eligible edits, with [fixed tie breaks](measuring.md), and made at
most one change per page. The following columns count target paragraphs
containing the proposed and original words alone, then paragraphs containing the
full span between the original nearest neighbors. The two counts for neighbors
may overlap. Unchanged paragraphs have the same result under either option and
are outside this table.

| Pages and editor                                        | Edited | Y alone | X alone | Y with neighbors | X with neighbors | New / old whole paragraph matches |
| ------------------------------------------------------- | -----: | ------: | ------: | ---------------: | ---------------: | --------------------------------: |
| Calibration, Joint                                      |  2,582 |   1,468 |     324 |              324 |              232 |                            3 / 19 |
| Calibration, Joint with only first-pass publications    |  1,840 |   1,157 |     226 |              343 |              156 |                            3 / 16 |
| Calibration, Joint and mutually strongest final support |    940 |     690 |      85 |              376 |               58 |                             1 / 2 |
| Calibration, Local                                      |    580 |     441 |      36 |              421 |               34 |                             3 / 0 |
| Development, Joint                                      |    546 |     334 |      72 |               70 |               53 |                             2 / 4 |
| Development, Joint with only first-pass publications    |    390 |     251 |      50 |               77 |               35 |                             2 / 2 |
| Development, Joint and mutually strongest final support |    206 |     157 |      19 |               84 |               16 |                             2 / 1 |
| Development, Local                                      |    124 |      99 |      10 |               97 |               10 |                             2 / 1 |

On development, 212 Joint edits came from the later passes. We found Y alone in
119 Simple accounts, and **zero** with both immediate neighbors preserved. In
calibration there were 498 Y alone on 1,025 such actions, and just 14 with the
neighbors. Some common changes also occur in repeated descriptions of places.
Outside the ten most frequent exchanges and the ten most frequent neighbor pairs
for Joint on calibration, the 1,832 remaining actions had 125 new intervals
against 174 original ones. We tried two ways of repairing the decision.

### Require direct evidence at the proposed place

The Local editor keeps the Joint positions but limits supporting votes to
published witnesses with the **same neighbors in the two training versions**.
Two votes and a strict majority of the entire closest group are again required.
An exchange may have qualified only on a later pass, but these particular
witnesses must be literal. In a new context even those training positions might
have matched only one side of the supplied phrase.

In calibration, between the two immediate neighbors, the same 580 pages gave 421
new matches under Local against 265 with Joint. Joint had 63 at its own highest
ranked 580 actions. Outside Local's own ten most common exchange and ten most
common neighbor pairs, Local found 93 new intervals against 16 originals in 153
actions. These are selective predictions. Just 34 of its 580 changes were later
publications. In development the corresponding 124 pages gave 97 matches with
Local and 55 with Joint.

Here are two development examples in which both editors moved the same X. The
**first** disagreement in page order won locally in each direction was selected.
On [Cadolive](https://en.wikipedia.org/?curid=9260615), Joint chose `southern` →
`south`, with Y alone on 24 of 25 training pages at the closest positions. Local
chose `the south of`, with 21 direct witnesses among 27. Both Ys occur in
[the answer](https://simple.wikipedia.org/?curid=137854), but
`in the south of France` keeps both outside words. On
[La Ferté-Chevresis](https://en.wikipedia.org/?curid=15413360) a very similar
choice went the other way.
[The answer](https://simple.wikipedia.org/?curid=153410) has `in north France`,
exactly as Joint suggested. The reference records one choice of English. It can
also contain awkward prose.

### Replace the neighboring origin too

If X → Y had been exposed by an adjacent S → T, a change to X alone can leave
the wrong neighbor. We kept the original choice and looked for the
[teaching origin](repair.md) among its training examples. In calibration this
was possible on 263 of 2,582 actions. Across those, 44 new two-piece Collections
occurred in the answer against 12 by changing only X and 37 if we left both
unchanged. Requiring both **outside** neighbors gave 9, 2 and 24 respectively.
On the 157 where the whole exchange would fail the direct publication rule, the
corresponding first two counts were only 1 and 1.

Development gave two successes with both outside neighbors out of 49 offers.

- [The biography](https://en.wikipedia.org/?curid=5869684) says
  `Spanish retired footballer`. One edit produces `Spanish football footballer`.
  The two together give `Spanish football player`.
  [The other author](https://simple.wikipedia.org/?curid=250827) put `former`
  before this group. Matching the group still loses a fact.
- [The chronology](https://en.wikipedia.org/?curid=3292996) supplies
  `period spanned the years from November`. Joint alone suggests `started from`.
  The joint exchange restores
  [`period started in November`](https://simple.wikipedia.org/?curid=342873).
  The rest of the interval would need further changes.

We also tried separately proposed neighbor changes with no requirement that the
two together had ever been used. Among these choices of two changes, 48 in
calibration and 15 in development produced a combined phrase never seen in the
Simple training pages. No resulting combined phrase occurred in its
corresponding target. These samples are small.

The extracts link to ordinary and Simple English Wikipedia contributors by page
ID and use the [November 2023 releases](../../corpus/simple/README.md), under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Current
revisions can differ.

### What remained open

Even a successful match at the same place can misstate what was said. A
[blind reading on calibration](blind/README.md) led us to keep factual agreement
separate from fluency. A second [reading design](blind/editors/plan.md) compares
distinct editorial choices on a shared source. The [frozen checks](freeze.md)
also include controls for repeated positions, disjoint samples, whole
introductions and the separate title cohort. See the
[numeric tables](results/README.md) for the unrestricted counts and the
[replay guide](reproduce.md) to reproduce the individual forecasts.
