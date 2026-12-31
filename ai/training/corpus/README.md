# Shared English data

Run from the repository root. The downloaders verify SHA-256 checksums on each
run, including cached copies. Everything large stays under `tmp/symbols/`, which
Git ignores. The small experiments need only the first command and Python 3.12
or newer. The larger corpora use DuckDB for Parquet input and preparation in an
isolated environment. Each source can be prepared independently. The last two
commands go together.

```sh
python3 -m ai.training.corpus.prepare
uv run --no-project --with duckdb==1.4.4 python -m ai.training.corpus.wiki
uv run --no-project --with duckdb==1.4.4 python -m ai.training.corpus.pg19
python3 -m ai.training.corpus.tatoeba
uv run --no-project --with duckdb==1.4.4 python -m ai.training.corpus.encyclopedia
uv run --no-project --with duckdb==1.4.4 python -m ai.training.corpus.structured
uv run --no-project --with duckdb==1.4.4 python -m ai.training.corpus.abstracts
```

The PG-19 download occupies about 6.6 GiB. Allow another 23 GiB for the prepared
files, including a copy per book for studies of scale, plus 19 GiB if building
the [optional position index](../completion/README.md). The encyclopedia
download occupies 10.8 GiB plus 3.6 GiB for prepared files and 2.5 GiB for its
optional index. The second Wikipedia snapshot (Structured) transfers 4.5 GiB,
stores 1.4 GiB and needs about 6.8 GiB for prepared files and 4.6 GiB for the
optional index. Use `--workers 1` on the PG-19 or Wikipedia commands to reduce
memory and network concurrency. The default is four workers, except eight for
the Structured download.

For [complete articles](articles/README.md), start with the Encyclopedia
download. The same page IDs and leads are used throughout. A second pass through
the local files keeps the rest of each article, including headings and lists.
Allow 20 GiB for the additional prepared text and lookups, 29 GiB for the
optional indices and 20 GiB of temporary space. The article totals **include**
the leads. Use [the overlap checks](articles/positions.md) when testing a
continuation, since entire paragraphs sometimes recur on another page.

For [2026 prose and links](links/README.md), keep the same Structured Wikipedia
page assignments, download all sections and use their 3.39 billion training
positions. The separate references are for evaluation. Allow 35 GiB for the
source and 25 GiB for the prepared files, plus temporary space. The optional
[all-paragraph index](links/index/README.md) occupies another 25.78 GiB and uses
unsigned four-byte positions. Its training-only
[matrix comparison](links/index/sample.txt) repeats the six-word example in the
paper on naturally occurring prose. The Structured and Prose rows below describe
overlapping material.

For conversations see [short utterances](tatoeba.md) and
[parliamentary speech](speech/README.md). Speech retains the original debate and
turn order. The unit counted as a document below is a parliamentary meeting. For
Tatoeba, the grouping unit connects direct and shared-translation links. The
complete splits of both sources are described beside their downloaders.

For [six English renderings](editions/README.md), 22,875 training addresses have
a row in each version, together **4,072,777 tokens**. Twelve whole books are
reserved for development and 17 for test. Keep this material separate from PG-19
when testing a new rendering. The corpus guide measures the overlap.

The [English dictionary inventory](entries/README.md) and a
[separate check of the source markup](entries/markup/README.md) supply external
readings, word relationships and examples on 1,499,161 English entries. The
writing studies calling for unlabelled training do not get a dictionary.

## Prepared text

Tokens include punctuation. Removed counts are rows for the first three corpora
and whole books for PG-19. Both Wikipedia snapshots remove repeated leads before
splitting. Their counts exclude titles.

