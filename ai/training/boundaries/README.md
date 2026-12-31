# Where does the name end?

The lead begins `Air Services of India was a private airline`. None of the
7,024,915 training abstracts contained `Air Services of India`. Each of its four
Masses occurred separately. How could we discover that the first four belong
together? Look for a position that many different Collections can occupy. Here,
the next Mass, `was`, marks the right edge. Following capital letters would have
given us `Air Services`.

We tried this on **all 71,432 test abstracts** in
[Structured English Wikipedia](../corpus/README.md). Four markers discovered
from positions recovered 37,219 whole page titles (52.10%) with case folded.
Eight recovered 39,007 (54.61%). A single column of the paper's matrix was
enough to find the same four markers as the more elaborate comparison.

## Discovering the markers

Use Start, position counts and alignment on a Mass from
[Similarity from Symbols](../../symbols.md). Our extension is to compare how
much the two neighbors of a Mass can vary near Start, then try that Mass at
other distances from Start.

1. Take every sixteenth training abstract from row zero, giving 439,058 rows.
   Fold case and count punctuation as positions. The first Mass is at +1.
2. For each Mass in columns +2 through +4, collect the sets of Masses observed
   immediately to its left and right. Include End on the right where applicable.
   Count a repeated neighbor once. A candidate marker should admit many
   different endings to its left while recurring in a more fixed expression to
   its right.
3. Rank by the size of the left set minus the size of the right set, resolving
   ties by first observation.

| Mass      | Occurrences | Distinct left | Distinct right | Difference |
| --------- | ----------: | ------------: | -------------: | ---------: |
| `is`      |     198,858 |       119,839 |          1,072 |    118,767 |
| `was`     |      49,763 |        31,471 |            475 |     30,996 |
| `,`       |      29,654 |        19,711 |          4,131 |     15,580 |
| `may`     |      15,660 |        11,613 |            130 |     11,483 |
| `(`       |       9,984 |         7,649 |          5,494 |      2,155 |
| `are`     |       3,549 |         2,121 |            800 |      1,321 |
| `"`       |       8,193 |         4,736 |          3,434 |      1,302 |
| `railway` |       1,670 |         1,226 |            104 |      1,122 |

We took four because the difference drops sharply after fourth place. We also
tried one and eight. Eight did best on development. We fixed the rules, controls
and prediction task below before scoring test. Starting instead at row eight
gave a disjoint sample of 439,057 training rows and reproduced both the four and
eight markers exactly.

The rule assumes a name near the beginning. Skip the most common opener (`the`,
79,578 starts) if another Mass follows. Take the first one to sixteen Masses up
to, but excluding, the first marker after at least one Mass. Abstain if none
occurs there. These choices, including the length limit, are ours. The program
reads no training titles. It writes all guesses from leads before opening the
corresponding development or test titles.

## Full titles and lengths

Count an abstention as a miss. Keep the whole tokenized title, including
qualifiers and punctuation. Length scores require only the right number of
tokens. Verbatim also requires the correct Masses in order and original case.
The last column counts full titles after folding case.

| Rule                                             | Answered | Length | Verbatim | Folded |
| ------------------------------------------------ | -------: | -----: | -------: | -----: |
| Copy the first Mass                              |   71,432 |  8,670 |    7,585 |  7,646 |
| Copy the first two                               |   71,432 | 27,348 |   18,862 | 18,953 |
| Skip the modal opener, take two                  |   71,432 | 27,348 |   20,162 | 20,472 |
| Skip it, take one then continue through capitals |   71,432 | 31,339 |   28,991 | 29,291 |
| Four markers, keep the opener                    |   68,701 | 33,752 |   31,992 | 32,222 |
| One marker, skip the opener                      |   46,579 | 25,344 |   24,210 | 24,687 |
| Four markers, skip the opener                    |   68,776 | 38,741 |   36,519 | 37,219 |
| Eight markers, skip the opener                   |   69,566 | 40,799 |   38,266 | 39,007 |

