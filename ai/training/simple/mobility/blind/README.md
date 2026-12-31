# When does the new wording keep the claim?

[Four fresh readers](plan.md) independently judged 144 local changes and a
competitor for each, two ratings per alternative. Each saw one change per
excerpt, with no method labels, counts or page IDs. They knew they were looking
at English substitutions. The [rubric](read.md) separates the information
expressed, its support in the passage, and the quality of the English.

Our strongest positional check produced 20 fluent changes in 24 readings. Five
of those changes **contradicted the original** according to both readers. In one
[description of a highway](https://en.wikipedia.org/?curid=490693), both readers
found `southern terminus` → `northern end` fluent and incompatible. Each phrase
had appeared with the same two-sided neighbors even on other subjects that never
mentioned its partner.

## Matched choices

All denominators are 24. A change is **usable** here if both readers judge the
information the same or weaker, supported, and at least grammatical. Strict
requires both to judge the information the same, supported and fluent.
Contradiction requires two contradiction votes. The last two columns give the
numbers of questions where just one alternative was usable.

| Selection                                      | Usable | Rival usable | Strict | Rival strict | Contradictions | Only selected | Only rival |
| ---------------------------------------------- | -----: | -----------: | -----: | -----------: | -------------: | ------------: | ---------: |
| First observed in round one                    |     15 |            0 |      9 |            0 |              0 |            15 |          0 |
| First observed in round two                    |      6 |            0 |      4 |            0 |              2 |             6 |          0 |
| First observed in round three                  |      7 |            1 |      2 |            0 |              3 |             6 |          0 |
| Fresh reciprocal support                       |     13 |            0 |     11 |            0 |              5 |            13 |          0 |
| Actual writer choices                          |     15 |            2 |     11 |            0 |              1 |            14 |          1 |
| Writer disagrees with a stronger exchange of X |     10 |           13 |      4 |           10 |              1 |             3 |          6 |

In the first five rows the competing Y came from an equally wide exchange,
matched on discovery round, approximate support and page counts, and a shared
neighbor in discovery. Many such competitors make little sense. In the last row
we required a more supported competitor of the **same X**. The local writer lost
that comparison. For example, in a
[performer's biography](https://en.wikipedia.org/?curid=70754203) it proposed
changing `films` to `movie` after `21`. Both readers preferred the more frequent
`movies` on grammatical grounds.

There are useful late correspondences. Both readers judged `focuses on` →
`is about` in a [film description](https://en.wikipedia.org/?curid=22834818) and
`received a nomination` → `was nominated` in an
[awards account](https://en.wikipedia.org/?curid=46192066) strictly acceptable.
Both readers rejected `published` → `written` in a
[novel description](https://en.wikipedia.org/?curid=315900) where the next
phrase named the publisher. The five contradictions among the reciprocal choices
involved a count, a month, two opposite directions, a time period and an
ordinal. Frequent sharing of positions can support exactly those exchanges.

## Limits of this reading

The three coordinates of a proposed change received unanimous labels on 134, 137
and 132 of 144 selected passages respectively. On rivals the corresponding
counts were 122, 121 and 128. At least one unresolved label occurred on 11
selected changes and 68 rivals. These remain in every denominator, including the
16 rival changes both readers found usable. The four readers are agents from the
same model family, so they may share habits or prior exposure to these articles.
Even agreement calls for inspection. On a
[passage about insight](https://en.wikipedia.org/?curid=19218437) both accepted
`occurs` → `lives` in the brain as awkward but preserving the claim. A
metaphorical use could suggest persistence. We retained their judgments.

There was a capital after the initial token in the source interval on 22
passages, nine of whose selected changes were usable. With no such cue, 57 of
122 were usable. Digits appeared somewhere in 89 excerpts, with 40 usable
changes, against 26 of 55 without digits. Capitalization is a weak cue to names.
These balanced samples avoid repeated article text and repeated full source or
proposed phrases across cells. They give no estimate of the natural rates at
which the proposals would be encountered.

See [placements and source pages](placements.tsv),
[individual readings](trials.tsv), [raw and agreement counts](summary.tsv) and
[matched comparisons](paired.tsv). The text came from the
[November 2023 introductions](../../../corpus/simple/plan.md). Proposed
rewordings are experimental alterations. The linked live pages may differ.

## Reproduction

After publication of the ordinary calibration ledgers, run these from the
repository root. The first command reconstructs the anonymous questions in the
ignored work directory. The second cross-checks them against the four saved
answer sheets and recomputes the summaries. The third verifies those summaries.
The readers were asked to follow only the rubric and their own sheet, make
independent manual judgments and verify the order and format of their answers.
New readers may disagree.

```sh
python3 -m ai.training.simple.mobility.blind.panel
python3 -m ai.training.simple.mobility.blind.assess
sha256sum --check ai/training/simple/mobility/blind/answers.sha256
```
