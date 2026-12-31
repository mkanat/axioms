# English Wikipedia paragraphs with separate link references

In [Symbols](../../../symbols.md), one written Mass can represent several
Meanings. We can ask whether the contexts of two uses of a word point to the
same page, then ask the same question of two different words or longer
Collections. The rendered links supply a reference chosen before any of our
experiments. Across the three splits there are **125,090,011 labelled spans**.

**Use the prose alone as evidence.** Link positions, widths and destinations are
for constructing and scoring evaluation questions. An unlinked occurrence has no
answer here. Two links to one page may point to different sections. Different
destination titles can also lead to the same subject through a redirect. Page
agreement measures a specific editorial choice and has these limits as evidence
about Meaning.

## Source and preparation

[English Wikipedia](https://en.wikipedia.org/) contributors, via Wikimedia
Enterprise's
[Structured Wikipedia](https://huggingface.co/datasets/wikimedia/structured-wikipedia/blob/main/README.md),
13 May 2026, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
The
[pinned release](https://huggingface.co/datasets/wikimedia/structured-wikipedia/tree/693ec78d0facb1bda16ed3356728f184cf2c4c83/enwiki/data)
contains 86 English files and 7,597,149 records. All declare the same license.
We selected, tokenized and indexed their text and derived a separate table of
link locations and destinations. The adapted data retains that license. Use each
source page's title and URL from `.pages` to credit its contributors when
sharing text. The revision URL identifies the precise version. See the
[attribution guidance](https://huggingface.co/datasets/wikimedia/structured-wikipedia/blob/main/README.md#attribution-information).

We verified each file against the full-source size and SHA-256 in the
[existing manifest](../structured.sha256). We retained the largest revision ID
per page, breaking ties by numeric shard and original row. This removed 414,266
superseded records. The [same abstract exclusions](../README.md) remove 14,912
pages with empty or repeated opening text. The three ordered page ID streams
exactly match the existing [digests](../prepared.sha256). For both Wikipedia
releases we hash the decimal page ID with SHA-256 and take the remainder
modulo 100. Remainder 0 assigns development, 1 assigns test and all other
remainders assign training.

We visit nested sections in source order and take only their paragraph values.
We omit headings, lists, tables, captions and standalone references. The
[shared tokenizer](../encyclopedia.py) preserves case, straightens curly
apostrophes, separates punctuation and collapses whitespace. Training uses the
resulting paragraphs with no inserted markers. We retain paragraphs without
links, keep repetitions in place and record pages with no nonempty paragraphs as
empty intervals.

| Split |     Pages | Without prose | Paragraphs |        Tokens | One-token links | Longer links |
| ----- | --------: | ------------: | ---------: | ------------: | --------------: | -----------: |
| Train | 7,024,915 |         1,616 | 48,642,388 | 3,391,170,214 |      40,832,822 |   81,775,467 |
| Dev   |    71,624 |            21 |    494,077 |    34,488,176 |         413,168 |      830,655 |
| Test  |    71,432 |            17 |    491,081 |    34,462,828 |         410,107 |      827,792 |

## Which labels survive?

The
[section representation](https://enterprise.wikimedia.com/docs/data-dictionary/)
supplies a paragraph string and a list of links. It gives their displayed text
and destination URL without offsets. [The locator](parse.py) requires the
literal display to occur exactly once in that original string, counting even
overlapping matches. Both ends must coincide with complete token boundaries. We
discard every candidate involved in an overlapping placement. Ambiguities stay
excluded even where only one placement covers whole tokens, as with `York` in
the invented phrase `York and Yorkshire`. Each exclusion counts once, at the
first applicable step.

| Link records                                      |       Train |       Dev |      Test |
| ------------------------------------------------- | ----------: | --------: | --------: |
| All paragraph links                               | 209,141,035 | 2,121,360 | 2,121,199 |
| No display supplied                               |  70,439,256 |   714,317 |   721,070 |
| Outside the English article URL prefix            |     699,365 |     6,786 |     7,254 |
| Query URL, including edit links                   |   2,101,581 |    20,758 |    21,471 |
| Missing or malformed destination                  |          44 |         1 |         0 |
| Display absent from paragraph                     |     325,895 |     3,311 |     3,245 |
| Repeated, no whole-token placement                |       1,957 |        33 |         9 |
| Repeated, one whole-token placement               |   1,176,723 |    11,920 |    11,958 |
| Repeated, several whole-token placements          |  11,625,637 |   118,731 |   116,692 |
| Unique but cuts a token or spans extra whitespace |       1,435 |        11 |        26 |
| Overlapping candidates                            |       5,792 |        70 |        24 |
| Unconfirmed colon title                           |     155,061 |     1,599 |     1,551 |
| Retained                                          | 122,608,289 | 1,243,823 | 1,237,899 |

We accept English Wikipedia article paths, remove fragments, decode URL escapes
once and convert underscores to spaces. A case-sensitive title match to a single
latest-revision page gives its exact ID. The lookup includes all 7,182,883
source pages, even those excluded by their abstract. An unmatched title or one
with multiple page IDs keeps a separate title key. We exclude unconfirmed titles
containing a colon because they may name another namespace. No redirects are
followed. Of 6,945,816 distinct destination titles, 4,551,720 match one page,
2,394,072 are unresolved and 24 match several page IDs. The title check
reproduced every assignment independently. Restrict to `exact` for questions
that require a confirmed page ID. Two missing ID fields carry no evidence of
agreement.

For 368 adjacent pairs of located spans, the source listed the later span first.
We store left-to-right occurrences with the original list index so the exact
link can be recovered. Character offsets count Unicode code points in the
original paragraph. Punctuation counts as a token, including inside multiword
displays. All positions and ordinals start at zero, with exclusive stops.
Positive target keys encode equality only, assigned on first occurrence in
development, then training, then test. Never compare their numerical distances.

## Reading the data

The generated files live under ignored `tmp/symbols/links/`. For each of
`train`, `dev` and `test`, the text files use UTF-8, tabs between fields and no
header.

| Suffix         | Fields or contents                                                                                                   |
| -------------- | -------------------------------------------------------------------------------------------------------------------- |
| `.txt`         | One space-separated paragraph per line                                                                               |
| `.ids`         | One source page ID per paragraph                                                                                     |
| `.pages`       | Page ID, revision, shard, original row, first paragraph, stop paragraph, title, source URL                           |
| `.paths`       | Dot-separated indices into `sections`, then successive `has_parts` arrays, one path per paragraph                    |
| `.links.tsv`   | Paragraph row, token start, token stop, target key, character start, character stop, original link ordinal           |
| `.repeats.tsv` | Held-out row, first 2026 train match, first 2023 train match, first dev match if testing. Missing witnesses use `-1` |
| `.json`        | Counts from extraction and label checks                                                                              |

The global `targets.tsv` and its development-only prefix `dev.targets.tsv` have
a key, page ID or `-`, status (`exact`, `unresolved` or `ambiguous`) and
destination title. The [reader](lookup.py) opens label data separately. The
development reader opens only its own target table.

```python
from ai.training.corpus.links.lookup import Paragraphs, References

with Paragraphs("dev") as corpus:
    row = 1
    words = corpus.text(row).split()
    page = corpus.by_row(row)
    provenance = page.title, page.url, page.revision_url, corpus.path(row)

with References("dev") as answers:
    occurrence = answers.links(row)[0]
    display = words[occurrence.start : occurrence.stop]
    destination = answers.target(occurrence.target)
```

Each `.rows` record stores text and path byte offsets and a page ordinal as
little-endian `<QQI`. The `.pages.idx`, `.links.idx` and target `.idx` files
store little-endian 64-bit byte offsets by page, paragraph and target key minus
one, respectively. Each index ends with an exclusive stop record.

## Checks and reproduction

[Source verification](verify.py) independently read all 86 pinned files. All
49,627,546 paragraphs and 125,090,011 retained displays passed checks of
paragraph order, page identity, revision, section path, case-sensitive text,
token and character intervals, display uniqueness and destination URLs.
[Title verification](targets.py) resolved the directory again from raw source
fields. Synthetic [tests](test_links.py) cover repeated and overlapping anchors,
punctuation, nested paths, ambiguous destinations, empty pages and missing label
files.

[Overlap screening](overlap.py) verifies the earlier page assignments and
records whole case-folded paragraph matches against both training snapshots. In
development 23,737 paragraphs repeat 2026 training text and 19,701 repeat 2023
training text, with 25,399 matching either. In test the corresponding counts are
23,956, 19,569 and 25,438. Another 49 test paragraphs match only development. In
total 9,538 test paragraphs occur in development. This screen cannot detect
shorter shared passages or paraphrases. These rows stay in place so a study can
report results separately for repeated paragraphs and those without a complete
match.

Use the commands below from the repository root with Python 3.12 or newer and
curl. The recorded files used CPython 3.13.15 and DuckDB 1.4.4 for Parquet
processing. Unicode tables can change between Python releases. The source files
stay in ignored `tmp/symbols/raw/links/` and total 37,163,742,694 bytes. The
final files take 24.15 GiB. Allow about 90 GiB including raw files, intermediate
shards and working space, plus any earlier snapshot you retain.

On this shared Linux host downloading with three workers took about five minutes
in total. The full preparation used at most six CPU cores. Recreating the source
selections from raw abstracts took seven minutes and reproduced the same
selections, byte for byte, as reading the original ID streams. Extraction took
ten minutes with five workers, assembly eight minutes and title verification
under a minute. The full source check took thirteen minutes with four workers.
GNU time reported a peak of 1.34 GiB for the largest verification process. The
overlap check took another five minutes. These timings depend on disk and CPU
load.

```bash
python3 -m unittest ai.training.corpus.links.test_links
python3 -m ai.training.corpus.links.fetch --workers 3
uv run --no-project --python 3.13.15 --with duckdb==1.4.4 python -m ai.training.corpus.links.plan
uv run --no-project --python 3.13.15 --with duckdb==1.4.4 python -m ai.training.corpus.links.extract --workers 5
python3 -m ai.training.corpus.links.merge
uv run --no-project --python 3.13.15 --with duckdb==1.4.4 python -m ai.training.corpus.links.targets
uv run --no-project --python 3.13.15 --with duckdb==1.4.4 python -m ai.training.corpus.links.verify --workers 4
```

The overlap step additionally uses the [2023 lead files](../README.md) and
[full article corpus](../articles/README.md). With those in place, reproduce
both overlap ledgers and check the complete output.

```bash
python3 -m ai.training.corpus.links.overlap
sha256sum --quiet -c ai/training/corpus/links/prepared.sha256
```
