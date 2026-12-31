# Can one speaker's question help write another speaker's reply?

A member asks about access to radio stations through smart speakers. We see the
opening of the next speaker's reply, in the folded text used here.

> my hon . friend raises an important point about social

Without the question the next choice is `housing`. Bring in the previous
speaker's `radio` and the choice becomes `media`. The transcript continues
`media platforms potentially becoming gatekeepers for`. The writer continues
`media and the risk of a`. Only the first word matches.

That pattern recurs. **A question helps select an occasional new word, even when
the evidence for its use and for its placement comes from different exchanges.**
It helps far more with conventional openings. A later word chosen by the writer
can guide construction back towards the topic. We found little evidence that
this makes an original answer to the request.

[Try a prompt or reproduce the study](reproduce.md) ·
[Plan fixed before evaluation](plan.md) · [Controls and failures](checks.md) ·
[Anonymous readings](readings.md)

## Starting from Mass

Following [Similarity from Symbols](../../symbols.md), take the unit to be two
successive turns. Put the end of a question on one side of reply Start and the
next speaker's words on the other. Positions include punctuation. Count observed
Masses after folding case.

In the radio example, the last Collection repeatable in earlier replies was
`point about social`. Both `housing` and `media` occurred once at +1. In other
turns those counts were four and three. Among 135,973 earlier exchanges, 238
questions contained `radio`. In 13 of these exchanges on 13 different days,
`media` was absent from the question and present in the first 48 positions of
the reply. Only 611 replies contained `media` in those positions at all. So
`radio` singled out this word over 12 times as often as its general occurrence
would suggest. **None of the 13 exchanges supplied its placement after that
Collection.** The writer combined the two observations.

This gives an operational version of the reciprocal process in the paper.

1. Align identical Masses, Collections and boundaries. Record which words occupy
   a given position relative to them, separately in each speaking role.
2. From the alignments across the boundary, propose a relation of Meaning
   between a question Mass x and a reply Mass y. It can be a topical relation, a
   change in form, a procedure or sheer coincidence.
3. Return to Mobility. Require evidence that y can occupy the pending position.
   Append it and realign on the new visible text. Alternatively, choose a
   **future** y and position first, then use both origins to write towards it.

The writer uses counts and explicit intersections of witnessed positions. We
chose the cutoffs and tie rules on 2021 text. It receives no dictionary,
grammar, part-of-speech labels, speaker identities or fitted parameters.
Independent agents read some outputs only after generation.

## A true continuation test

We used [ParlaMint-GB](../corpus/speech/README.md). Keep uninterrupted changes
between identified speakers in the same section after a turn of 3–192 positions
ending in `?`. A neighboring turn may be an interruption or another question.
The corpus contains formal, edited proceedings.

| Year                 | Exchanges | Use                                                                                                             |
| -------------------- | --------: | --------------------------------------------------------------------------------------------------------------- |
| 2015–2020            |   135,973 | Learn from full questions and the first 48 reply positions. Check positions also in 265,922 separate old turns. |
| 2021                 |    18,388 | Develop procedures on 575,170 visible prefixes.                                                                 |
| 2022 through July 21 |    14,702 | Evaluate once on 454,943 visible prefixes.                                                                      |

The writer receives one question and the first k reply positions for each
available length from zero through 31. The remaining text and stopping point
stay in a separate file. For each prompt the writer continues **its own**
choices until End or the requested length. A new prompt starts over. The scorer
searches all 108,720,991 positions of the earlier speeches for exact reuse,
including the unused ends of old replies.

### Six steps from the visible words

**Local** takes the most frequent follower of the longest repeated reply suffix
up to six positions, consulting separate turns to break ties. **Front** also
aligns the two speakers' openings. **Echo** can reuse a word of the question.
**Add** proposes a different word absent from the question and the reply so far.
It must have at least a quarter of the highest count at this position in each of
two bodies of text. Each procedure falls back to Local.

