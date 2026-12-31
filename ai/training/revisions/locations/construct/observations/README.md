# Should an earlier interval stay empty?

[Constructing a passage](../README.md) from two observations raises a problem.
If the earlier paragraph has `L D R` and the visible later paragraph has `L R`,
there are at least two explanations. The later writer may have removed `D`, or
the material may have been hidden by our experiment. Reconstructing `L D R` and
aligning it back to the earlier paragraph can succeed under either explanation.

The
[alignment of Collections](../../../../../symbols.md#alignment-of-collections)
asks which occupants can appear between two origins. Here we extend that
question to the same interval observed twice on another page. Did it remain
filled or become empty?

## Evidence and decision

Use the [6,145,904 training pages](../../../../corpus/revisions/README.md) in
their original paired form, with no artificial omissions. They contain
305,763,833 earlier and 321,479,958 later positions, with 4,360,043 distinct
spellings across the two versions. Keep punctuation, case, Start and End.
Training and evaluation pages have disjoint page IDs. Separate pages can still
repeat either material or formatting.

1. Take the first greatest alignment of equal Masses in order, as in the
   [construction experiment](../plan.md). Identify the proposed intervals `D` of
   one to four earlier tokens.
2. For each proposal, count other pages with exactly one `L D R` and no `L R` in
   the earlier lead. Count a **retention** if the later lead still satisfies
   those two conditions. Count a **contraction** if the later lead has exactly
   one `L R` and no `L D R`. An interval can lose both forms, acquire both, or
   appear several times. Keep those cases separate.
3. **Withhold a proposal** if some eligible page shows a contraction and none
   shows retention. Keep it if there is no relevant observation. Leave longer
   transfers unchanged.

The lookup uses only earlier spellings and previously issued proposals. Repeated
evaluation questions retrieve the same observations without updating the
training record. The first-paragraph samples, [decisions](plan.md),
[reproduction commands](reproduce.md) and
[separate check of repeated intervals](concentration-plan.md) make it possible
to distinguish broad evidence from the recurrence of a few spellings.

## Development observations

The writer proposed 317,924 intervals on the 62,713 paragraphs with individual
positions concealed. [Eligible earlier observations](results/dev/support.tsv)
existed for 232,405 proposals. Among the 43,723 with evidence of contraction,
**43,469 also had evidence of retention**. Simply seeing the interval become
empty somewhere is a poor reason to leave it empty in a new passage.

The primary rule therefore withdrew just 254 proposals on 247 pages. Of these,
218 were insertions where nothing was missing. Five were incorrect at a real
omission. **31 would have restored the exact missing run.** The cost of
withholding genuinely useful words matters especially when several runs must be
restored in one paragraph.

The first two score columns below count entire paragraphs. The third restricts
attention to the 29,885 cases where both copying the earlier paragraph and
copying the visible one fail. The last is a separate trial in which all 62,713
later paragraphs were already intact. In that trial any insertion is an error.
The presentations used identical writers.

| Reason to withhold an interval                                        | Exact after omissions | Gained / lost against original | Exact when both copies fail | Intact paragraphs damaged |
| --------------------------------------------------------------------- | --------------------: | -----------------------------: | --------------------------: | ------------------------: |
| None, original construction                                           |                39,005 |                          0 / 0 |                       6,296 |                     9,188 |
| Contraction and no retention                                          |                39,038 |                        54 / 21 |                       6,341 |                     9,053 |
| At least two contractions and no retention                            |                39,045 |                         42 / 2 |                       6,335 |                     9,090 |
| More contractions than retentions                                     |                39,080 |                       105 / 30 |                       6,388 |                     8,873 |
| Any contraction                                                       |                21,376 |                   229 / 17,858 |                       3,168 |                     7,645 |
| Main rule with wider origins                                          |                39,045 |                        53 / 13 |                       6,344 |                     9,052 |
| Main rule at both widths                                              |                39,033 |                         30 / 2 |                       6,324 |                     9,123 |
| Ignore retentions on unchanged pages                                  |                39,020 |                        68 / 53 |                       6,351 |                     9,018 |
| Expansion and no retention                                            |                38,976 |                         4 / 33 |                       6,295 |                     9,182 |
| Occupant always disappears on eligible pages                          |                38,525 |                       42 / 522 |                       6,231 |                     9,068 |
| Occupant always disappears given a single earlier occurrence anywhere |                38,938 |                        30 / 97 |                       6,307 |                     9,109 |
| No prior retention, even if unobserved                                |                18,712 |                   755 / 21,048 |                       3,098 |                     3,930 |
| Greatest paths disagree on proposal                                   |                39,213 |                      793 / 585 |                       6,902 |                     6,484 |
| Greatest paths disagree or main rule applies                          |                39,255 |                      855 / 605 |                       6,951 |                     6,320 |

Changing the direction of the evidence or asking only whether the spelling
disappears loses ground. The [paired scores](results/dev/scores.tsv) also show
**62 gains and 20 losses** when adding the main rule to agreement of all
greatest paths. Agreement and training history therefore make some distinct
decisions. The largest change in this table comes from permitting unsupported
transfers. Demanding a prior retention would discard 87,893 transfers, including
76,839 exact restorations.

The other omission experiments also differ. With whole spelling families
concealed, the main rule gained 46 and lost 37 against original construction.
With groups of four positions concealed it gained 73 and lost two. These use the
same evaluation pages. The results cannot be treated as independent
replications.

## Is this one repeated edit?

On individual omissions, [51 of the 54 gains](results/dev/withdrawals.tsv)
required just one withdrawal. These included 41 distinct earlier occupants and
48 distinct `L D R` intervals. The most common interval accounted for three
gains. [Thirty-nine gains](results/dev/concentration.tsv) involved a Collection
containing a letter, three involved digits and no letters, and nine involved
neither. There were 21 losses with a single withdrawal, all at distinct
intervals. The more permissive comparison of contractions to retentions gave 100
single-withdrawal gains from 85 different intervals.

A [date check](../../../../corpus/revisions/README.md#what-a-difference-means)
gives one gain and three losses for the main rule on 4,673 pages last modified
before October 2023. The 57,405 pages with modification days in 2024 or later
gave 53 gains and 18 losses. This is compatible with a contribution from actual
changes of writing. A change to a page need not affect its first paragraph.
Repeated templates or differences of extraction can produce apparent
contractions even on recently edited pages.

The [source check](results/dev/verified.tsv) independently verified 1,634
witnesses on 1,387 original training pages across 774,834 requests in the four
presentations. This check concerns the occurrence of both alternatives on a
page. It cannot establish that the later occupant corresponds to the same
Meaning or that a particular editor intended an insertion or deletion.

## Exclude complete repeats

The [overlap check](../../../../corpus/revisions/overlap-plan.md) excludes an
entire later first paragraph if it agrees after case folding with any paragraph
in either training extraction. The procedure itself used only the training
leads. This broader screen is for scoring.

The [development check](results/dev/overlap.tsv) left 62,617 pages. On the
individual omissions, adding the training withdrawal to the first path still
gave **53 gains and 21 losses**. Adding it to exact agreement at each gap gave
61 gains and 20 losses. A repeated complete paragraph accounts for one gain in
each comparison. Shared shorter sequences are still possible. Indeed, a repeat
of the earlier interval is needed for the withdrawal to apply at all.
