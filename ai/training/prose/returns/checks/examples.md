# Three decisions from the small pilot

These examples show what the [grouping comparison](plan.md) changes. The pilot
uses only 6,000 training articles. Its answers and its training vocabulary
differ from the large study. Run each case from the repository root with
`python3 -m ai.training.prose.returns.checks.trace pilot NUMBER`.

## Same words from different Collections

At request **56693** the first 14 positions of paragraph 1,234 were visible.

> The 2009 Cork Premier Intermediate Hurling Championship was the sixth staging
> of the Cork

The author's next six were **Premier Intermediate Hurling Championship since
its**. That six was absent from this small training set. The visible ending
`staging of the Cork` had 54 training witnesses. Among the proposed answers, 24
witnesses supported a competing continuation about senior football. Two groups
proposed the correct six.

| Votes | Words transferred from the visible text | Words taken literally after the exchange |
| ----: | --------------------------------------- | ---------------------------------------- |
|    22 | Premier Intermediate Hurling            | Championship since its                   |
|     7 | Premier Intermediate                    | Hurling Championship since its           |

The first group could replace `Senior Hurling` in the
[1900 Cork Senior Hurling Championship](https://en.wikipedia.org/w/index.php?oldid=1162595863).
The second could replace `Junior` in the
[1896 Cork Junior Hurling Championship](https://en.wikipedia.org/w/index.php?oldid=1245850832).
Both proposed moving a Collection one position longer than the one it replaced.
They disagreed over whether the third position belonged to that Collection.
Counting the written words together gave 29 votes and recovered the exact six.

The prompt and reference answer come from the
[2009 Cork Premier Intermediate Hurling Championship](https://en.wikipedia.org/w/index.php?oldid=1115899051).

## A literal contributor can be decisive

At request **9906** the first 12 positions of paragraph 267 were visible. The
opening described the
[2016 Cork Intermediate Hurling Championship](https://en.wikipedia.org/w/index.php?oldid=1266418025).
The next six began with the county's name.

- 22 votes transferred `Intermediate Hurling`, starting in the second column.
- 3 transferred only `Intermediate`.
- 4 already had `Intermediate` in that position. For example,
  [the 1920 championship](https://en.wikipedia.org/w/index.php?oldid=1266417462)
  had an exact X = Y match. It contributed to the spelling without making a
  transfer.

The 25 transfers alone would have lost to a 27-vote continuation about
[Tipperary](https://en.wikipedia.org/w/index.php?oldid=1162600489). All 29
spelling votes together won. The earliest supporter made a transfer, so the
normal fallback permitted this answer. Reversing the precedence made an
unchanged contributor first. The spelling still won, but the fallback discarded
it.

## Same Mass in different places

Request **45148** came after 161 positions in paragraph 977 of
[2015 Giro d'Italia, Stage 12 to Stage 21](https://en.wikipedia.org/w/index.php?oldid=1199063515).
Two witnesses suggested returning `peloton` at the very next position. They
pointed to two occurrences in the opening, at zero-based positions 121 and 153.
The `position` rule counted these separately. The `mass` rule let them tie
another answer with two votes and win by the earlier training site.

Both training witnesses were from artillery histories,
[108th Artillery Regiment “Cosseria”](https://en.wikipedia.org/w/index.php?oldid=1254925053)
and
[120th Motorized Artillery Regiment (Italy)](https://en.wikipedia.org/w/index.php?oldid=1254837939).
The displaced words referred to an army. Neither competing answer recovered the
author's next six. Agreement on the place for a returning Mass can coexist with
very different subject matter.

The examples adapt tokenized, case-folded text by English Wikipedia
contributors, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
The source links identify the individual revisions. Page titles were used only
after writing and scoring. See the
[corpus description](../../../corpus/links/README.md).
