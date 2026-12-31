# Where the second substitution changed the result

The [full reciprocal test](README.md) gained 41 exact continuations and lost
four after screening. Its 88 interventions covered 41 target paragraphs on 24
articles. Every gain involved a place name. The program was given only written
token positions. The descriptions of places below are observations after
scoring. They played no role in prediction.

## A change on the right

In [District 1](https://en.wikipedia.org/?curid=37224443), earlier row 817487
gives
`Sector 1 ( Bucharest ) , also known as District 1 , in Bucharest , Romania`.
The new opening in row 817492 ends after position nine.

> Altstadt ( Zürich ) , also known as District

Repeating the changed position gives `1 , in Zürich , Romania`. Now use Zürich
as another origin. Exclude all training paragraphs containing
`known as district` and observe the position after the comma, requiring End
immediately after the occupant. With a leading `in`, Romania occupies 72 of the
77 spelling-page pairs for Bucharest. Switzerland occupies 29 of 29 for Zürich.
Even without `in`, the two crossed placements are absent.

The revised answer `1 , in Zürich , Switzerland` is exact. The extended direct
training control supplied `6 schoolhouse , in brunswick ,`. Four nearby cuts in
this paragraph give four wins for one change.

## A change on the left

The [Byfjorden](https://en.wikipedia.org/?curid=50268318) paragraph in row
1008978 begins `Byfjorden ( Rogaland ) , a fjord in`. Transferring the
difference from row 1008977 gives `the city of Bergen in Rogaland`. The program
can replace an earlier word in a **provisional answer** before emitting the
continuation.

Exclude `a fjord in` and compare `the city X in Vestland county` with
`the city X in Rogaland county`. The occupant `of Bergen` accounts for 59 of 64
spelling-page pairs at the first origin. The occupant `of Stavanger` accounts
for 9 of 16 at the second. Dropping `the` and `county` still leaves both crosses
unobserved. This recovers `the city of Stavanger in Rogaland` instead of the
direct training continuation `Volda municipality in Møre og Romsdal`. Although
the decisive origin lies to the right of Stavanger, the answer uses only prior
text and training observations.

## A conflict one position farther away

The [Mayadevi](https://en.wikipedia.org/?curid=64499178) opening in row 1235647
ends in `a rural`. Copying with the transfer from row 1235646 gives
`municipality in Kapilvastu District of Nepal`, the author's continuation. After
excluding the prompt cue, both observations of `rural X in Rupandehi district`
support `municipality`, and all four at Kapilvastu support `municipalities`.
Neither cross occurs. The second substitution produces `a rural municipalities`.
Nothing in this selected frame required compatibility with the earlier `a`. Even
unanimous local observations can spoil a longer alignment.

## Every change with at least one win or loss

Group the [recorded changes](check.py) within each article by direction and the
two displayed pairs of case-folded intervals. The first pair includes any fixed
intervening positions. The second represents the proposed replacement before
clipping to six positions. The optional surrounding positions and the excluded
cue can vary across cuts. A win or loss refers to the entire clipped answer.
Each of the other 40 interventions missed in both versions and belonged to a
group with no wins or losses.

| Page                                                 | First placement and intervening symbols     | Side  | Second change                      | Target rows | Wins | Losses | Both miss |
| ---------------------------------------------------- | ------------------------------------------- | ----- | ---------------------------------- | ----------: | ---: | -----: | --------: |
| [1695703](https://en.wikipedia.org/?curid=1695703)   | `sirjan` → `lorestan`                       | right | `county` → `province`              |           1 |    2 |      0 |         0 |
| [3925360](https://en.wikipedia.org/?curid=3925360)   | `republic of mordovia` → `volgograd oblast` | left  | `in the` → `in`                    |           1 |    1 |      0 |         0 |
| [3943978](https://en.wikipedia.org/?curid=3943978)   | `bundaberg ,` → `adelaide ,`                | right | `queensland` → `south australia`   |           1 |    4 |      0 |         0 |
| [15749323](https://en.wikipedia.org/?curid=15749323) | `new bedford ,` → `norcross ,`              | right | `massachusetts` → `georgia`        |           1 |    2 |      0 |         0 |
| [15749323](https://en.wikipedia.org/?curid=15749323) | `parkersburg ,` → `round rock ,`            | right | `west virginia` → `texas`          |           1 |    2 |      0 |         0 |
| [15749323](https://en.wikipedia.org/?curid=15749323) | `waltham ,` → `ypsilanti ,`                 | right | `massachusetts` → `michigan`       |           1 |    2 |      0 |         0 |
| [18837224](https://en.wikipedia.org/?curid=18837224) | `saveh county ,` → `hamadan county ,`       | right | `markazi` → `hamadan`              |           1 |    2 |      0 |         0 |
| [18837224](https://en.wikipedia.org/?curid=18837224) | `saveh county ,` → `kabudarahang county ,`  | right | `markazi` → `hamadan`              |           1 |    2 |      0 |         0 |
| [18837224](https://en.wikipedia.org/?curid=18837224) | `saveh county ,` → `kalat county ,`         | right | `markazi` → `razavi khorasan`      |           1 |    2 |      0 |         0 |
| [25576177](https://en.wikipedia.org/?curid=25576177) | `dryden ,` → `fairbanks ,`                  | right | `ontario` → `alaska`               |           1 |    2 |      0 |         2 |
| [25576177](https://en.wikipedia.org/?curid=25576177) | `fairbanks ,` → `long beach ,`              | right | `alaska` → `california`            |           1 |    2 |      0 |         0 |
| [37224443](https://en.wikipedia.org/?curid=37224443) | `bucharest ,` → `zürich ,`                  | right | `romania` → `switzerland`          |           1 |    4 |      0 |         0 |
| [40681866](https://en.wikipedia.org/?curid=40681866) | `elmalı ,` → `sultanhisar ,`                | right | `antalya` → `aydın`                |           1 |    4 |      0 |         0 |
| [50254362](https://en.wikipedia.org/?curid=50254362) | `lille ,` → `brussels ,`                    | right | `france` → `belgium`               |           2 |    6 |      0 |         1 |
| [50268318](https://en.wikipedia.org/?curid=50268318) | `in rogaland` → `in agder`                  | left  | `of stavanger` → `of kristiansand` |           1 |    2 |      0 |         0 |
| [50268318](https://en.wikipedia.org/?curid=50268318) | `in vestland` → `in rogaland`               | left  | `of bergen` → `of stavanger`       |           1 |    2 |      0 |         0 |
| [13992522](https://en.wikipedia.org/?curid=13992522) | `arkharinsky` → `svobodnensky`              | right | `district` → `rural okrug`         |           1 |    0 |      1 |         0 |
| [21573977](https://en.wikipedia.org/?curid=21573977) | `kenora in` → `sudbury in`                  | right | `ontario` → `northeastern ontario` |           1 |    0 |      1 |         0 |
| [40681866](https://en.wikipedia.org/?curid=40681866) | `elmalı` → `sultanhisar`                    | left  | `the district of` → `the`          |           1 |    0 |      1 |         0 |
| [64499178](https://en.wikipedia.org/?curid=64499178) | `in rupandehi` → `in kapilvastu`            | left  | `municipality` → `municipalities`  |           1 |    0 |      1 |         0 |

The 41 wins cover 17 different target paragraphs in ten articles. One of those
paragraphs, row 880267, also supplied a loss at another cut. At the earlier cut
the revision removed `district of`. At the next cut it kept that phrase and
corrected the province. Four losses cover four paragraphs in four articles. This
concentration is why it matters to count pages alongside individual cuts.

These excerpts adapt the linked articles by English Wikipedia contributors,
November 2023, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
Coordinates refer to the zero-based rows in the
[held-out article file](../../../corpus/articles/README.md). Punctuation is
tokenized, excerpts are shortened and case is folded in the table.
