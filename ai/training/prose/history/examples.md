# Inspecting the decisions

These are selected development examples. They illustrate both gains and
failures. Use the [full comparisons](development.md) for rates. The numbers are
zero-based requests. To inspect any one of them, change the request and method
in this command.

```sh
python3 -m ai.training.prose.history.trace dev 30887 --method J-rest
```

Excerpts and adapted replies below come from English Wikipedia contributors via
the [shared collection](../../corpus/links/README.md) and retain
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). We tokenized
and case-folded the text. Some replies combine words from several places. Each
title links to its source revision. The command also prints article URLs and the
position of each witness.

## Copy a spelling absent from training

At request **198714**, the visible opening in
[Articulation Index](https://en.wikipedia.org/w/index.php?oldid=1195797898)
ended in a reference to a journal. The longest training match stopped after
three shared positions. Twenty-five occurrences contributed to that ballot. The
winning witness came from
[Four Shire Stone](https://en.wikipedia.org/w/index.php?oldid=1334939564).

| Method           | Visible ending                     | Six proposed positions |
| ---------------- | ---------------------------------- | ---------------------- |
| Training column  | `" in j`                           | `. r . r . tolkien`    |
| Article `column` | `of the articulation index " in j` | `acoust soc am , 34 (` |

The earlier paragraph supplied one match seven positions wide. Its reply was
exact. The spelling `acoust` itself was absent from training. That tells us what
remembering the article can do. Nothing in this decision requires knowing what
the abbreviation stands for.

## Replace a single position

Request **30887** in
[1992 Croatian First A League](https://en.wikipedia.org/w/index.php?oldid=1197682944)
ended in `season of first a league . it`. Three training rows matched. One
elected witness came from
[1993–94 Croatian First A League](https://en.wikipedia.org/w/index.php?oldid=1197682966).

| Evidence                                        | +1  | +2  | +3    | +4     | +5 | +6       |
| ----------------------------------------------- | --- | --- | ----- | ------ | -- | -------- |
| Training proposal                               | was | the | third | season | of | croatian |
| Visible words aligned on the proposed neighbors | was | the | first | season | of |          |
| `J-rest` and author                             | was | the | first | season | of | croatian |

The training panel showed that +3 could vary with everything else fixed. The
word `first` occurred repeatedly in the visible paragraph. Using this
observation produced the author's six, absent as a unit from training and the
supplied article.

At request **96896** in
[Alastair Cutting](https://en.wikipedia.org/w/index.php?oldid=1259457959), the
method also changed +3. The opening ended in `theological college to study`. The
training proposal from
[Charlotte Methuen](https://en.wikipedia.org/w/index.php?oldid=1311531451)
already agreed with the author.

| Method          | Six proposed positions                 |
| --------------- | -------------------------------------- |
| Training column | `theology and train for ordination .`  |
| `J-rest`        | `theology and worked for ordination .` |

The alignment `and ... for` was real. The transfer still spoiled the sentence. A
word's observed placement carries no guarantee about all its uses.

## Reconsider the proposal before looking for a movable position

At request **1390975** in
[Utrecht–Rotterdam railway](https://en.wikipedia.org/w/index.php?oldid=1274709651),
the opening `the main interchange stations` matched 32 training rows.

| Method          | Six proposed positions               | Source of the changed words                                                      |
| --------------- | ------------------------------------ | -------------------------------------------------------------------------------- |
| Training column | `on the breda – eindhoven railway`   | [Breda–Eindhoven railway](https://en.wikipedia.org/w/index.php?oldid=1277975113) |
| `J-full`        | `on the utrecht – kampen railway`    | [Utrecht–Kampen railway](https://en.wikipedia.org/w/index.php?oldid=1346735636)  |
| `J-elected`     | `on the utrecht – rotterdam railway` | An earlier paragraph of the current article                                      |

The tied vote changed +3 and +5. The placement then used the proposed
`the utrecht –` and `railway` as its two sides. The answer was exact, but that
six also occurs elsewhere in training. The next two cuts recover the route
again. Three hits can describe one event.

Request **6425156** in
[Al Karaana](https://en.wikipedia.org/w/index.php?oldid=1340878550) shows the
limitations of a different success. The tied vote changed `umm salal mohammed`
from [Umm Salal Mohammed](https://en.wikipedia.org/w/index.php?oldid=1340923560)
to `al sadd` from
[Al Sadd (Qatar)](https://en.wikipedia.org/w/index.php?oldid=1334656164). The
proposed `al` then helped place `karaana` before `has`. The exact new six is
absent from all supplied evidence, but the previous **49** positions aligned
with training. Screening for a shared run of 32 correctly removes this case from
the stricter comparison.

## Choose a word the article has never used

At request **656513** in
[Gozareshe Varzeshi](https://en.wikipedia.org/w/index.php?oldid=1278882678), the
opening ended `. usually , these documentaries`. The two equally supported words
`covered` and `cover` were both absent from the current article so far. The
[matched clue test](clues.md) checked a later position in the two training
proposals.

| Training source                                                             | +1      | Training count | +4       | Training count |
| --------------------------------------------------------------------------- | ------- | -------------: | -------- | -------------: |
| [Bist Chahardah](https://en.wikipedia.org/w/index.php?oldid=1278882522)     | covered |        258,512 | social   |        756,130 |
| [Shabhaye Footballi](https://en.wikipedia.org/w/index.php?oldid=1337880966) | cover   |        291,964 | football |      1,181,320 |

An earlier paragraph included `football`. The `E-clue` choice gave
`cover not only football but also`, all six positions correct.

At **531341** in
[California Golden Overtones](https://en.wikipedia.org/w/index.php?oldid=1228266698),
the opening ended `. they also perform for`. The equally supported possibilities
`cal` and `charities` had 20,107 and 20,087 training occurrences. A match at +5
with the common word `one` led to `charities` from
[The Edge Band](https://en.wikipedia.org/w/index.php?oldid=1340039705). The
author had used `cal`, as in
[University of California Men's Octet](https://en.wikipedia.org/w/index.php?oldid=1321408651).
The later clue can be incidental. Neither spelling counts nor a shared position
can tell us whether the same concept was intended.
