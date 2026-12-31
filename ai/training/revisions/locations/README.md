# When a repeated word becomes a useful origin

Suppose we can follow `June` from one version of a paragraph into another. Can
that give us a particular period, then an occurrence of `The`, and finally the
location of a word we have concealed? [It can](examples.md). The same chain can
also overwrite a correct answer when new writing appears between an origin and
the hidden word.

This experiment asks how to reuse a newly observed position as an origin, as
suggested in [Similarity from Symbols](../../../symbols.md). It gives the writer
two passages with many words hidden. It tests **where a word goes**, given its
earlier position. A writer completing an unseen passage does not have this much
information.

In the [construction experiment](construct/README.md) even the positions are
gone. The writer receives the complete earlier text and the later text with
unknown material removed. It must decide how many words to insert, if any, and
deliver the whole paragraph.

## What the writer knows

We use two [English Wikipedia extractions](../../corpus/revisions/README.md). An
article is the unit for deciding whether a spelling is unique. A paragraph is
the unit for locating an occurrence. Work on one article at a time, with no
state transferred to the next. No pretraining, link data, revision dates or
previously selected matching passages enter the predictions.

1. Conceal one eighth of case-folded spelling families on both sides. Block
   every occurrence, including punctuation and capitalization variants. Keep
   boundaries and lengths. Ask about positions of concealed alphabetic spellings
   occurring exactly once in the earlier article, **including those which
   disappeared later**.
2. For each eligible earlier paragraph choose the later paragraph sharing the
   most disjoint visible three-token Collections in order, with each Collection
   unique in both articles. If none exists, abstain for this whole paragraph.
   Separately repeat the experiment on first paragraphs, always using the later
   first paragraph. The [initial check](../../corpus/revisions/checks.md)
   explains the pairing and masking.
3. Give the writer only local integers for visible Masses, unmatchable zeros for
   the concealed positions, the earlier positions in question and
   correspondences between visible unique words or triple centers. It can
   propose **any** later coordinate. It receives no spelling to find and no
   restriction to concealed slots. Spelling identity is literal throughout,
   apart from the initial concealment rule.
4. Write decisions for every query. Afterward select one query per earlier
   paragraph by digest of the earlier spelling, identically for all methods. A
   correct answer places that exact spelling at the specified coordinate. An
   absent word can never score. Record abstentions as well as errors.

This use of Mass and positions supplies evidence about observed Mobility.
Locating a spelling does not determine which Meaning it has in either passage.

## The reciprocal operation

Take the nearest paired earlier position `a` to a question at `p`. If `a` is
paired to `b`, project the question to `q = b + p − a`. Ties prefer the earlier
origin. Use this first for visible positions, then for the concealed questions.

- **Initial origins** are visible spellings observed once in each article that
  occur in the selected pair of paragraphs.
- **Expansion** tries the projection at each remaining visible position. Require
  the proposed later position to be free, visible and occupied by the same Mass.
  Require projection in the opposite direction to return to exactly the original
  position. Add every passing pair at once.
- **Repetition** uses these new pairs as additional origins for the next round.
  Never dislodge a previous pair. Stop at the first round with no addition. Each
  productive round reduces the number of free positions.
- **Readout** projects the original query in the earlier-to-later direction.
  Also try requiring the nearest origins on both sides to propose the same
  answer. The [plan](plan.md) specifies the one-way controls, both-side
  proposals, tie reversal and identity checks.

For example, if a visible period at 9 matches one at 65, `The` at 10 could
correspond to `The` at 66. The return operation must agree. Once that succeeds,
the new origin would put a hidden position 11 at 67. The
[three worked cases](examples.md) show intermediate assignments, failures and
what happens when one observed correspondence is forbidden.

## Development

The rehearsal covered the earlier one-eighth sample of pages. The following
[whole-partition results](results/dev/full/scores.tsv) **include** that sample.
These two looks at the data are related. The final method and checks were fixed
before the separate test release.

The writer received 1,061,379 queries. Scoring kept one per eligible paragraph,
giving **500,293** questions across 61,519 pages. Only 276,849 selected words
survived somewhere on their page, and only 269,920 occurred in the assigned
paragraph. This last count bounds success given that paragraph choice.

| Method                                           | Offered |   Exact |  Wrong | Gains vs initial | Losses vs initial |
| ------------------------------------------------ | ------: | ------: | -----: | ---------------: | ----------------: |
| Same position from Start                         | 277,617 | 210,736 | 66,881 |            2,106 |            54,466 |
| Same position from End                           | 278,302 | 216,832 | 61,470 |            1,984 |            48,248 |
| Nearest unique triple center                     | 277,711 | 263,764 | 13,947 |            3,639 |             2,971 |
| Initial unique Masses                            | 275,635 | 263,096 | 12,539 |                0 |                 0 |
| One round                                        | 275,636 | 263,969 | 11,667 |            1,036 |               163 |
| Two rounds                                       | 275,640 | 264,295 | 11,345 |            1,403 |               204 |
| To stability                                     | 275,640 | 264,370 | 11,270 |            1,499 |               225 |
| To stability, require agreement around the query | 257,044 | 255,300 |  1,744 |              500 |             8,296 |
| Earlier-to-later expansion only                  | 275,639 | 264,377 | 11,262 |            1,509 |               228 |
| Later-to-earlier expansion only                  | 275,642 | 264,406 | 11,236 |            1,534 |               224 |
| Reciprocal, permit proposals from both sides     | 275,643 | 264,473 | 11,170 |            1,589 |               212 |
| Ignore identity during expansion                 | 275,642 | 263,072 | 12,570 |              609 |               633 |
| Rotate visible unpaired later Masses             | 275,634 | 262,664 | 12,970 |               17 |               449 |
| Pair equal counts by occurrence number           | 279,354 | 267,405 | 11,949 |            4,977 |               668 |

