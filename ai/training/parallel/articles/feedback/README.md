# What if we use our own next word as the new origin?

The first two paragraphs in this test example supply different parts of a third.
Try it with the repository alone.

```sh
printf '%s\n' \
  '2007: Shanghai Art Fair, Shanghai, China.' \
  '2007: Beaux Arts Gallery, Permanent Exhibit, Miami, Florida.' \
  '2007: Miami Art Fair,' |
  python3 -m ai.training.parallel.articles.suggest --feedback
```

The third opening replaces Shanghai with Miami. Repeating the change in the
first paragraph's ending gives `Miami , China .` and End. Write the first two
positions `Miami ,` and look again. The final three positions are now
`, Miami ,`. The second paragraph supports continuing with `Florida .` and End.
The combined ending **Miami, Florida.** matches the author.

The same result occurred at cut 6 of row 725102 in
[the test article](https://en.wikipedia.org/?curid=32043347), using the last
sixteen paragraphs. This shorter version keeps just rows 725100 and 725101. The
two conditional revisions, which need a second supporting paragraph, keep China
in this shorter version. The text shortens and tokenizes English Wikipedia
contributors' November 2023 article, under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

Only **two** correct whole answers on the screened test set combined alphabetic
words from different earlier paragraphs into a sequence missing from every
initial plan. Both occurred in earlier article text. Repeating a whole-ending
vote raised the number of answers with an immediately repeated block from 81 to
180 and reduced correct endings from 3,440 to 3,425.

## How an emitted word affects the next one

Keep a complete plan from one earlier paragraph. At each step emit exactly the
first remaining token. Append it to the visible prefix and look again for a
matching origin in the earlier paragraphs. The new ending can replace the
unwritten plan. With no matching row, keep what remains. The generated tokens
never count as an independent observation. Never feed back an author token. End
stops the process. Once the opening grows beyond 64 positions, finish the most
recent plan through its End.

The [plan](PLAN.md) and [procedures](revisit.py) fix which units get support
from other rows. Each matching paragraph can propose its own literal ending and
a transfer of its repeated intervals. Vote by the first token, the first six
through End, or the whole remainder. The result selects one **complete** plan.
For instance, a single token can have three votes even when the three full
endings differ. The corresponding static controls finish the chosen ending
without looking again.

- `whole`, `six` and `one` are the three static procedures. `whole` had to
  reproduce the [original whole-ending forecast](../endings.py) on every cut.
- `whole_again`, `six_again` and `one_again` repeat the same choice after each
  output token. `initial_pool` repeats the one-position vote but admits only
  paragraphs that matched the original opening.
- `two_one` and `two_six` start from the whole-ending vote. They require two
  supporting paragraphs for the new choice at the specified horizon and none for
  the existing plan before replacing it.

The experiment uses the same test openings as the [main study](../README.md). It
was specified after some other results on these articles were known and before
measuring feedback on either split. Each method sees the same opening. The main
feedback screen excludes the current paragraph and every earlier row that
competed in any procedure at any step if they overlap with training under the
original test. The counts below use the same retained openings for all methods.
Exact scores ignore case and retain punctuation and End. The column for a
repeated block counts endings containing adjacent identical runs of three to
twelve alphabetic words. Intentional repetition can also qualify.

| Vote         |   Next | To six | Through End | Revised | Repeated block |
| ------------ | -----: | -----: | ----------: | ------: | -------------: |
| whole        | 16,333 |  5,281 |       3,440 |       0 |             81 |
| whole_again  | 16,333 |  5,258 |       3,425 |   1,735 |            180 |
| six          | 16,345 |  5,355 |       3,457 |       0 |             77 |
| six_again    | 16,345 |  5,295 |       3,422 |   2,214 |            173 |
| one          | 16,470 |  5,210 |       3,380 |       0 |             75 |
| one_again    | 16,470 |  5,271 |       3,370 |   3,632 |            160 |
| initial_pool | 16,470 |  5,270 |       3,367 |   2,802 |            188 |
| two_one      | 16,333 |  5,273 |       3,432 |     207 |             91 |
| two_six      | 16,333 |  5,273 |       3,438 |     138 |             84 |

The screen retained 26,162 openings on 3,723 pages, 738 fewer openings than the
initial screen. The reference endings contain 575,039 actual positions and 59
have a repeated block. Keeping the original whole vote emitted 581,358
positions. Repeating that vote emitted 599,578. Its 2,415 plan changes occurred
on 1,735 openings. A different source that offered exactly the same remaining
words did not count as a revision.

## Did the extra alignments help?

Wins and losses refer to the complete answer through End. The final two columns
give the net after dropping the ten largest articles or the single article with
the greatest positive contribution.

| Change                    | Wins | Losses | Net | Better pages | Worse pages | Drop ten | Drop best |
| ------------------------- | ---: | -----: | --: | -----------: | ----------: | -------: | --------: |
| whole_again vs whole      |   47 |     62 | -15 |           12 |          16 |        3 |       -35 |
| one_again vs one          |  155 |    165 | -10 |           36 |          38 |       36 |       -30 |
| six_again vs six          |   56 |     91 | -35 |           16 |          21 |      -16 |       -55 |
| one_again vs initial_pool |   33 |     30 |   3 |           11 |           8 |       10 |       -14 |
| two_one vs whole          |    3 |     11 |  -8 |            3 |           5 |       -3 |        -9 |
| two_six vs whole          |    4 |      6 |  -2 |            4 |           3 |       -1 |        -3 |

All three repeated votes lost to their static versions. In development,
repeating the one-position vote had gained 54 exact endings over its static
version. It lost ten here. It gained 61 through six positions, which did not
carry through to the end. Allowing freshly matching rows into that procedure
gained three over restricting the pool to the original rows. Omitting its
strongest page turned that gain into a loss of 14. Neither conditional revision
improved complete recovery over leaving the whole plan intact. Several small
changes are sensitive to article selection.

## Did the writer make a new combination?

A change of plan can leave the final text identical to an offer from another
initial paragraph. To exclude this, require at least two alphabetic words and
check that the entire final word sequence, ignoring case and removing all other
tokens, was absent even as a part of every initial proposal. The first count is
the number of such sequences issued, with repeats. The second counts exact
author recoveries among them, with case folded and punctuation, numbers and End
included. The next two columns additionally require words emitted under plans
from several earlier paragraphs.

| Vote         | Outside | Exact | From several rows too | Exact | Articles with both and exact |
| ------------ | ------: | ----: | --------------------: | ----: | ---------------------------: |
| whole_again  |   1,125 |     2 |                   776 |     2 |                            2 |
| six          |       0 |     0 |                     0 |     0 |                            0 |
| six_again    |   1,152 |     2 |                   799 |     2 |                            2 |
| one          |       0 |     0 |                     0 |     0 |                            0 |
| one_again    |   1,216 |     1 |                   853 |     1 |                            1 |
| initial_pool |     742 |     0 |                   309 |     0 |                            0 |
| two_one      |     154 |     1 |                   119 |     1 |                            1 |
| two_six      |      86 |     2 |                    70 |     2 |                            2 |

The successful combinations recur across methods. Across all methods they come
from just two cuts. Miami is one. The other, in
[the Bakersfield article](https://en.wikipedia.org/?curid=107521), used row
695748 to start the completion of row 695754 after position 17. It switched to
row 695752 after three positions. This omitted the first source's extra claim
about a national ranking and stopped where the author stopped.

Both sequences also occur in earlier article text. The normalized sequence
`miami florida` occurs in training at row 19773. The Bakersfield sequence,
`with very unhealthy according to the epa`, is absent from training. The
diagnostic asks about the set of offers at the initial cut. Supplying a
different word as the new origin can bring an old phrase into that set. The
identities of the selected source rows tell us where each emitted word came
from, without proving that no other row could have supplied that word.

## Which endings were recovered?

Every column after requests counts exact whole answers. `original` uses only the
main study's initial training overlap screen. `screened` checks every consulted
row. The remaining groups restrict this latter screen. `six_text` requires six
actual positions, `long` at least twelve, and `novel` at least two alphabetic
words in a full sequence missing from the visible article and training. `first`
uses the first selected cut of a paragraph if it survived.

| Subset     | Requests | Whole | Whole again | Six again | One again | Two for six |
| ---------- | -------: | ----: | ----------: | --------: | --------: | ----------: |
| all        |   32,005 | 4,196 |       4,179 |     4,175 |     4,110 |       4,194 |
| first      |   11,046 | 1,203 |       1,206 |     1,206 |     1,178 |       1,203 |
| long       |   12,439 |   394 |         382 |       379 |       380 |         395 |
| long_novel |   10,773 |   121 |         119 |       118 |       114 |         122 |
| novel      |   14,696 |   353 |         334 |       333 |       325 |         354 |
| original   |   26,900 | 3,547 |       3,539 |     3,535 |     3,477 |       3,545 |
| screened   |   26,162 | 3,440 |       3,425 |     3,422 |     3,370 |       3,438 |
| six_text   |   18,935 | 1,266 |       1,252 |     1,250 |     1,250 |       1,265 |

Among 10,773 long, unfamiliar remainders, repeating the whole decision recovered
119 against 121 by leaving it alone. Restricting the change to two votes for six
positions gave 122. These narrow differences provide little basis for treating
repeated realignment as a general improvement. The following examples clarify
two consequences of the procedure.

## One successful realignment

Consider a roster entry ending at `started all 10 games at left`. The earlier
entry for a defensive halfback repeats that role and describes the person also
starting at quarterback. Transferring the opening change to defensive end gives
the following two plans.

| Point in generation             | Remainder                                                                  |
| ------------------------------- | -------------------------------------------------------------------------- |
| Before writing anything         | `defensive end ( also started 1 game at quarterback on offense )` then End |
| After writing `defensive end (` | `also started 1 game at left end on offense )` then End                    |

A second earlier paragraph, about a player on the right, now shares the last
three positions. The new visible opening has `left` where this paragraph had
`right`. Repeating that change puts `left` before `end` in the new remainder.
The second plan recovers the author wording, including the stop. After removing
numbers and punctuation and ignoring case, the complete ten-word sequence was
absent from all training paragraphs, the visible opening and every preceding
paragraph on this page.

This is a selected **development** success on
[Wikipedia article 25543274](https://en.wikipedia.org/?curid=25543274), row
553,070 at position 18. The main run used the last 16 paragraphs. The final
answer still includes the same words if only rows 553,055 and 553,068 are
supplied. Adding the other 14 can change which row supplies an individual word.
The text is adapted from English Wikipedia contributors, November 2023,
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

With the [article data](../../../corpus/articles/README.md), run the two-row
version without printing or passing in the author continuation.

```sh
python3 - <<'PY' | python3 -m ai.training.parallel.articles.suggest --emit whole_again
from ai.training.corpus.articles.lookup import Articles

data = Articles("dev")
page = data.by_id(25543274)
rows = data.paragraphs(page)
for i in [553055, 553068]:
    print(rows[i - page.first])
print(*rows[553070 - page.first].split()[:18])
PY
```

Replace `--emit whole_again` with `--emit through_end` to get the earlier plan,
or with `--feedback` to compare every procedure and trace the source changes. To
try the same operation without any downloaded data, use the
[short invented example](../live/README.md).

## A realignment that went in circles

A sequence from the
[test article on Pyramidella](https://en.wikipedia.org/?curid=25342196) shows
how writing a word can create a misleading new alignment. At cut 23 of row
556697, the whole-ending vote selected row 556693. Its complete answer of 16
tokens followed by End was correct. Emitting the first `of` made row 556683 the
new choice. After four more tokens, the first row took over again.

That pair of rows kept presenting the same opportunities. The writer added
`of Orinella sulcata ( A . Adams , 1854 ) : synonym` **four times** before the
64-position limit on realignment forced it to finish its current plan. It issued
64 tokens plus End, with eight changes of plan. One-, six- and whole-position
votes all produced the same cycle. Limiting the choices to the initially
matching paragraphs failed too. Both two-paragraph checks preserved the correct
original plan here.

Try a shortened version with just these two earlier paragraphs. It uses the
[broader option](../live/README.md) since the other paragraphs that qualified
the original opening are omitted. The repeated output is identical to the full
sixteen-paragraph run.

```sh
printf '%s\n' \
  'Pyramidella pulchella (A. Adams, 1854): synonym of Orinella pulchella (A. Adams, 1854)' \
  'Pyramidella sulcata (A. Adams, 1854): synonym of Pyramidella maculosa Lamarck, 1822: synonym of Longchaeus maculosus (Lamarck, 1822)' \
  'Pyramidella tessellata (A. Adams, 1854): synonym of Pyramidella sulcata (A. Adams, 1854): synonym' |
  python3 -m ai.training.parallel.articles.suggest --broader --emit whole_again
```

Use `--emit whole` in place of `--emit whole_again` to see the original ending.
Text adapted from English Wikipedia contributors, November 2023,
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Reproduce

Run the [article study](../REPRODUCE.md), which includes both splits of this
comparison. After the main openings, initial panel, complete forecasts and
novelty checks exist, the feedback steps alone are the following.

```sh
sha256sum --check ai/training/parallel/articles/feedback/freeze.sha256
base=ai.training.parallel.articles.feedback
for split in dev test
do
  python3 -m "$base.revisit" --split "$split"
  python3 -m "$base.score" --split "$split"
done
```

For [development](dev.counts.tsv) and [test](test.counts.tsv) the tables give
numbers of emitted tokens, plans altered, different sources used and successful
recoveries. The paired [development](dev.pairs.tsv) and [test](test.pairs.tsv)
counts include the six-position comparisons, page-weighted effects and controls
against the original whole-ending vote. The [small tests](test_feedback.py)
include a continuation requiring two earlier paragraphs.