The capitals rule keeps adding a Mass while its first character is uppercase.
Four markers beat it on 10,734 rows and lost on 2,806. Copying just the first
Mass beat four markers on 760 rows and lost on 30,333. In particular, copying
the first Mass got 7,646 of 8,670 one-token titles against 7,076 for four
markers. On the 62,762 longer titles four markers got 30,143. Using capitals
when the four markers abstained added 299 hits.

For **titles of four or more Masses**, the right edge must fall beyond the three
columns we used to find the markers. Of 24,931 such titles, 9,656 occurred in
the lead. The four-marker rule recovered 5,910 and eight recovered 6,435,
against 1,993 using capitals. This tests the move to a new distance from Start.

**Which observations matter?** All entries below count folded full titles on the
same test rows. Changing only the way we select markers shows how far simple
counting can go.

| How to select markers                             |   Four |  Eight |
| ------------------------------------------------- | -----: | -----: |
| Most frequent in column +2 alone                  | 37,219 | 35,600 |
| Most frequent across +2 through +4                | 31,651 | 35,622 |
| Most distinct left neighbors across those columns | 37,219 | 38,136 |
| Left variety minus right variety                  | 37,219 | 39,007 |

The first, third and fourth rules chose identical sets of four. Thus even
looking at what follows a **single** opening Mass suggests where a much longer
Collection can end. Reversing left and right yielded 137 correct titles. Moving
the training columns to +11 through +13 yielded 3,083. Both checks used four
markers and the same cut on test leads. The four-marker rule found only 3,245
titles using the first 64 sampled rows and 34,116 using the first 1,024. Those
prefixes cover different subjects as well as different amounts of text. On
71,624 development rows, capitals, four and eight got 29,061, 36,878 and 38,565
respectively.

## What can the rule reach?

The full title appeared verbatim in 46,660 leads. Folding case raised that
ceiling to 48,625. The remaining 22,807 titles were absent as contiguous
sequences. Even knowing the right length, a cut with our starting position and
length limit could recover only 43,596. Four markers got 85.37% of those, eight
got 89.47%. These conditional percentages describe an easier task.

| First folded occurrence |   Rows |   Four |  Eight |
| ----------------------- | -----: | -----: | -----: |
| +1                      | 36,443 | 31,578 | 32,656 |
| +2                      |  9,594 |  5,641 |  6,351 |
| +3 or later             |  2,588 |      0 |      0 |
| Absent                  | 22,807 |      0 |      0 |

We checked novelty against **every** folded training lead, including all
positions outside our samples. A sequence must occur contiguously within a
single row. The first two numeric columns count test pages and those where the
title occurs in the lead. The last three count correct guesses.

| Training evidence            |    All | Present | Capitals |   Four |  Eight |
| ---------------------------- | -----: | ------: | -------: | -----: | -----: |
| Whole title observed         | 35,551 |  27,217 |   18,124 | 20,493 | 21,685 |
| New sequence of known Masses | 29,354 |  15,743 |    7,059 | 11,808 | 12,301 |
| At least one new Mass        |  6,527 |   5,665 |    4,108 |  4,918 |  5,021 |

The result varies with the article. These overlapping checks use a Mass anywhere
in a lead as a rough indication of subject matter. They enter only the
evaluation. Recurrent wording and related articles make the rows dependent.

| Lead contains |   All | Title present | Capitals |  Four | Eight |
| ------------- | ----: | ------------: | -------: | ----: | ----: |
| `species`     | 3,827 |         3,653 |      730 | 3,455 | 3,489 |
| `village`     | 3,593 |         2,364 |    2,151 | 2,171 | 2,184 |
| `american`    | 9,076 |         5,397 |    3,450 | 4,149 | 4,338 |
| `song`        | 1,592 |           927 |      275 |   362 |   375 |

A few disagreements illustrate why the article matters.

- `Talara rufibasis` ends in lower case. Both sets of markers recovered it. The
  capital run stopped at `Talara`.
