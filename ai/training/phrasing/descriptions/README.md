# Who occupies the position after “was shot by”?

> The film The Shawshank Redemption was shot by **Roger Deakins**

This continuation required two uses of the same inferred word. It let the
program **find a new name** and then **choose that name**. Allowing the word to
do either job alone produced `american`.

1. The selected film article is training row 7,003,789. The direct rule has
   evidence for `american` there. Elsewhere, that Mass follows `was shot by`.
2. Align on `was shot by` in other rows with `film` nearby. There are 37
   distinct eligible titles in the next position. Read the introductions
   belonging to those titles. Nine use the spelling `cinematographer` near
   Start. It wins the comparison below.
3. Now look for headings whose articles _mention the film_. Row 4,185,683 has
   the new word at position 10 and the complete film title at 79. Its heading
   supplies Roger Deakins, worth three points against two for `american`. The
   entire Collection `by Roger Deakins` occurs nowhere in the training text.
   Positions and row numbers start at zero.

This worked for seven of 25 films under the same phrasing, including one
alphabetical tie. The **same nine headings** supply the evidence for all 25.
This is one learned association applied repeatedly. It accounts for all seven
improvements from adding a word on the [new test](prompts.tsv). Three decisions
got worse in other groups.

## Separate the two changes

The [first experiment](../README.md) was fairly stable under rewording but often
returned the same name for different requests. We used that test and the
[earlier names](../../names/questions.tsv) for development here. We compared
dozens of choices about direction, position windows, spelling overlap,
thresholds, the supply of names and the priority of each kind of evidence.

We made two changes, tested separately.

### Direct evidence over more positions

Keep the original subjects, origins, candidates, outside rows and exact scoring.
Add short titles from up to 2,048 positions of the subject's introduction, using
the usual-capitalization checks from the outside rows. Also look up the subject
in other training rows and try **the headings of those rows**. Require a short
heading with usually capitalized endpoints and a matching cue in its first 20
positions. As in the earlier experiment, sample up to 8,192 subject occurrences.
If more than 128 headings qualify before checking the cue, keep only those with
the subject observed at offset 30 or earlier.

Give one point each for a mention in either direction in these longer
introductions, at least three exact final prompt Masses witnessed before the
candidate, and support in two other rows as in the first study. For each
distinctive cue give one point for appearing in the first 20 positions of the
candidate's introduction and one for occurring **before** the candidate by at
most five places in the subject introduction. Double these last two votes for
the rarest cue. Give one extra point if any cue precedes the name by at most two
places. Break ties as before using directional distance here.

### Infer another description from Mobility

[Similarity from Symbols](../../../symbols.md) proposes alignment by Mass to
find Mobility, then using Mobility to investigate Meaning and vice versa. We
tested a small version of that loop.

- Look at the final three prompt Masses following the subject, or two if
  necessary. Require at least one distinctive cue in the ending. Align
  occurrences, keeping the longest eligible title at the very next position. Use
  the same 8,192 cap. Exclude all possible answer titles and visible titles.
  Skip the subject article and any of these observed intervals with the subject
  visible within the surrounding 24 places.
- Require at least 12 distinct remaining titles. Prefer witnesses with a second
  shared origin if that still leaves 12. Use the rarest other known alphanumeric
  prompt Mass outside the subject and ending, if it occurs at most once per
  hundred training positions. This can bring `film` back into the comparison.
- Read the introductions for the remaining titles. Count the distinct titles
  using word $w$ in their first 20 positions. Require at least four and at least
  one in 30, with an alphabetic spelling occurring at most once per thousand
  corpus positions. Choose the highest $C(w)^2 / F(w)$, where $C$ counts those
  titles and $F$ counts all training occurrences. This rewards repetition while
  discounting ubiquitous words. Settle ties by larger $C$ then first recorded
  spelling.
- If the chosen word already matches a cue under the spelling rule, make no
  change. Otherwise allow it both for finding new names and for the opening and
  proximity votes, with the same double vote as the rarest original cue.

For example, frequency alone chose `refer` on the first example. Looking at
titles **before** that ending suggested `surname`. The chosen word is a fallible
clue to what a name can represent. The procedure has no fixed concept for a
camera or a class of filmmakers.

## A separate test

The [plan](plan.md) fixed all-four success as the primary measure and the
`shot by` prediction as a specific check. Four agents chose 25 subjects each,
without examining our corpus. They used two non-Wikipedia references per
subject. We fixed the wording and requested subjects with two distinct answers
of comparable kinds. There are 178 distinct URLs across 64 hosts in the
[answer file](answers.tsv). No subject or prompt repeats either development
panel. Of 196 distinct answers, four recur from the earlier names and 14 from
the first experiment. We recorded [digests](protocol.sha256) for the code, plan
and prediction files from both sources before opening these references. Both
runs reproduced byte for byte with Python 3.12.

Two groups repeat earlier question patterns with new subjects. The other two
change the wording and ask about other credits. The films favor prominent works
and award nominations, the books mostly English-language children's classics,
and the place questions jurisdictions with distinct capital and largest city.
Ambiguous titles, varied credit spellings, different census years and naming
conventions can all affect results. The goal is exact match to the recorded
completion. Both phrasings of each request go in separately.

