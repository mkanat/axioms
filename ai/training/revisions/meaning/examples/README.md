# Why did the writer choose that expression?

Consider the five visible parts of this request.

| −2  | −1      | Original expression | +1    | +2         |
| --- | ------- | ------------------- | ----- | ---------- |
| The | station | will be             | fully | accessible |

The writer knows 176 direct alternatives to “will be.” The most frequent is
“was,” seen on 2,999 training articles. “Is” appears on 750. For these four
positions, **each** alternative has a best match of two. Ten of the “was”
articles and nineteen of the “is” articles reach it. A “will be” → “is” change
on page 11297170, for example, also has “the” and “station” at −2 and −1 after
folding case.

This is enough to choose “is.” It is what a later version of the article
contains. Other changes on the same article may indicate that the status of the
station changed. The three expressions do not mean the same thing.

## Six selected examples

All six are from development articles and were chosen after scoring to include a
gain, a loss and a tie for each original expression. None repeats both immediate
neighbors at a training change of that expression. These are examples of how the
rule behaves. Use the [study totals](../README.md) to estimate how often it
worked.

The notation **2 on 19** means that 19 distinct training pages achieved the best
count of two simultaneous matches for that choice. The ranked rule compares the
number of matches first, then the number of pages achieving it, then the total
number of pages for that exchange and finally its first occurrence.

| Request                                | Common         | Ranked             | Actual                 |
| -------------------------------------- | -------------- | ------------------ | ---------------------- |
| The station [will be] fully accessible | was, 2 on 10   | is, 2 on 19        | is                     |
| The ship [will be] used to             | was, 2 on 56   | is, 3 on 4         | was                    |
| hybrid trims [will be] available with  | was, 1 on 61   | is, 2 on 3         | are                    |
| celebrities , [such as] Cher ,         | like, 2 on 45  | including, 2 on 58 | including              |
| with artists [such as] Frank Sinatra   | like, 2 on 8   | including, 2 on 11 | like                   |
| Europe , [such as] Guillaume Du        | like, 1 on 354 | including, 2 on 2  | amongst them musicians |

The second example shows the cost of preferring one more simultaneous match.
Four articles beat 56 when one of the stronger examples matches “the,” “used”
and “to.” The third produces two answers that both fail to agree with “trims.”
In the fourth, even punctuation can contribute to the decision. Training page
569 matched both commas. In the fifth “including” could read naturally while
failing to recover the actual edit.

## A further step through another expression

The same request about the station can produce “was formerly” through four
intermediaries, even though no “will be” ↔ “was formerly” exchange was recorded.
One intermediary is “is also,” with the two arms witnessed on five and seven
articles respectively. An ordinary use on page 8917228 had the words “the
station” immediately before “was formerly.” Substituting “was formerly” could
reverse the intended sense of the new statement. Counting intermediaries alone
proposes “has become,” through seven intermediaries. This too misses the actual
wording.

## Try it

After [training](../reproduce.md), run this Bash example at the repository root.
The first command uses the same compiled writer as the experiment. The second
reconstructs all six methods through the
[separate implementation](../verify/README.md) and displays evidence. We
verified that their 36 choices agree.

```sh
m=ai.training.revisions.meaning
items=(
  'The station [will be] fully accessible'
  'The ship [will be] used to'
  'hybrid trims [will be] available with'
  'celebrities , [such as] Cher ,'
  'with artists [such as] Frank Sinatra'
  'Europe , [such as] Guillaume Du'
)
python3 -m "$m.suggest" "${items[@]}"
python3 -m "$m.examples.why" "${items[@]}"
```

Give each request exactly one bracketed interval. The shell command quotes the
requests to keep the brackets literal. The direct methods count either
direction, except that `aligned` accepts only changes from the marked expression
and abstains on ties. The two indirect methods consider only unobserved
exchanges through shared alternatives. The displayed intermediary has the
largest smaller arm count. The separate forward chain count asks how many
intermediaries have the requested chronology on different articles.

## Attribution

Wikipedia contributors supplied the text. The examples show brief excerpts of
the [2023 and 2026 article pairs](../../../corpus/revisions/README.md). We added
spacing and brackets and compared changed expressions. Source text and excerpts
are available under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). All indices
below are zero-based on the development split.

| Article and 2026 revision                                                                | 2023 row | 2026 row | Request |
| ---------------------------------------------------------------------------------------- | -------: | -------: | ------: |
| [Alkimos railway station](https://en.wikipedia.org/w/index.php?oldid=1340559395)         |  1069170 |   230204 |   14286 |
| [USS Fort Worth](https://en.wikipedia.org/w/index.php?oldid=1352164700)                  |   472786 |   417157 |    6511 |
| [Toyota Corolla (E210)](https://en.wikipedia.org/w/index.php?oldid=1352184914)           |  1147379 |   416287 |   15260 |
| [Hemphill Brothers Coach Company](https://en.wikipedia.org/w/index.php?oldid=1352233308) |   721506 |   424919 |    9917 |
| [Horizon (The Carpenters album)](https://en.wikipedia.org/w/index.php?oldid=1334365729)  |   163550 |    95906 |    2664 |
| [Burgundian State](https://en.wikipedia.org/w/index.php?oldid=1353199961)                |  1213359 |   444766 |   16338 |