| Text         | Split | Documents |        Rows |        Tokens | Removed | Blanks |
| ------------ | ----- | --------: | ----------: | ------------: | ------: | -----: |
| Brown        | train |       396 |      45,583 |       919,318 |       0 |        |
| Brown        | dev   |        52 |       5,849 |       120,372 |      53 |  5,020 |
| Brown        | test  |        52 |       5,775 |       121,147 |      80 |  4,908 |
| Books        | train |         7 |      46,001 |       992,834 |       0 |        |
| Books        | dev   |         2 |       6,538 |       123,811 |     188 |  5,561 |
| Books        | test  |         2 |       5,303 |       130,813 |     138 |  3,983 |
| Wiki         | train |    28,472 |     860,942 |    99,203,929 |       0 |        |
| Wiki         | dev   |        60 |       1,826 |       209,061 |      15 |  1,758 |
| Wiki         | test  |        59 |       2,074 |       229,878 |      79 |  1,952 |
| PG-19        | train |    28,600 |  37,304,246 | 2,379,580,332 |       2 |        |
| PG-19        | dev   |        50 |      48,133 |     3,600,077 |       0 |        |
| PG-19        | test  |       100 |     139,022 |     8,370,882 |       0 |        |
| Encyclopedia | train | 6,249,159 |   6,249,159 |   310,334,614 |         |        |
| Encyclopedia | dev   |    63,781 |      63,781 |     3,180,410 |         |        |
| Encyclopedia | test  |    63,625 |      63,625 |     3,154,827 |         |        |
| Articles     | train | 6,249,159 | 165,133,872 | 3,559,279,376 |         |        |
| Articles     | dev   |    63,781 |   1,675,644 |    36,198,367 |         |        |
| Articles     | test  |    63,625 |   1,683,872 |    36,255,189 |         |        |
| Structured   | train | 7,024,915 |   7,024,915 |   596,602,881 |         |        |
| Structured   | dev   |    71,624 |      71,624 |     6,102,349 |         |        |
| Structured   | test  |    71,432 |      71,432 |     6,074,924 |         |        |
| Prose        | train | 7,024,915 |  48,642,388 | 3,391,170,214 |         |        |
| Prose        | dev   |    71,624 |     494,077 |    34,488,176 |         |        |
| Prose        | test  |    71,432 |     491,081 |    34,462,828 |         |        |
| ParlaMint-GB | train |     1,740 |     536,113 |   108,720,991 |         |        |
| ParlaMint-GB | dev   |       267 |      75,093 |    17,359,012 |         |        |
| ParlaMint-GB | test  |       202 |      59,706 |    12,740,250 |         |        |
| Tatoeba      | train | 1,362,442 |   1,635,630 |    14,632,040 |         |        |
| Tatoeba      | dev   |   170,885 |     205,319 |     1,838,607 |         |        |
| Tatoeba      | test  |   171,169 |     203,203 |     1,822,542 |         |        |

## Sources and boundaries

- [Brown](https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/brown.zip)
  by W. N. Francis and H. Kučera, distributed by NLTK. Keep existing sentence
  boundaries and tokens, including punctuation. Discard tags before analysis.
  Order source files within each genre by the SHA-256 of the file ID. Give the
  first and second tenths, each rounded to the nearest file, to development and
  test. No genre labels enter the position tables.
- [Gutenberg selections](https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/gutenberg.zip)
  distributed by NLTK. Use the eleven prose works listed in
  [prepare.py](prepare.py). Hold out Bryant's stories and Chesterton's _The Man
  Who Was Thursday_ for development, Austen's _Persuasion_ and Carroll's
  _Alice's Adventures in Wonderland_ for test. Authors can recur. Remove title
  lines and the trailing archive material in _The Ball and the Cross_. Break at
  paragraphs and at sentence punctuation followed by whitespace, allowing a
  closing quote. Separate punctuation, keeping internal hyphens and apostrophes.
  This simple rule splits dialogue and abbreviations imperfectly. Short headings
  survive.