A gain means a correct placement where the reference failed. Losses count the
reverse. The comparison includes abstentions. The evidence favors keeping the
identity of a visible Mass when adding positions. It gives little reason to
demand the return projection. Both one-way variants recovered more exact
positions overall than the reciprocal nearest method.

**Did further rounds actually change answers?** The initial 5,058,204 origins
admitted 12,328,257 more in the first round, 74,885 in the second and 36,588
later. Some paragraphs reached eight productive rounds. Only
[726 answers](results/dev/full/rounds.tsv) changed from the first round to
stability. Of these, 463 became correct and 62 lost correctness, across 450
pages with a net gain and 59 with a net loss. Of the 463 gains, the nearest
triple or ordinal method already solved 451. At least one of the one-way
expansions solved each of the 463. The union of correct answers is a diagnostic.
It cannot tell a writer in advance which method to trust.

**Can an earlier assignment be necessary?** We replayed each gain and loss from
scratch, prohibiting one first-round assignment at a time. This made 26,642
separate checks. For 74 gains a single prohibition reversed the gain. It also
reversed 7 losses. Suppressing the particular final origin nearest the question
reversed 242 gains and 58 losses. Alternative origins can sometimes recover the
same answer. See the [intervention protocol](interventions.md) and
[counts](results/dev/full/effects.tsv).

## A stronger source of origins

Pair first use to first use, second to second and so on within each paragraph
pair **when the visible counts of that Mass are equal**. This control beat
expansion from unique origins in the rehearsal. The
[follow-up](interval-plan.md) asks whether the new correspondences can define
smaller intervals where counts agree even if the full paragraph counts differ.
The endpoints must be consecutive existing origins in both versions and in the
same order. Start and End can delimit such an interval. They never vote on the
final position.

| Procedure starting with equal paragraph counts              |   Exact | Gains vs paragraph counts | Losses |
| ----------------------------------------------------------- | ------: | ------------------------: | -----: |
| Paragraph counts only                                       | 267,405 |                         0 |      0 |
| One pass of equal counts inside intervals                   | 267,524 |                       187 |     68 |
| Repeat local counts to stability                            | 267,525 |                       187 |     67 |
| Reverse ordinal within each new interval                    | 267,070 |                       178 |    513 |
| Repeat reciprocal position alone                            | 267,517 |                       212 |    100 |
| Try local counts first, then positions, reopening intervals | 267,582 |                       288 |    111 |
| Try positions first, then local counts, repeating           | 267,582 |                       288 |    111 |

Allowing unequal paragraph counts outright, pairing as far as both have
occurrences, recovered 262,435. Keeping the count condition and adding local
order helped. Yet even with 3,045 more origins after the first local count pass,
there was **one** further gain over that pass and no loss. The
[interval totals](results/dev/full/interval-scores.tsv) and
[rounds](results/dev/full/interval-rounds.tsv) give the alternatives and
abstentions.

On [direct page comparisons](results/dev/full/pages.tsv), the local interval
rule improved 182 pages over paragraph counts and harmed 65. Applying local
counts and positions starting with counts improved 279 pages and harmed 108. The
two orders of application have identical aggregate exact counts, yet each gained
one exact answer where the other failed.

## Where the result applies

| Development check                              | Questions | Initial | Reciprocal to stability | Equal paragraph counts |
| ---------------------------------------------- | --------: | ------: | ----------------------: | ---------------------: |
| First paragraphs by position                   |    43,889 |  39,420 |                  39,629 |                 40,246 |
| One question per page                          |    61,519 |  34,280 |                  34,400 |                 34,685 |
| Strict paragraph match from visible words      |   116,933 | 115,503 |                 115,773 |                116,051 |
| Unique survivor in a differing passage         |   101,924 |  91,754 |                  92,968 |                 95,078 |
| Unique survivor displaced from both boundaries |    23,908 |  17,476 |                  17,936 |                 18,852 |

The [first-paragraph panel](results/dev/leads/scores.tsv) fixes which paragraph
to use regardless of similarity. It still requires an eligible earlier query.
The [joint method](results/dev/leads/interval-scores.tsv) reached 40,269 exact
placements there when starting with local counts. The last two rows above use
survival and location information available only for scoring. They can overlap
with other rows. Among the 223,444 earlier queries whose word disappeared
altogether, reciprocal expansion still proposed 6,252 positions, all wrong. The
method has no general test for disappearance.

Every gain or loss of the final reciprocal step against one round occurred on a
pair of differing paragraphs. Earlier modification dates help check whether this
can include differences from the two extractions. Among 14,406 questions from
pages dated before October 2023 there was one such gain and no loss. The January
2024 onward group had 460 gains and 62 losses in 483,138 questions. The
remaining two gains were in the buffer months. See the
[full](results/dev/full/pages.tsv) and
[first-paragraph](results/dev/leads/pages.tsv) counts. These are differences
between observed versions, with no attempt to attribute individual changes to
editors.

[Reproduction](reproduce.md) includes the masked input format, executable checks
and all per-method counts. [Checks by page](page-check.md) separately audit the
position files against the original words and the sampled single-origin
comparison.
