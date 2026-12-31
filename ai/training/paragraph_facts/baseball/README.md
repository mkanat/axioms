# Baseball reference panel

This panel supplies 9,174 player names and six separate answers per player. Only
the name table is available for lookup. The dates and places are reserved for
scoring. Selection uses no articles, corpus coverage checks or predictions.

## Source

The Society for American Baseball Research (SABR) maintains the
[SABR Lahman Baseball Database 1871–2025](https://sabr.org/lahman-database/),
created by Sean Lahman. We retrieved `People.csv` from its
[official CSV folder](https://sabr.box.com/s/y1prhc795jk8zvmelfd3jq7tl389y6cd)
on 31 December 2026. SABR released this edition on 2 January 2026 and updated
CSV byte order marks on 18 February. This is a later historical reference for
events through 2022. It can contain corrections made after the corpus snapshot.

The
[data dictionary](https://sabr.box.com/shared/static/qtgh1olzcaauz5x234wqx8huixizff8l.txt),
section 0.1, credits © 1996–2025 SABR via Sean Lahman and specifies
[Creative Commons Attribution-ShareAlike 3.0 Unported](https://creativecommons.org/licenses/by-sa/3.0/).
The generated tables use the same license. The script selects rows and fields,
joins first and last names, reduces game dates to years and writes two TSV
files. No records were corrected by hand.

## Selection

Start with all 24,270 distinct player IDs. Count every spelling before applying
any exclusions. Use `nameFirst` and `nameLast` separated by one space, trimming
outer whitespace from each part. The separate `nameGiven` field can include
middle names and is unused. Compare the complete sequence from the
[corpus tokenizer](../../corpus/encyclopedia.py) after Unicode case folding.

| Sequential exclusion                              | Removed | Remaining |
| ------------------------------------------------- | ------: | --------: |
| Missing first or last name                        |     413 |    23,857 |
| Missing birth or death city                       |  11,998 |    11,859 |
| Missing or invalid four-digit birth or death year |       5 |    11,854 |
| Death year at or before birth year or after 2022  |     330 |    11,524 |
| Missing or invalid first or last game date        |   1,633 |     9,891 |
| Last game before debut or after 2022              |       0 |     9,891 |
| Name shared by multiple IDs in the source         |     717 |     9,174 |
| Exact match to a prior subject spelling           |       0 |     9,174 |

The 330 excluded deaths all occurred after 2022. Birth and death require only
years. Both game dates must be valid calendar dates in `YYYY-MM-DD` form. Empty
fields receive no inferred value. These restrictions favor players with complete
records and exclude living players.

Of the 717 otherwise eligible players with shared names, 219 have namesakes only
among ineligible rows. We also exclude any of the 1,168 distinct strings
returned by combining [masked](../learn.py) and
[earlier](../reference/prepare.py). A unique name in this database can still
identify someone else in prose. An alternate spelling can also evade the
prior-panel comparison.

## Files

Both tables are headerless UTF-8 with tab-separated fields and LF line endings
in lexical `playerID` order. Each contains 9,174 rows.

| File          | Fields in order                                                                         |
| ------------- | --------------------------------------------------------------------------------------- |
| `people.tsv`  | `playerID`, first and last name together                                                |
| `answers.tsv` | `playerID`, birth year, death year, birth city, death city, debut year, final game year |

The cities preserve the raw `birthCity` and `deathCity` strings. The two labels
are identical for 1,883 players, both before and after tokenization and case
folding. Four of these pairs differ in state or country. A matching city string
alone cannot establish geographic identity.

The two game years come from `debut` and `finalGame`, the first and last major
league appearances. For 3,142 players both fall in the same year, including 760
with the same date. These rows and all matching city labels remain eligible. An
identical pair of answers gives no evidence that a reader distinguishes the two
roles.

## Reproduction

Run from the repository root with Python 3.12 or newer. The tests use synthetic
records and run offline. [prepare.py](prepare.py) uses `curl` on a cache miss.
It keeps the source and both generated tables in the ignored directory
`tmp/symbols/paragraph_facts/baseball/`.

```sh
python3 -m unittest ai.training.paragraph_facts.baseball.test_prepare
python3 -m ai.training.paragraph_facts.baseball.prepare
```

The script verifies the raw CSV bytes, including the UTF-8 byte order mark and
CRLF line endings, before caching a download or using a cached file. It checks
both output digests before writing either table. If the link changes or returns
an error page, reproduction requires the matching 3,223,128-byte `People.csv` in
the cache directory.

| File          | SHA-256                                                            |
| ------------- | ------------------------------------------------------------------ |
| `People.csv`  | `9ee97110fc88b2c4ad72684577d696875035049e74a45cb93238458df8563c58` |
| `people.tsv`  | `4f2ed782743c2018ffbc47974ffc6b5872b9406b1d6e41992790f48cd171524b` |
| `answers.tsv` | `6b8791244ae8686677247dac4e3519a920f992711d18ae4bf0e1e74dc7a10680` |
