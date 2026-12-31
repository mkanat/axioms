# Baseball records with incomplete game dates

This second panel supplies 1,518 additional names and four scoring fields per
person. It uses the [first panel's source and spelling rules](README.md) and
changes the selection at one step. It takes only the records excluded for an
incomplete first or last game date. No article, heading, prediction or coverage
check enters selection.

## Eligibility

The [SABR Lahman Baseball Database 1871–2025](https://sabr.org/lahman-database/)
contains 24,270 distinct IDs in `People.csv`. Of these, 11,524 have both parts
of the name, both city labels and four-digit birth and death years satisfying
`birthYear < deathYear < 2023`. A game date is complete when it is a valid
calendar date in `YYYY-MM-DD` form. If both dates are complete, the record is
ineligible here regardless of their order.

| Step                                                         | Removed | Remaining |
| ------------------------------------------------------------ | ------: | --------: |
| Require at least one incomplete game date                    |   9,891 |     1,633 |
| Exclude a name shared by multiple IDs anywhere in the source |     115 |     1,518 |
| Exclude a name from an earlier panel                         |       0 |     1,518 |

Compare the complete tokenized and case-folded first and last name against
10,342 earlier spellings. These consist of 1,168 previous subject spellings and
the 9,174 names from the first baseball panel. The script reconstructs that
roster in memory and verifies its digest. Matching exact spellings can miss
aliases and cannot prevent a match to a namesake outside the table.

## What the records establish

For 1,477 people both game dates are blank. Another 34 lack the debut date alone
and seven lack the final date alone. The median birth year is 1906. The source
supplies both batting and throwing hands for 842 people, one for 305 and neither
for 371. `People.csv` has no field that identifies a person's role or league.
Missing game dates alone cannot tell us whether a person played or managed, or
whether incomplete records explain the omission.

The two raw city labels coincide for 249 people (16.4%). For two of these, the
state or country differs. We retain all 249 pairs, leaving 1,269 whose city
labels can distinguish birth from death. Game years are unused.

## Reproduction

Run with Python 3.12 or newer from the repository root. The tests work offline.
[extra.py](extra.py) uses the verified source cache, fetching it with `curl` if
absent. It leaves the original tables unchanged. All files below reside in
`tmp/symbols/paragraph_facts/baseball/`.

```sh
python3 -m unittest ai.training.paragraph_facts.baseball.test_extra
python3 -m ai.training.paragraph_facts.baseball.extra
```

Both new tables are headerless UTF-8 with tab-separated fields and LF line
endings. Rows follow lexical `playerID` order.

- `extra-people.tsv` contains the ID and a name for lookup formed by joining
  `nameFirst` and `nameLast` with a space.
- `extra-answers.tsv` contains the ID, birth year, death year, raw birth city
  and raw death city, in that order. These answers are reserved for scoring.

| File                | SHA-256                                                            |
| ------------------- | ------------------------------------------------------------------ |
| `People.csv`        | `9ee97110fc88b2c4ad72684577d696875035049e74a45cb93238458df8563c58` |
| `extra-people.tsv`  | `145989f8748ac3f1f73497459dafd49ab63c08c4eeb9ec9d53d49c9ffefeb87c` |
| `extra-answers.tsv` | `44eb68980ae27fe3394eae947d78d8e5f88df1cd79b2e1719cafedeca366062b` |

The database is © 1996–2025 SABR via Sean Lahman. The generated tables select
and reorder fields, join the two name parts and use the same
[CC BY-SA 3.0 Unported license](https://creativecommons.org/licenses/by-sa/3.0/)
as the
[source](https://sabr.box.com/shared/static/qtgh1olzcaauz5x234wqx8huixizff8l.txt).