**Full** tries Front, Echo, Add, then Local. **Corroborated** puts both types of
word under the same two checks after Front. Wrong Full gets a displaced question
from the same chamber, usually the same debate and respondent.

| [Exact runs](results/test/paths.tsv)            |     One |     Two |   Three |     Six |
| ----------------------------------------------- | ------: | ------: | ------: | ------: |
| Available reference positions through this step | 454,943 | 453,733 | 452,459 | 448,467 |
| Local                                           | 148,893 |  54,407 |  22,731 |   2,209 |
| Front                                           | 150,511 |  56,697 |  24,389 |   2,387 |
| Echo                                            | 149,576 |  54,728 |  22,872 |   2,236 |
| Add                                             | 148,920 |  54,423 |  22,739 |   2,203 |
| Full                                            | 151,230 |  57,041 |  24,546 |   2,409 |
| Corroborated                                    | 150,961 |  56,955 |  24,510 |   2,406 |
| Wrong Full                                      | 149,904 |  55,980 |  23,822 |   2,234 |

End counts once. Three distinctions matter.

- **Convention.** Full improves next-position accuracy from 32.73% to 33.24%. Of
  the 2,337 extra hits, 1,878 come from the first six positions in replies with
  common opening triples such as `my lords ,`. These triples open at least 1% of
  earlier replies each. Other early openings lose 205. At k of six or more the
  gain is 664.
- **New words.** On 71,617 uncommon alphabetic targets absent from the question
  and previous reply positions, Add finds 6,063, Local 5,965 and Add with the
  wrong question 6,019. Uncommon words occur in fewer than 1% of earlier replies
  within the first 48 positions. These are retrospective categories. Across
  **all** targets Add trails its wrong-question counterpart by 13. A later
  [breakdown of the saved paths](results/test/changes.tsv) finds that when Add
  changes Local's first choice, it gets 124 right in 734 cases, 40 runs of two,
  11 of three and none of four. The [controls](checks.md) examine how much
  survives removing repetition, shared speakers and nearby spellings.
- **New sequences.** Excluding End, Full exactly matches 2,393 of 447,076
  six-position spans. Of these hits 2,391 already occurred in older speech.
  Among 327,628 spans absent both from training and from the visible question
  and prefix, Full and Local each get **two**.
  [Six-position reuse](results/test/six.tsv)

## Can a word chosen in advance become an origin?

Give the writer either just the question or also eight positions of the reply.
Using stricter cross-turn evidence, let it name a missing Mass Y and select its
distance d, from two to twelve positions ahead. At least two earlier replies
must support that placement. Y is absent from the visible text. No endpoint or
candidate list is supplied.

| [Choice](results/test/origins.tsv) | Active / available | At d | Mean at the ten other distances | In next 16 | In next 48 |
| ---------------------------------- | -----------------: | ---: | ------------------------------: | ---------: | ---------: |
| Question only                      |     5,492 / 14,702 |   18 |                             7.0 |        134 |        430 |
| Displaced question                 |     5,492 / 14,702 |    3 |                             3.6 |         55 |        192 |
| Eight visible positions            |       890 / 14,526 |   12 |                             2.6 |         41 |         77 |
| Same opening, displaced question   |       880 / 14,526 |    2 |                             0.8 |         12 |         31 |

A question gives some warning of a later word. Its precise position remains
highly uncertain. The rows can activate on different prompts. The displaced
choice is absent from the question it sees, but appears in the actual question
in 375 and 66 cases respectively. On the 2,089 question-only prompts where
**both** choices exist and the displaced question has the same debate and
respondent, the next 48 positions contain the choice 173 times for the real
question and 131 for the other. After eight positions the matched comparison is
16 versus 10 in 235 cases.