- For `Abba Mari`, the four-marker cut ran through `ben Moses ben Joseph`.
  Capitals stopped at the right place.
- In `Lawrence , New York` the comma belongs to the name. Four and eight missed
  all 448 present titles containing a comma. Of 4,086 titles containing one, the
  other 3,638 were absent.
- Eight dropped the unwanted `( ECB )` from `European Central Bank`. It also
  removed a required `( SSN-682 )` from `USS Tunny` and cut
  `Romford railway station` back to `Romford`. Expanding the set gained 2,086
  and lost 298.
- Dropping the most common opener broke `The Birth of a Nation`. `Danny Elfman`
  never appeared as a complete sequence in his lead, which began
  `Daniel Robert Elfman`. A miss can still identify the person.

## Can the boundary help with the next word?

Hide everything after the first occurrence of the most frequent final Mass (`.`)
and predict its immediate successor. This leaves **56,196** test trials. The
other 15,236 rows lack a period with a successor. Periods can occur in initials
and lists. The two samples supplied 345,183 and 345,024 training trials
respectively. This task never uses the title files.

Align three visible Masses starting immediately after the proposed opening
Collection, including its marker. For every training row sharing that triple,
look one place after its first period. Choose the most witnessed Mass there,
breaking ties by first observation. Require two rows sharing the triple.
Otherwise use the overall most common answer, `it`. The second comparison
requires both this triple and the final three Masses before the period in the
same training row. With insufficient witnesses, try the final triple alone, then
the opening one, then the overall answer.

| Where to align                                     | Sample from row 0 | Sample from row 8 |
| -------------------------------------------------- | ----------------: | ----------------: |
| Overall answer                                     |            12,586 |            12,586 |
| First three in the article                         |            13,279 |            13,269 |
| Last three before the period                       |            18,763 |            18,750 |
| After a fixed two                                  |            17,654 |            17,612 |
| After the capital run                              |            19,538 |            19,522 |
| At the inferred marker                             |            19,438 |            19,461 |
| At the marker, transfer a member of the Collection |            19,594 |            19,615 |
| Fixed two and final three                          |            20,926 |            20,874 |
| Capital run and final three                        |            21,812 |            21,788 |
| Inferred marker and final three                    |            21,779 |            21,705 |

All comparisons use folded Masses. Fixed two, capitals and the four-marker rule
skip the same opener. The marker beat capitals by 80 hits on 56,376 development
trials for the first sample. Capitals beat the marker by 100 on test, and by 33
with the final triple. Better title recovery gave no clear advantage here.

For transfer, when the training successor repeated the first or last Mass of its
opening Collection, give that observation to the corresponding Mass of the new
Collection. Use first if both match. A check **after** scoring found 186 of the
267 gains and 57 of the 111 losses in just 469 `may refer to` trials. In
`Donald Russell may refer to ... Donald S .` this recovers `Russell`. The gain
outside that one format was just 27 hits. Projecting `Dave` from `Amit Dave`
lost a correct `he`.

## Reproduction

Run from the repository root. The first command works without downloads. Prepare
[Structured](../corpus/README.md) before the second command, which builds its
[position index](../completion/README.md).

```sh
python3 -m unittest ai.training.boundaries.test_boundaries
python3 -m ai.training.completion.build_large structured
python3 -m ai.training.boundaries.run --prompt 'Air Services of India was a private airline.'
python3 -m ai.training.boundaries.evaluate dev
python3 -m ai.training.boundaries.transfer dev
python3 -m ai.training.boundaries.evaluate test
python3 -m ai.training.boundaries.transfer test
```

Skip the index build if it already exists. The commands store predictions,
article IDs, the comparison with the hidden titles and the continuation trials
under `tmp/symbols/boundaries/`. The SHA-256 of the test title guesses before
scoring was `0c8c792c2da4d5e1510180e345e816064d490cd8288dce56e1ab99c30d7350fe`.
Examples are selected from the test leads by Wikipedia contributors
([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)).