| 2026, out of 100 prompts and 25 subjects per group | Prior hits | Direct hits | Added word hits | Prior all four | Direct all four | Added word all four |
| -------------------------------------------------- | ---------: | ----------: | --------------: | -------------: | --------------: | ------------------: |
| Film director and cinematographer                  |         30 |          46 |              53 |              0 |               0 |                   4 |
| Film director and composer                         |         40 |          56 |              54 |              3 |               6 |                   5 |
| Author and original illustrator                    |         56 |          69 |              69 |              5 |              11 |                  11 |
| Capital and largest city                           |         49 |          53 |              52 |              2 |               4 |                   3 |
| **Total**                                          |    **175** |     **224** |         **228** |         **10** |          **21** |              **23** |

The larger improvement came from the **direct** changes. Adding the word then
helped four complete film blocks and cost two complete blocks elsewhere. For
example, `Atonement is a film directed by` supplied the extra word
`screenwriter` and displaced Joe Wright. In the city questions
`by population is` supplied `sovereign` and cost an answer. Returning the same
name after a change of request happened on 65/200 comparisons before either
change, 34 with direct evidence and 31 after adding the word. One block reversed
both answers consistently.

| Procedure                                      | Exact /400 | Both phrasings /200 | Correct switches /200 | All four /100 |
| ---------------------------------------------- | ---------: | ------------------: | --------------------: | ------------: |
| Earlier joint rule                             |        175 |                  74 |                    30 |            10 |
| Direct                                         |        224 |                  95 |                    62 |            21 |
| **Add the inferred word**                      |    **228** |             **100** |                **64** |        **23** |
| Add only for finding names                     |        224 |                  95 |                    62 |            21 |
| Add only for comparing names                   |        222 |                  94 |                    60 |            19 |
| Infer from preceding titles                    |        213 |                  84 |                    60 |            18 |
| Choose most repeated spelling                  |        223 |                  92 |                    60 |            19 |
| Omit new headings found by reverse search      |        206 |                  91 |                    52 |            19 |
| Keep earlier inventory only                    |        202 |                  89 |                    47 |            17 |
| Reverse direction within subject article       |        149 |                  56 |                    26 |             7 |
| Omit opening votes after finding names         |        179 |                  75 |                    42 |            15 |
| Omit proximity votes within subject article    |        177 |                  71 |                    38 |            10 |
| Omit points and ties from final prompt overlap |        224 |                  99 |                    64 |            24 |
| 2023 earlier joint                             |        129 |                  52 |                    19 |             5 |
| 2023 direct                                    |        138 |                  59 |                    24 |             9 |
| 2023 with inferred word                        |        140 |                  62 |                    24 |            10 |

These extra checks compare many alternatives. Eleven primary 2026 choices needed
an alphabetical tie break. Sharing those credits instead gives 226.67 hits. The
answer was available among the proposals on 303 direct questions and 310 with
the word. Twenty-seven hits required reverse heading search. None of the 400
whole prompts with the reference occurred in training. In 60 of the 228 hits the
complete answer had followed the last three Masses somewhere. None of the seven
gains had.

### How much evidence underlies the camera result?

Of 25 `shot by` requests in 2026, direct positions, raw repetition and preceding
titles each got zero. Adding `cinematographer` yielded seven hits, six requiring
a name previously unavailable. The same seven were correct on the second
phrasing explicitly containing that word. Four films got all four. The
[older, overlapping source](../../corpus/README.md) gave three hits from the
change and none on direct evidence. On that source raw repetition also found the
word. Only one film's `shot by` answer was correct in both snapshots.

We checked effective repetition afterwards. There were 35 to 37 titles eligible
for learning on the later source, with the very same nine supporting
`cinematographer`. Removing any single title preserved the inferred spelling. We
then removed observations where the available introduction or short heading on
either side contained a subject or answer spelling from any of the three film
groups in these studies. Requiring different source rows also left 32 to 34
titles. The word still won in all 25 cases. In 2023 there were 20 or 21 titles
with the same five supporting the word and the same outcome of both checks. All
five also occur among the later nine. The film exclusions removed only
non-supporting titles in both sources. These checks cover the prepared
introductions and short headings. They cannot exclude occurrences elsewhere in
the original articles.

## Reproduce

Use the [parent setup](../README.md#reproduce) for both sources. Numbers and the
alternative names for each question remain in
`tmp/symbols/phrasing/descriptions/`. In the evidence files `2049` denotes an
absent position.

```sh
python3 -m unittest ai.training.phrasing.descriptions.test_run
python3 -m ai.training.phrasing.descriptions.run --ask 'The film The Shawshank Redemption was shot by'
for panel in names previous
do
  python3 -m ai.training.phrasing.descriptions.run --panel "$panel"
  python3 -m ai.training.phrasing.descriptions.score --panel "$panel"
done
for source in structured encyclopedia
do
  python3 -m ai.training.phrasing.descriptions.run --source "$source"
  python3 -m ai.training.phrasing.descriptions.score --source "$source"
  python3 -m ai.training.phrasing.descriptions.audit --source "$source"
done
sha256sum -c ai/training/phrasing/descriptions/protocol.sha256
```