- [WikiText-103 raw v1](https://huggingface.co/datasets/Salesforce/wikitext/tree/main/wikitext-103-raw-v1)
  by Stephen Merity, Caiming Xiong, James Bradbury and Richard Socher, from
  Wikipedia contributors. Keep the supplied split, tokenization and paragraph
  rows, including special tokens such as `@-@`. Remove blank lines and headings.
  A single pair of equals signs surrounded by blank rows opens an article. This
  heuristic avoids many table fragments but may still misidentify a boundary.
  Remove articles whose case-folded title occurred in an earlier split. This
  excluded _The Hustler (film)_ from test. Blank lines, headings and excluded
  articles are outside the row counts above. Repetitions inside training include
  240 redundant article bodies. Some individual studies test removal of repeated
  paragraphs.
- [PG-19](https://github.com/google-deepmind/pg19) from Project Gutenberg, via a
  [Parquet mirror](https://huggingface.co/datasets/emozilla/pg19) with a
  [25-file manifest](pg19.sha256). Keep the supplied book splits. Break at blank
  lines, straighten curly single quotes, and separate punctuation as for Books.
  Paragraphs can contain several sentences or fragments. Contents include verse,
  headings, boilerplate and passages in other languages. Order by the SHA-256 of
  the Gutenberg ID with prefix `pg`. Skip an identical tokenized book after the
  first copy, prioritizing test, then dev, then train. Both skipped books
  duplicate other training books. [pg19.py](pg19.py) saves `books.tsv` with the
  ID, row and token counts and checksum for each retained book.
- [English Wikipedia, 1 November 2023](https://huggingface.co/datasets/wikimedia/wikipedia/tree/main/20231101.en)
  by Wikipedia contributors, via the [41-file manifest](encyclopedia.sha256).
  All 6,407,814 source page IDs and titles were distinct, each with a nonempty
  opening. [encyclopedia.py](encyclopedia.py) takes the first nonblank line and
  uses the PG-19 tokenizer on it and the separate title. Keep the first copy of
  each case-folded tokenized opening, removing 31,249 repeats. Assign page IDs
  by SHA-256 modulo 100, with 0 for dev, 1 for test and the remainder for train.
  This snapshot is incomplete. For instance, even its original Parquet files
  contain no articles titled `Japan`, `Hydrogen` or `London`. A mention of one
  of these words can still occur on other pages. The
  [source discussion](https://huggingface.co/datasets/wikimedia/wikipedia/discussions/59)
  documents further gaps.
- [Structured Wikipedia, 13 May 2026](https://huggingface.co/datasets/wikimedia/structured-wikipedia/tree/693ec78d0facb1bda16ed3356728f184cf2c4c83/enwiki/data)
  from Wikimedia Enterprise and Wikipedia contributors
  ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)).
  [structured.py](structured.py) requests just the English identifiers, titles,
  abstracts and revision IDs in the [86 pinned files](structured.sha256) by HTTP
  byte range. Verify the source revision, advertised size and digest, downloaded
  bytes and local Parquet projections. Use DuckDB 1.4.4 for matching
  serialization. [abstracts.py](abstracts.py) takes the highest revision ID per
  page, choosing the earliest physical occurrence for ties. There were 7,597,149
  source records for 7,182,883 distinct IDs. Drop 9,230 empty abstracts and
  5,682 repeated tokenized abstracts. The row is the **whole abstract**, which
  can contain several paragraphs, lists or markup. Use the same tokenizer,
  duplicate rule and ID split as for the earlier snapshot. All three example
  titles above occur in this training split.

WikiText and both Wikipedia snapshots can include versions of the same articles.
Keep their evidence and evaluation separate. Checking a rule on the same
questions in two snapshots measures sensitivity to coverage, wording, unit
length and time. The [page comparison](../facts/overlap.py) found 6,147,130
training IDs in common. These account for 98.37% of the earlier source and
87.50% of the later one. In 1,321,372 cases the tokenized text including case
was identical. In 1,020,820 more the earlier row was an exact prefix of the
later one.

[Tatoeba](tatoeba.md) adds 2,044,152 everyday English utterances and a separate
source of evidence about similar Meanings. The 1,635,630 training rows have
14,632,040 tokens. Hold out entire connected groups of sentences based on
repetitions, direct English links and shared translations. The English positions
and independent link labels are in different files. This export changes weekly.
See its separate guide before fetching a new version.

[ParlaMint-GB](speech/README.md) adds 670,912 English parliamentary turns. Use
the identified speakers, breaks and order within a debate to change the unit
from a word to one turn or an entire exchange. The first six years have
108,720,991 training tokens. The following year and a half supply two later
tests.

Each source is processed separately. Brown, Books and Wiki keep repetitions
within a split and remove case-folded exact row duplicates in later splits,
prioritizing train, then dev, then test. PG-19 retains rows in their original
book context. All contain repeated phrases and possible near-duplicates. The
original collections can contain outdated and offensive language.

**Check for overlapping editions before interpreting a score.** Our
[passage audit](overlap.md) found matches to training covering 12.85% of PG-19
test words, including nearly complete books. Excluding the 41 books with a match
of 256 words or at least 1,000 words covered leaves 59 books with 0.26%
coverage. This is a sensitivity check. Shorter or edited passages can survive.
All four Books holdouts recur in PG-19 training. Use them to evaluate systems
built independently of PG-19.

## Interface

Within each of `brown`, `books`, `wiki`, `pg19`, `encyclopedia` and
`structured`, the UTF-8 files `<split>.txt` and `<split>.ids` have one matching
line per row, in document order. In `encyclopedia` and `structured`,
`<split>.titles` is aligned with these two files. Tokens are space-separated in
original case. Row and token indices start at zero. No artificial start or end
is stored. Analyses can retain punctuation, change the unit, or add boundaries
explicitly.

Brown, Books and Wiki include an optional single-hole task. Development and test
TSV files contain document ID, row index, token index and the complete tokenized
row, with no header. The full row is for scoring. Hide the indexed token before
constructing the query. Select one internal alphabetic token by a fixed hash per
eligible row, without consulting the training observations. Require 6–40 tokens
for Brown and Books, at least 6 for Wiki paragraphs. Positions include
punctuation. Exact recovery rewards the writer's particular choice. Many other
continuations may be coherent.

## Verify the prepared inputs

[prepared.sha256](prepared.sha256) records the files used here, including the
blank positions, document IDs and article titles. The reference preparation used
Python 3.14 for the small archives and 3.13 for the Parquet preparations.
Differences between Unicode versions can affect the treatment of some letters.
To check one prepared source, use its path as a filter. The revision test uses
its own small Parquet files.

```sh
sha256sum --check ai/training/corpus/prepared.sha256
grep 'tmp/symbols/brown/' ai/training/corpus/prepared.sha256 | sha256sum --check
uv run --no-project --with duckdb==1.4.4 python -m unittest ai.training.corpus.test_data
```
