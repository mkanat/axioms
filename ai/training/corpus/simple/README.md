# Two English accounts of one subject

How do we know where to look for related Meanings when the Masses differ? For
**206,026 subjects**, this study gives two English openings chosen by an
editorial link outside either passage. It also keeps each complete Simple
English article, including the line breaks before tokenization. The
[experiments](../../simple/README.md) take up the questions about alignment,
Mobility and construction in [Similarity from Symbols](../../../symbols.md).

Use the [pairing plan and file guide](plan.md) to read the files in
`tmp/symbols/simple/`. The primary cohort pairs identical original titles on a
shared item. A second cohort pairs different titles on a shared item. The topic
check supports a correspondence between whole pages. Two accounts of a person
can still disagree on the year of an event or give entirely different facts
about the person. Neither shared spelling nor a common item establishes the
Meaning of a particular use of a word.

## How often can the title mislead us?

Both editions come from Wikimedia's **1 November 2023** snapshots. Start with
241,787 Simple English pages and 6,407,814 ordinary English pages. Use exact
Unicode title equality before tokenization. There are 48,130 Simple titles
absent on the other side. Of the remaining 193,657, the later item records
divide as follows.

| Simple page flag | Equal items | Different items | Missing evidence |
| ---------------- | ----------: | --------------: | ---------------: |
| Unmarked         |     183,110 |           5,258 |            1,578 |
| Disambiguation   |       3,384 |             304 |               23 |

Among pages where both items are known, **5,562 of 192,056** literal matches
point to different items. Even among unmarked Simple pages, 2.79% conflict. A
title shared by two pages can make one of them a useful rival for the actual
counterpart. We give the [alignment study](../../simple/align/plan.md) both
alternatives when the split permits. Matching titles and item IDs stay out of
the prose supplied to the writer.

## Selection and exposure

