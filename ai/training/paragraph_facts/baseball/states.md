# US state names for scoring

These separate answers cover the [original baseball panel](README.md) and the
[panel with incomplete game dates](extra.md). Both retain every subject in the
original order. The lookup uses the pinned SABR records and a postal reference.
It reads no articles, city answer files or predictions.

## Sources and terms

The country and state fields come from `People.csv` in the
[SABR Lahman Baseball Database 1871–2025](https://sabr.org/lahman-database/).
The
[data dictionary](https://sabr.box.com/shared/static/qtgh1olzcaauz5x234wqx8huixizff8l.txt)
credits © 1996–2025 SABR via Sean Lahman and specifies
[CC BY-SA 3.0 Unported](https://creativecommons.org/licenses/by-sa/3.0/). The
tables select and reorder SABR fields and add two name columns. The SABR-derived
material remains under that license.

We looked up geographic names using the US Postal Service's
[Publication 28, Appendix B](https://pe.usps.com/text/pub28/28apb.htm) on 31
December 2026. USPS retains copyright in its site material and sets out
conditions for downloading and reproducing it in its
[terms of use](https://about.usps.com/termsofuse.htm). The script uses only the
code-to-name associations. It keeps the web page in memory and leaves the
generated answers outside version control.

## Mapping

Match each event independently. Require its country field to equal `USA`
exactly. For lookup only, uppercase the two-letter state code and use all 59
entries of the USPS State/Possession table, including territories and the
federal district. Ignore the directional and military tables. One birth code in
the second panel required a case change.

Keep the raw fields exactly as supplied. Leave the expanded field empty for
non-US events, even when the raw state code happens to match. For US events
missing a postal match, store the literal marker `<unmapped>`. In this snapshot
two deaths share one code absent from the reference. Both rows remain in the
table. Exclude empty fields and markers from scoring without discarding a valid
answer for the other event. No locality or neighboring field supplies a
substitute.

| Measure                  | Original | Incomplete game dates |
| ------------------------ | -------: | --------------------: |
| People                   |    9,174 |                 1,518 |
| US births                |    8,706 |                 1,452 |
| Scorable birth states    |    8,706 |                 1,452 |
| US deaths                |    8,937 |                 1,467 |
| Scorable death states    |    8,935 |                 1,467 |
| Both events scorable     |    8,659 |                 1,439 |
| Same expanded name       |    4,580 |                   510 |
| Different expanded names |    4,079 |                   929 |

The reference supplies postal names in use at lookup time. These can differ from
historical names or the wording in prose. Identical answers cannot distinguish
which event supplied the location.

## Reproduction

Run the following commands at the repository root with Python 3.12 or newer. The
first command tests synthetic examples offline. The next two prepare the
verified SABR cache and the two name tables. Skip them when the pinned inputs
already exist. [states.py](states.py) checks both roster hashes and the
`People.csv` hash, then verifies the two new outputs before writing either.

```sh
python3 -m unittest ai.training.paragraph_facts.baseball.test_states
python3 -m ai.training.paragraph_facts.baseball.prepare
python3 -m ai.training.paragraph_facts.baseball.extra
python3 -m ai.training.paragraph_facts.baseball.states
```

The final command uses `curl` to request HTML from USPS. To repeat it offline,
pass `--appendix /path/to/28apb.htm` with a locally retained copy of the
matching page and keep the SABR input files in place. The script decodes HTML
entities, collapses whitespace within cells and sorts the postal rows by code.
It hashes the resulting headerless UTF-8 pairs, one code and full name per line
with a tab between them and an LF after each row. Changes elsewhere on the page
do not affect this digest. An altered table or an error page stops the run.

Both generated files live in `tmp/symbols/paragraph_facts/baseball/`. They use
headerless UTF-8 TSV in lexical `playerID` order with LF endings. The columns in
order are `playerID`, `birthCountry`, `deathCountry`, `birthState`,
`deathState`, `expandedBirth` and `expandedDeath`.

| File or reference         | SHA-256                                                            |
| ------------------------- | ------------------------------------------------------------------ |
| `People.csv`              | `9ee97110fc88b2c4ad72684577d696875035049e74a45cb93238458df8563c58` |
| USPS pairs sorted by code | `00b75c9bb2cf84ef787a419c9d36e2de28d29fca37b4421abec22ad2abf2c381` |
| `states.tsv`              | `16724762bfa00a6b93e07166e29991765fa9fe3a746209b923b247d1d0de4caa` |
| `extra-states.tsv`        | `0de1c33feb9371290ac34f3dbbd1d728c268dd9944127e2b672c089af06a147e` |
