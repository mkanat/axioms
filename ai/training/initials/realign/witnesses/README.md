# Where does the long form begin?

**Positions learned from unambiguous examples recovered 1,226 of 1,231
independently marked starts.** Taking the nearest possible initials recovered
1,196. All 30 changed starts were gains. Simply skipping `of` accounted for most
of that difference. Repeatedly reassigning ambiguous examples produced no
further gain here.

Consider test paragraph 862707, opening parenthesis at column 61. In
`Australian and New Zealand Army Corps ( ANZAC )`, both `Australian` and `and`
can supply the first letter. The nearest choice starts at `and`. The learned
positions and the simpler learned omission list both start at `Australian`.
Three other pages put the full span after `ANZAC` inside parentheses, including
training paragraph 69513290, column 45.

In the terms of [Similarity from Symbols](../../../../symbols.md), the visible
letters are part of the **Mass**. Uppercasing their first positions makes
`Australian` and `and` indistinguishable there. Changing the origin from one
side of the pair to the other reveals where the longer **Collection** can occur.
This is evidence about **Mobility** and a check on a proposed shared
**Meaning**. The marked span can include words which contributed no letters. For
instance, the three marked occurrences of `GNU General Public License` scored as
misses when the selection began at `General`. That word could still be the
source of `G`.

## Independent marks for test queries

In the [English Wikipedia split](../../../corpus/articles/README.md), 25,699 of
406,365 opening parentheses in test introduced a single token of two to seven
ASCII capitals followed by a closing mark. Among those, 15,398 had an
initial-letter alignment in the preceding ten tokens, 3,659 had multiple
alignments and 3,377 had multiple possible starts. The last group supplies the
queries. Each candidate includes every token from the proposed start through the
token just before `(`, which must supply the final letter.

The scan of 6,249,159 training pages found 452,103 candidate Reverse marks and
775,861 candidate Start marks before any letter matching. **Reverse** requires
the exact initials followed by the candidate inside parentheses. **Start**
requires a paragraph to begin with the candidate followed by the parenthesized
initials. Each check rejects competing widths. **Agree** requires both orders to
identify the same span on two distinct witness pages. The choices never see
these labels. Some underlying pages can also have supplied training examples.

The table counts test queries. Except for the withheld-page checks below,
witness pages come from training. **Near** takes the closest eligible earlier
letter at each step. **Single** counts selections in training instances with
only one possible selection. It chooses the most frequent legal pattern of
contributing positions among cases with matching case and omission marks. It
checks up to eight preceding signs and shortens the match as necessary. The
[parent plan](../plan.md) specifies the counts and tie rules. Other studies have
used the same test articles.

| Evidence                       | Queries | Single |  Near | Single only | Near only |
| ------------------------------ | ------: | -----: | ----: | ----------: | --------: |
| Reverse                        |   1,231 |  1,226 | 1,196 |          30 |         0 |
| First per distinct folded pair |     739 |    736 |   719 |          17 |         0 |
| Outside repeated passages      |   1,120 |  1,116 | 1,092 |          24 |         0 |
| Reverse on at least two pages  |     808 |    804 |   780 |          24 |         0 |
| Start                          |   1,558 |  1,537 | 1,488 |          50 |         1 |
| Agree                          |     919 |    918 |   895 |          23 |         0 |

The 30 Reverse gains occurred on 29 query pages and 17 distinct pairs of short
spelling and folded long form. Reverse had 34 conflicts among widths, Start
had 58. Where each gave a unique label they agreed 919 times out of 922. A
unique matching article title and Reverse agreed 784 times out of 785. Reverse
supplied 446 further queries without a unique title. These checks overlap. A
second page can use copied wording. Even identical evidence from many pages can
include an introductory phrase, as the [development examples](development.md)
illustrate.

## What accounts for the gain?

| Choice on the same 1,231 Reverse queries   | Correct | Single only | Alternative only |
| ------------------------------------------ | ------: | ----------: | ---------------: |
| Earliest possible start                    |      22 |       1,209 |                5 |
| Favor capitalized words                    |   1,183 |          44 |                1 |
| Use the omission list, then favor capitals |   1,186 |          41 |                1 |
| Nearest                                    |   1,196 |          30 |                0 |
| Skip only the literal `of`                 |   1,219 |           8 |                1 |
| Use the learned omission list              |   1,222 |           4 |                0 |

The [one-word control](sensitivity.md) was added after development and before
test access. Of the 30 gains against Near, 22 came from just 52 queries with
initial `O` and a possible start at `of`. The other 11 queries beginning with
`O` were ties. Among the 1,168 queries beginning with other letters, the learned
choice gained eight starts across six distinct pairs.

In a [post-score inspection](test.errors.tsv), at least one of Near, Single or
either omission rule missed in 39 cases. We found that the learned omission list
already recovered all eight gains against skipping only `of`. The four gains
against that learned list were already correct with Near. The practical evidence
here is for choosing consistently among plausible starts. The advantage over a
strong omission rule is small.

## Transfer and reassignment

Only three Reverse labels had no literal forward occurrence of their folded long
name with those initials in training. Both Single and Near recovered two. With
witnesses from development alone they tied on all 53 Reverse queries. Start with
development witnesses showed 44 gains and no losses in 137 queries, spread over
just five distinct pairs.

To remove reuse of witness pages, we learned positions on training portions 0
and 1 and looked for marks solely in 2 and 3. The last column also excludes the
entire half of the short-spelling inventory containing the query. This reduces
the available training data as well as withholding the spelling.

| Evidence | Queries |  Near | Skip `of` | Learned omissions | Positions | Positions excluding spelling group |
| -------- | ------: | ----: | --------: | ----------------: | --------: | ---------------------------------: |
| Reverse  |     959 |   934 |       949 |               951 |       955 |                                953 |
| Start    |   1,268 | 1,212 |     1,240 |             1,253 |     1,255 |                              1,255 |

On disjoint Reverse, the last choice gained six and lost two against skipping
`of`. Away from initial `O`, it gained six and lost two against Near. This
leaves limited evidence of transfer beyond the most conspicuous word.

On the main Reverse check, letting each training half assign the other half's
ambiguous examples changed one start from correct to incorrect. The first and
last reported passes gave the same starts here. This does not establish
convergence of the underlying assignments. In the separate one-way sequence of
disjoint page groups, using earlier provisional choices and using only definite
evidence yielded identical starts. These results concern identifying an already
written expansion. Open completion is tested [separately](../plan.md).

## Records

- The [fixed plan](plan.md), [development observations](development.md),
  [additional control](sensitivity.md) and [replay instructions](replay.md)
  describe the chronology and checks.
- The complete test tables cover [eligibility and conflicts](test.coverage.tsv),
  [agreement between sources](test.sources.tsv),
  [paired comparisons](test.scores.tsv) and
  [concentration by initial](test.of.tsv).