Look up the [Wikidata item](https://www.wikidata.org/wiki/Help:Sitelinks)
independently for each page ID. Require exactly one occurrence of that item in
each reference table. The [selection](pair.py) makes the following exclusions in
order.

| Reason                                                                 | Simple pages |
| ---------------------------------------------------------------------- | -----------: |
| No item for the Simple page                                            |        2,010 |
| Item repeated in Simple metadata                                       |            0 |
| No ordinary page for the item in eligible English metadata             |        8,789 |
| More than one page for that item in eligible English metadata          |            4 |
| Matched ordinary page absent from the 2023 source                      |       23,281 |
| Matched ordinary introduction excluded by the earlier duplicate screen |        1,677 |
| **Retained**                                                           |  **206,026** |

The earlier [ordinary corpus](../README.md) keeps the first case-folded copy of
an opening in the snapshot and assigns pages by immutable page ID. Preserve its
development and test partitions. Split only its training IDs again by the
[fixed hash rule](plan.md#page-assignment). Neither the wording of a Simple
opening nor its length enters selection.

| Partition | Same title | Different titles | Prior ordinary English exposure |
| --------- | ---------: | ---------------: | ------------------------------- |
| Train     |    154,231 |           17,580 | Training                        |
| Calibrate |      8,806 |            1,027 | Training                        |
| Dev       |      1,795 |              221 | Development                     |
| Reserve   |     18,263 |            2,051 | Training                        |
| Test      |      1,851 |              201 | Evaluation                      |

Both final partitions were reserved before any paired evaluation. A writer using
outside tables made from the earlier ordinary training file has already had
access to the ordinary side of Reserve. The **test** partition is the stricter
check for prior training exposure. Keep its relatively small different-title
group visible.

## What is in the text?

Take the first nonblank line in each account as an opening. Straighten curly
apostrophes and use the shared [tokenizer](../encyclopedia.py), preserving case.
Also keep the unmodified Simple body as a JSON string and each nonblank source
line separately in tokenized form. These extracted lines can be headings,
captions, list items, fragments and passages in other languages. The release
does not type lines by function. Its ordinary snapshot also
[omits some articles](../README.md#sources-and-boundaries).

| Partition |   Pairs | Ordinary opening tokens | Simple opening tokens | All Simple tokens | Simple rows |
| --------- | ------: | ----------------------: | --------------------: | ----------------: | ----------: |
| Train     | 171,811 |              11,009,595 |             7,715,443 |        32,466,739 |   2,150,882 |
| Calibrate |   9,833 |                 633,476 |               439,008 |         1,982,105 |     133,116 |
| Dev       |   2,016 |                 132,637 |                92,828 |           383,720 |      25,360 |

The complete Simple text includes its opening. All released pairs have nonempty
openings. Of the Simple training rows, 961,796 already occur as a paragraph or
opening on an earlier training page, including ordinary openings. Short
recurring headings and lists count. Only 14 entire Simple training accounts
repeat an earlier one. The [overlap ledger](overlap.py) records these cases and
an explicit duplicate screen without silently changing row numbers.

| Partition | Pass screen | Equal openings | Simple opening inside ordinary | Simple opening equal to another ordinary training lead |
| --------- | ----------: | -------------: | -----------------------------: | -----------------------------------------------------: |
| Train     |     171,106 |          3,691 |                          6,693 |                                                    285 |
| Calibrate |       9,789 |            190 |                            354 |                                                     13 |
| Dev       |       2,008 |             34 |                             61 |                                                      4 |

Containment requires a single continuous run with punctuation and allows
equality. The last column searches **all 6,249,159** prior ordinary training
leads and excludes the paired page itself. A pair can pass the duplicate screen
and still have identical openings within that pair. A successful completion may
also copy a shorter run from its current source.

See the [whole-article check](scale.md) and its
[follow-up on changing the origin](scale-positions.md) for the difference
between observing a Mass somewhere and finding it in an appropriate position.

## Sources and credit

- Ordinary and Simple English Wikipedia contributors, via
  [Wikimedia's release](https://huggingface.co/datasets/wikimedia/wikipedia),
  the [ordinary 41-file manifest](../encyclopedia.sha256) and
  [one Simple file](https://huggingface.co/datasets/wikimedia/wikipedia/tree/b04c8d1ceb2f5cd4588862100d08de323dccfbaa/20231101.simple).
  The release lists
  [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) and the
  [GFDL](https://www.gnu.org/licenses/fdl-1.3.html), with some text available
  only under the Creative Commons license. Preserve the attribution and
  share-alike terms for the selected and tokenized passages. Use the title,
  edition and page URL in `.meta` to identify the contributing community.
  Page-ID links resolve to a page whose content may have changed. The original
  files identify the snapshot but omit precise revision IDs.
- [Simple page properties](https://dumps.wikimedia.org/simplewiki/20260501/) on
  1 May 2026 supply `wikibase_item` and `disambiguation`. The
  [page property table](https://www.mediawiki.org/wiki/Manual:Page_props_table)
  indexes each by its own page ID. The table contains 402,110 item mappings and
  5,284 disambiguation flags across the release.
- Ordinary English IDs come from the
  [Wikimedia Enterprise release](../links/README.md) of 13 May 2026,
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Use
  `main_entity.identifier` from the 7,167,971 retained English pages across all
  partitions. The [projection](../descriptions/entities.py) supplies only page,
  revision and optional item IDs. Wikidata contributors publish
  [structured item data under CC0](https://www.wikidata.org/wiki/Wikidata:Licensing).
- For a secondary check on nominal rivals only, use
  [English page properties](https://dumps.wikimedia.org/enwiki/20260601/) on 1
  June 2026. This was the earliest month still listed for English Wikipedia when
  we added this check. An English disambiguation page can be an easier rival
  because of its form. The [numeric excerpt](rival-marks.tsv) preserves page ID,
  item number or zero and disambiguation flag for all 5,562 title conflicts, in
  order of page ID. The [secondary check](ambiguity.py) writes `.rival.en.marks`
  for each different-title split after candidate selection. An empty row
  indicates no nominal rival. A dash indicates a missing or changed item. Only
  with matching item evidence do `1` and `0` indicate marked and unmarked pages.
  Use the field only to break down already issued predictions.

The item and flag evidence postdates both accounts. Page moves, merges,
deletions or changes of subject can invalidate individual pairings. An item
conflict can reflect changed metadata. No 2026 article prose, description or
link labels enter the paired texts.

## Reproduce the pairing

Start at the repository root with the raw 2023 **ordinary** Parquet files and
their prepared introductions from the [corpus instructions](../README.md). No
complete ordinary article index is needed. For this study, budget about 1.3 GiB
more for the Simple source, titles, both cohorts and ledgers. The archive
[roster.tsv.xz](roster.tsv.xz) keeps the numeric excerpt of the later metadata,
so the 2026 snapshots need not remain available.

```bash
simple_python() {
  uv run --no-project --python 3.13.15 --with duckdb==1.4.4 python "$@"
}
simple_python -m unittest ai.training.corpus.simple.test_simple ai.training.corpus.simple.test_scale
simple_python -m ai.training.corpus.simple.source --roster
simple_python -m ai.training.corpus.simple.pair --roster
```

The following step writes only training, calibration and development data. Keep
the two final partitions out of any changes to the study design. For
reproduction of the finished study, repeat with `phase=evaluation` after
preparing development data. The overlap check revisits earlier rows to establish
their priority and verifies that their ledgers are unchanged.

```bash
phase=development
simple_python -m ai.training.corpus.simple.prepare "$phase" --roster
simple_python -m ai.training.corpus.simple.rivals "$phase" --roster
simple_python -m ai.training.corpus.simple.ambiguity "$phase"
simple_python -m ai.training.corpus.simple.overlap "$phase"
simple_python -m ai.training.corpus.simple.overlap "$phase" --legacy
sha256sum -c "ai/training/corpus/simple/$phase.sha256"
```

The [compressed roster](source.py) stores four tab-separated integers per line.
They are the Simple ID, ordinary ID, Wikidata item number and Simple
disambiguation flag. Zero indicates an absent ID or item. The first 241,787 rows
cover all original Simple IDs in increasing order. Another 5,758 rows with no
Simple ID preserve the English alternatives needed to test uniqueness and
competing titles. The source reader checks the archive and the exact
decompressed bytes. An ambiguous item can require multiple rows. The
[selection code](pair.py) applies the same uniqueness check to the roster as to
the full releases.

### Independent audit with the original metadata

When those releases are available, prepare the three `.entities` files using the
[metadata instructions](../descriptions/README.md). The raw
[source route](source.py) also downloads the Simple page properties. The
secondary check downloads 454,495,593 bytes of English page properties. The
[archive builder](archive.py) writes only to the ignored output directory.

```bash
simple_python -m ai.training.corpus.simple.source
simple_python -m ai.training.corpus.simple.archive
xz -dc ai/training/corpus/simple/roster.tsv.xz | cmp - tmp/symbols/simple/roster.tsv
simple_python -m ai.training.corpus.simple.ambiguity extract
cmp ai/training/corpus/simple/rival-marks.tsv tmp/symbols/simple/rival-marks.tsv
sha256sum -c ai/training/corpus/simple/inputs.sha256
simple_python -m ai.training.corpus.simple.verify "$phase"
```

For a full replay from the dated snapshots, omit `--roster` from the pair,
preparation and rivals commands. The [independent verifier](verify.py)
reconstructs candidate membership from the Parquet sources, separately parses
page properties and joins the two releases in DuckDB. It compares each released
body with the source digest, retokenizes it, checks the ordinary introduction
against its ordinal and title, and reconstructs the repeat ledger with literal
texts. A run of length `k` is verified by finding an equal window of width `k`
and ruling out any of width `k + 1`. These checks passed on all 183,660
training, calibration and development pairs.
