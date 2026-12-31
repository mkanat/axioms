# Beyond an article’s opening paragraph

How much more can we observe by following the **same pages** from their first
paragraphs to their ends? The [lead study](../README.md) uses 310,334,614
training tokens. Here the later paragraphs add 3,248,944,762. Both counts
include punctuation. The 3,559,279,376 tokens in these full articles already
include the leads.

We used the [same 41 files](../encyclopedia.sha256) by
[English Wikipedia contributors](https://huggingface.co/datasets/wikimedia/wikipedia/tree/main/20231101.en)
from 1 November 2023. We checked each file, the old splits, every retained page
ID, the tokenized title and the complete first paragraph including case. The
31,249 pages dropped for duplicate openings stay out. All the limitations of the
earlier snapshot still apply, including missing pages and overlap with later
Wikipedia versions.

| Split       |  Articles |  Paragraphs |        Tokens |
| ----------- | --------: | ----------: | ------------: |
| Training    | 6,249,159 | 165,133,872 | 3,559,279,376 |
| Development |    63,781 |   1,675,644 |    36,198,367 |
| Test        |    63,625 |   1,683,872 |    36,255,189 |

Here a paragraph is a nonblank line in the source article. This includes
headings, list entries, fragments and passages in other languages. We
[tokenize](../encyclopedia.py) exactly as before. A nonblank line can yield zero
tokens, for instance a line entirely of underscores. The paragraph keeps its
place. There are 263 such training rows, none in development and one in test.

## How often can we observe a Mass?

Take all alphabetic tokens in the held-out articles. Count each spelling once,
then each occurrence separately. Fold case before looking for the **same**
spelling in the training text. We used Python’s `isalpha()`, so a token
containing an apostrophe or hyphen is outside these totals. Neither titles nor
article IDs contribute to exposure.

| Test unit                       | Denominator | In leads at least once | In articles at least once | In leads at least ten times | In articles at least ten times |
| ------------------------------- | ----------: | ---------------------: | ------------------------: | --------------------------: | -----------------------------: |
| Distinct spellings              |     536,395 |                407,517 |                   486,222 |                     219,789 |                        403,486 |
| Occurrences                     |  28,436,659 |             28,235,955 |                28,374,673 |                  27,847,590 |                     28,249,612 |
| Distinct spellings, development |     534,387 |                408,133 |                   487,195 |                     220,178 |                        403,995 |
| Occurrences, development        |  28,410,479 |             28,212,812 |                28,352,518 |                  27,820,780 |                     28,226,129 |

At ten observations, coverage of distinct test spellings rises from 40.98% to
75.22%. Coverage of test **positions** rises much less, from 97.93% to 99.34%.
Common words account for many positions. Even with the entire snapshot, 50,173
distinct alphabetic spellings in test are completely absent from training. Ten
occurrences of one spelling can repeat a single use or cover several different
Meanings. The [counts](coverage.py) describe the opportunity to see the Mass
again. To test a specific Mobility we need the positions around those
occurrences.

[See the positions around jumped and the check for overlapping passages.](positions.md)

## Use articles, paragraphs or individual positions

All generated data are in `tmp/symbols/articles/`. The three UTF-8 files for
each split share the same article order as the original leads.

- `train.txt` contains one paragraph per line, tokenized, with case retained.
- `train.ids` gives its page ID on the corresponding line.
- `train.pages` gives one article per line. The tab-separated fields are page
  ID, first paragraph number, exclusive stop and tokenized title. There is no
  header. All positions start from zero.

Replace `train` by `dev` or `test` for the other splits. The [lookup](lookup.py)
uses verified byte offsets so a search for a single page can skip everything
before it. Numeric page IDs increase within each of four runs in each split.
Searching those runs lets us keep the original order. This example works after
the first three preparation commands below.

```python
from ai.training.corpus.articles.lookup import Articles

articles = Articles("train")
page = articles.by_id("12")
print(page)  # Anarchism, 109 paragraphs and 7,548 tokens
print(articles.at(page.number) == articles.by_row(page.stop - 1))
for paragraph in articles.paragraphs(page):
    words = paragraph.split()
```

The optional [position index](index.py) supports the same
[lookups](../../completion/index.py) as the books. Each part takes whole
articles, through the first one to bring it to a billion tokens or the last
article in the split. This bounds memory and keeps offsets inside the four-byte
table format. Each part starts at local paragraph zero. `part.global_row()`
converts back to the training file’s shared numbering.

| Part |   First row | Exclusive stop |  Articles |        Tokens | Distinct Masses |
| ---- | ----------: | -------------: | --------: | ------------: | --------------: |
| 00   |           0 |     47,494,844 | 1,739,121 | 1,000,001,180 |       6,000,893 |
| 01   |  47,494,844 |     95,579,685 | 2,018,605 | 1,000,000,385 |       6,164,220 |
| 02   |  95,579,685 |    142,849,111 | 1,934,777 | 1,000,000,848 |       6,095,419 |
| 03   | 142,849,111 |    165,133,872 |   556,656 |   559,276,963 |       3,857,476 |

The four vocabularies have **13,568,174** distinct nonempty case-folded
spellings in their union, including numbers and punctuation. Convert word IDs to
spellings before combining results across parts. Each vocabulary assigns its own
IDs, with zero reserved for End. The index keeps paragraphs separate even within
one article.

```python
from ai.training.completion.index import Index
from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles

pages = Articles("train")
for part in shards():
    table = Index(part.directory)
    query = table.encode(["jumped", "over", "the"])
    for at in table.witnesses(query, 3):
        row = part.global_row(table.row(at))
        after = table.words[table.text[at + 1]] or "(End)"
        print(pages.by_row(row).page, row, after)
    del table
```

## Reproduce

Run from the repository root. Skip the first command if the leads and their
source files are already present. Only that command downloads articles. The new
data occupy about 20 GiB for text and lookup tables plus 29 GiB for the four
position indices. Allow another 20 GiB temporarily during preparation. Building
one index needs a C++20 compiler and about 8 GiB of memory for the sort. Use
`--workers 1` to limit concurrent encoding or `--part 00` to build only the
first part.

```sh
uv run --no-project --with duckdb==1.4.4 python -m ai.training.corpus.encyclopedia
uv run --no-project --with duckdb==1.4.4 python -m ai.training.corpus.articles.prepare
python3 -m ai.training.corpus.articles.lookup
sha256sum -c ai/training/corpus/articles/prepared.sha256
python3 -m ai.training.corpus.articles.index --workers 4
sha256sum -c ai/training/corpus/articles/index.sha256
python3 -m ai.training.completion.build_large encyclopedia
python3 -m ai.training.corpus.articles.coverage
python3 -m ai.training.corpus.articles.jumped
LC_ALL=C sort -u tmp/symbols/articles/index/0?/words | grep -c .
python3 -m unittest ai/training/corpus/articles/test*.py
```

The digests here used Python 3.13.15 for the two Parquet readers, Python 3.14.11
for the position tables and little-endian four-byte unsigned integers. Unicode
versions can affect tokenization and case folding. The ordinary test suite uses
only tiny fixtures. Running it under the same DuckDB command also exercises the
optional Parquet test. We repeated the full extraction with a different worker
count. All nine text, ID and page files matched byte for byte. The large index
check covers every article boundary and at least 10,000 scattered positions per
part. The [passage audit](positions.md) gives separate commands for checking
cross-split reuse.
