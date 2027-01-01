# Three substitutes that have never appeared together in pairs

Using the Brown word map on 600 new books, the readers accepted **413 of 600
triples** (68.83%), rejected 183 and were uncertain about four. Here **none of
the three pairs of substitutes had ever shared a Brown training sentence**. Even
counting only the 130 triples rejected by both initial readers gives a failure
rate well above 5%.

In `pg34754` paragraph 1809, “The court believed him to be such” became “The
audience expected me to be such.” All seven edits passed unanimously. In
`pg4340` paragraph 307, “Bertram smiled a quiet smile” became “Bertram loved a
cool happen.” The single change from “smile” to “happen” already broke the noun
phrase. Both readers rejected every version containing it.

| Applied to 600 different books | Exact | Accepted alternative | Failed | Uncertain |
| ------------------------------ | ----: | -------------------: | -----: | --------: |
| No edits                       |   600 |                    0 |      0 |         0 |
| Three singles separately       |     0 |                1,537 |    251 |        12 |
| Three doubles separately       |     0 |                1,382 |    406 |        12 |
| One triple                     |     0 |                  413 |    183 |         4 |

There were no abstentions. Of the 183 failed triples, 171 had a failed single.
The other 12 had three passing singles. Thirty triples passed despite a failed
single.

## What happened when the singles passed?

The 392 cases with three passing singles yielded **379 passing triples, 12
failures and one uncertainty**. Their 1,176 doubles yielded 1,161 passes, 11
failures and four uncertainties. In 377 cases all six simpler edits passed. Of
those triples, 370 passed, six failed and one remained uncertain.

Counting once per book, **19 of 392** (4.85%) had at least one failed double or
triple. Another three had only unresolved and passing combinations. Counting
these three as failures gives 5.61%. So this check does not settle which side of
5% the rate falls on.

The precise number of apparent interactions depends heavily on judgments. Among
the 347 qualifying cases with decisive initial agreement on every variant, only
one failed. In `pg55663` paragraph 2151 both readers accepted “towards the
middle of the morning determine sea and wind went down” after “watch” changed to
“determine.” A different pair rejected “determine bottom and wind” after “sea”
changed to “bottom.” The objection that “determine” has no syntactic role looks
applicable to the single too. Even this unanimous case is weak evidence of an
interaction.

As a sensitivity check, let every unresolved grade go either way, including
singles that determine eligibility. The lowest possible failure fraction is
19/396 and the highest is 26/396. Treating _every_ decision sent to review as
open gives extreme bounds of 1/431 and 89/435. These ranges measure sensitivity
to judgment alone.

As a diagnostic across all 2,400 doubles and triples, allowing each when its own
component singles pass admits 1,699 grammatical outputs, 25 failed and six
unresolved. It excludes 96 grammatical, 564 failed and ten unresolved. This
check requires external grammar judgments. The word map alone cannot identify
the accepted singles.

## Which combinations were available?

For every pair of replacement words, check whether they occurred in the same
training unit **in either order, at any distance**. Exclude the entire triple if
even one pair did. Keep case and supplied tokenization throughout. The
[Brown map](../plan.md) uses 932 fixed substitutions learned from 919,318
training tokens in sentences. The [book map](../books/plan.md) uses 1,212
substitutions from 100,000,002 PG-19 training tokens in paragraphs. The source
word alone determines its substitute. Eligibility and proximity depend on the
held paragraph.

The Brown map can produce 404 distinct replacements. Among the 81,406 unordered
pairs of different replacements, 55,388 never shared a training sentence. For
the book map, only 28,029 of 733,866 pairs never shared a training paragraph.
The maps also differ in vocabulary, minimum evidence, reciprocity and match to
this test corpus. The comparison cannot isolate the effect of training size.

We checked 2,523,004 paragraphs in 2,000 fresh PG-19 book IDs. Of the 410,365
capital-initial paragraphs with 6–45 tokens and a separate final period,
question mark or exclamation point, 394,547 occurred once in this slice and
matched neither training source. A paragraph may contain several sentences. A
title is a corpus ID. Authors and editions may recur.

| Fixed map | Spacing      | Eligible paragraphs | Titles | Paragraph spans | Title spans  |
| --------- | ------------ | ------------------: | -----: | --------------- | ------------ |
| Brown     | Any          |              96,444 |  1,885 | 2 / 11 / 42     | 2 / 3 / 39   |
| Brown     | Two adjacent |              19,029 |  1,640 | 2 / 7 / 41      | 2 / 3 / 31   |
| Books     | Any          |                   4 |      4 | 15 / 19 / 26    | 15 / 19 / 26 |
| Books     | Two adjacent |                   0 |      0 | —               | —            |

