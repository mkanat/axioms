# Independent reference panel

We selected 556 people using
[Nobel Prize Outreach's laureate records, API 2.1](https://api.nobelprize.org/2.1/laureates?limit=2000),
retrieved on 31 December 2026. The API supplies both people and organizations.
Each laureate has a single ID even when awarded multiple prizes. See the
[data model](https://data.nobelprize.org/specification/) and the
[API terms of use](https://www.nobelprize.org/about/terms-of-use-for-api-nobelprize-org-and-data-nobelprize-org/).

The predictor can use the visible names below. Dates and places from this source
are reserved for scoring. Selection used no corpus titles, article text,
coverage checks or predictions. An API link to an English Wikipedia page is a
possible name for lookup. The link gives no guarantee that the title occurs in
the November 2023 corpus.

## Selection

Start with all 1,028 distinct IDs returned in one response. Use the four-digit
year in each event's `date`. A zero month or day is acceptable. One selected
person has a partial birth date. Ending the window in 2022 allows at least ten
months for a death to be reported before the corpus snapshot.

| Sequential exclusion                          | Removed | Remaining |
| --------------------------------------------- | ------: | --------: |
| Organization                                  |      28 |     1,000 |
| Missing birth year                            |       0 |     1,000 |
| Missing death year                            |     301 |       699 |
| Death after 2022                              |      48 |       651 |
| Missing English birth city                    |       0 |       651 |
| Missing English death city                    |      18 |       633 |
| Identical cleaned birth and death city labels |      62 |       571 |
| Earlier birth or death subject                |      15 |       556 |

For equality, use the [corpus tokenizer](../../corpus/encyclopedia.py) and
Unicode case folding. Compare each person's known name, full name and
API-supplied English article title against 276 distinct previous subject
strings. A match requires the entire token sequence. This can miss a person
under a different spelling and can exclude a namesake.

| Earlier subjects                                                        | Distinct strings | Matching people |
| ----------------------------------------------------------------------- | ---------------: | --------------: |
| [Names](../../names/questions.tsv), birthplace prompts                  |               40 |               7 |
| [Phrasing](../../phrasing/prompts.tsv), birthplace prompts              |               30 |               4 |
| [Relations](../../relations/README.md), composer examples and questions |               38 |               0 |
| Relations, further date questions                                       |               60 |               0 |
| [Chains](../../chains/README.md) development, film directors            |               23 |               0 |
| Chains development, novel authors                                       |               30 |               5 |
| Chains test, directors and authors                                      |               60 |               0 |

The chain development names come from the first answers to the earlier Relations
film and novel questions. The 281 names in the table include five repeats across
panels. One excluded person matched two panels. The visible name forms of the
remaining subjects are disjoint across IDs.

## Files and label handling

Each file has 556 UTF-8 lines in numeric ID order with tabs between fields and
no header. The two visible files contain these fields.

- [people.tsv](people.tsv) contains ID, `knownName.en`, `fullName.en`. Strip
  outer whitespace. This removed one trailing space from both names for one
  person. All names are present. For 206 people the full name supplies a
  different folded token sequence.
- [titles.tsv](titles.tsv) contains ID and the title from `wikipedia.english`.
  Remove the URL prefix, percent-decode, and replace underscores with spaces.
  All 556 titles had underscores and none needed percent decoding. After
  tokenization and folding, 130 differ from both names.

The scoring pass reads `tmp/symbols/paragraph_facts/reference/answers.tsv`.
After scoring, we included [a copy of the selected factual fields](answers.tsv)
so the exact comparison also works offline if the live API changes. The API
terms above specify CC0. Both files contain these columns in order.

| Column | Value                                                |
| -----: | ---------------------------------------------------- |
|      1 | Laureate ID                                          |
|    2–3 | Birth year, death year                               |
|    4–5 | Clean birth city, clean death city                   |
|    6–7 | Raw birth city, raw death city                       |
|    8–9 | Clean present-day birth city, present-day death city |
|  10–11 | Raw present-day birth city, present-day death city   |

The primary city label takes `place.city.en` up to the first comma or opening
parenthesis and trims outer whitespace. The present-day label uses
`place.cityNow.en` with the same rule. Raw fields preserve the source strings. A
locality can have many spellings, and a city name alone may be ambiguous. No
manual corrections or additional aliases were used.

| Among retained records                         | Birth | Death |
| ---------------------------------------------- | ----: | ----: |
| Historical labels shortened at a comma         |   166 |   224 |
| Historical labels shortened at a parenthesis   |     0 |     0 |
| Present-day labels supplied                    |   556 |   556 |
| Present-day labels shortened at a comma        |   166 |   224 |
| Present-day labels shortened at a parenthesis  |     0 |     0 |
| Present-day and historical clean labels differ |    33 |     2 |

For two people the sets of accepted birth and death labels would overlap if
present-day aliases were also allowed. Both remain in the panel because their
primary answers are distinct. All 62 same-city exclusions already matched before
shortening. This restriction makes the two requested answers distinguishable.
The study cannot estimate performance for people born and deceased in the same
city.

## Reproduction

Run from the repository root with Python 3.12 or newer. The tests work offline
and use artificial answers. The second command downloads the records once or
uses the cached copy in `tmp/symbols/paragraph_facts/reference/`. It verifies
the source and every output against the SHA-256 digests in
[prepare.py](prepare.py). The API changes over time. Repeating the original
extraction after a change requires the matching cached `laureates.json`.

```sh
python3 -m unittest ai.training.paragraph_facts.reference.test_prepare
python3 -m ai.training.paragraph_facts.reference.prepare
```

| File             | SHA-256                                                            |
| ---------------- | ------------------------------------------------------------------ |
| `laureates.json` | `98b25d869ff07cd5e7af81784c841d68ee24ce906a5c4f2d66d135f9aeb81835` |
| `people.tsv`     | `0f2a2b4859c377108be8d7fed2404faf6880f1526dd086ea881f0ce870699d19` |
| `titles.tsv`     | `e667d6406d0a7dfe2ebbcaf6105157501411b25b483f4dac3a8cb1e50d8d6f56` |
| `answers.tsv`    | `2e46efff099bde5c623da2601d8e30fe710d499c1acce9abbd4f22efebd991cc` |