The evidence for a relation and a placement can come from different rows. With
just the question, in 2,381 cases **none** of the earlier replies supplying the
placement of Y also witnessed x → Y. The later transcript still contains Y
within 48 positions in 167 of these cases. With eight visible positions the
count is 51 of 662. Predicting a return to an identical Mass is easier in these
data. The separate Literal rule takes Y straight from the question and finds it
within 48 positions in 3,197 of 13,628 choices with no opening, and in 979 of
4,256 after eight positions.

### Writing towards Y

With Y at zero and j positions still to fill, align the last written Mass at
−j−1 and consider its followers at −j. **Narrow** repeats this from one word to
the next, also checking the longer left context. **Wide** holds two left
positions wherever possible. **Forced** inserts Y when due unless the writer has
already stopped. **Old** takes a complete earlier passage at the selected
placement.

**Splice** aligns two earlier passages on Y and joins them at a common
Collection with different neighbors on both sides. **Checked** also requires a
witness to x → Y in the second exchange and repeated evidence across the join.
Both revert to Wide if no join qualifies. All write up to 16 new positions.

On a question about abolishing a subsidy said to favor fossil fuels over
renewables, the writer chooses `renewables` → `wind` at +9. The earlier passages
contributing to Checked align as follows.

| Text        | Before the shared position     | −3   | −2  | −1       | Y    |
| ----------- | ------------------------------ | ---- | --- | -------- | ---- |
| First       | i am happy to say              | that | a   | single   | wind |
| Second      | … reassure the hon . gentleman | that | the | offshore | wind |
| Constructed | i am happy to say              | that | the | offshore | wind |

The generated continuation is

> i am happy to say that the offshore wind sector deal focuses on exactly that .

The new wording names a relevant initiative. It gives no decision about the
allowance. Every position after the join, including what the deal supposedly
does, comes from the second old passage. There is no check that its `that`
points to the same issue. This is a selected example from the challenge set.
[Inspect the sources and competing attempts](readings.md).

Across the 5,492 question-only prompts with a chosen Y, holding the extra origin
often reproduced a passage. The entire sequence through Y occurred somewhere in
older speech 4,730 times for Wide and 2,672 for Narrow. Ordinary Full matched
4,320 of 43,419 individual transcript positions preceding the chosen d, Narrow
2,647, Wide 2,593 and Checked 2,181. No method reproduced any of the 5,386 full
16-position references here.
[Intervening positions and source matches](results/test/planned.tsv)

## Does the reply answer?

In the [masked comparison](readings.md), two agent sessions judged each distinct
display. In the main sample of 96 eligible questions without a reply prefix,
both readers credited a relevant added detail 16 times for Checked, none for
Ordinary, 37 for Old and 26 for the actual transcript. After eight visible words
those counts were 13, 3, 17 and 51 on 96 other questions. Checked received
**no** direct answers at either cut. Only four and nine recorded extracts
received direct-answer credit at these lengths.

The strongest caution came from inspecting repetition after grading. Across the
main and challenge samples, seven distinct generated displays got direct-answer
credit from both readers. Six contained a run of eight positions from older
speech. Narrow gave the remaining reply unchanged on eleven questions at the
same prefix length. These readings measure textual fit, with no verification of
facts. The evidence supports a limited use for cross-turn alignment in choosing
an upcoming word. Reliable answers that carry the particular request through
several new positions remain open.

## Sources

Contains Parliamentary information licensed under the
[Open Parliament Licence v3.0](https://www.parliament.uk/site-information/copyright-parliament/open-parliament-licence/).

Tomaž Erjavec et al.,
[ParlaMint 5.0](https://www.clarin.si/repository/xmlui/handle/11356/2004),
CLARIN.SI, 2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Matthew Coole encoded the UK component. We tokenized, folded case, paired and
excerpted turns, and constructed hypothetical continuations. The examples above
use question IDs `ParlaMint-GB_2022-02-10-commons.u77` and
`ParlaMint-GB_2022-07-21-commons.u151`. The two aligned reply sources are
`ParlaMint-GB_2015-06-22-commons.u209` and
`ParlaMint-GB_2019-04-10-commons.u269`.