Spans show minimum, median and maximum of each paragraph's or title's shortest
eligible distance from first edit to last. Two adjacent means at least one
adjacent pair. All three source words and all three substitutes must be distinct
within their respective sets. The [plan](plan.md) initially allowed repeated
targets. This gave 96,675 Brown paragraphs across 1,885 titles at any spacing
and 19,078 across 1,643 with two adjacent. One initially designated triple
repeated a target. We added the distinct-target requirement before any grading.
The book map is one-to-one.

For Brown we took the first 600 titles with adjacent changes in the fixed digest
order. Within each title we minimized the closest gap, then span, then used the
specified digest tie-breaker. All three changes were consecutive in 132 titles,
and the median span was three. The 1,800 edits used 605 directed substitutions.
Their 1,800 replacement pairs covered 1,506 distinct unordered word pairs. A
separate scan checked that every one was absent from every training sentence.

## Four rare cases from the book map

Only four of 394,547 fresh paragraphs meeting the length and punctuation
criteria qualified, roughly one in 99,000, and **none with adjacent edits**.
Their spans were 15, 18, 20 and 26 tokens. All 12 pairs were distinct and passed
the same direct check against training paragraphs. We judged all four as a
separate descriptive census. One title, `pg1198`, appears in both panels with
different paragraphs. We never pool the panels.

**All 28 changed paragraphs passed unanimously** (12 singles, 12 doubles and
four triples). The four originals counted as exact. There were no failures,
uncertainties or abstentions. For example, in `pg5871` paragraph 1035 the
changes were “telephone” to “telegraph,” “upstairs” to “downstairs” and “cellar”
to “cave.” Four cases cannot establish a low failure rate.

## Reader design and scope

The 604 originals counted automatically as exact, even if the original was a
fragment or had nonstandard grammar. A changed text can therefore fail because
of a preexisting issue. All 4,832 texts were distinct. Seven fresh pairs of
GPT-6.2 Sol readers at high effort each saw a different variant of each
paragraph. They received only shuffled, numbered paragraphs from both panels.
The [rubric](../plan.md#reader-instructions) asks about grammar alone. A
separate GPT-6.3 Astra reader at medium effort for each pair judged every split
or uncertainty blind to the votes. In the Brown panel initial readers agreed
decisively on 3,868 of 4,200 changed texts. Reviewers accepted 65, rejected 239
and left 28 uncertain. No decision was reused from an earlier experiment.

We measured every designated case. There is no sampling uncertainty within that
fixed set. The 5% practical benchmark corresponds to 30 of 600 titles. For
planning only, assuming independent titles, the exact binomial test with 2.5%
per tail rejects at 19 or fewer or 42 or more failures. Power would be 99.9996%
at 1% and 99.575% at 10%. For a conditional count of 320 titles the
corresponding powers are 99.46% and 92.30%. Shared substitutions, related books
and fallible readers limit generalization.

## Reproduce

With [both corpora prepared](../../../../corpus/README.md), run from the
repository root. The first command regenerates the coordinates and coverage. The
second checks all selected pairs against the raw training rows. The third
restores the anonymous texts in `tmp/mobility-compose/unseen/`. Its
`manifest.tsv` links each map, title and paragraph to ballot IDs in order A, B,
C, AB, AC, BC, ABC. The last command alone replays the saved judgments.

```sh
python3 -m ai.training.mobility.transfer.compose.unseen.coverage
python3 -m ai.training.mobility.transfer.compose.unseen.test_unseen
python3 -m ai.training.mobility.transfer.compose.unseen.run --prepare
python3 -m ai.training.mobility.transfer.compose.unseen.run
```

The [Brown](brown.tsv) and [book](books.tsv) coordinates record the PG-19 ID,
zero-based paragraph number, three token indices and a mask of 7. Bits 1, 2 and
4 indicate the absence of pairs AB, AC and BC, with A, B and C in reading order.
In the [ballots](votes.tsv), `1a023` means item 23 in `1a.txt`. The next two
entries are independent votes. When required, the last entries record a review
decision and reason. P, F and U mean pass, fail and uncertain.
