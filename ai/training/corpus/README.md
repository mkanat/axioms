# Shared English data

Run from the repository root. These commands verify SHA-256 checksums on every
run and download missing archives with curl. Everything large stays under
`tmp/symbols/`, which Git ignores. The small experiments need only the first
command and Python 3.12 or newer. The next two use DuckDB solely to read Parquet
in an isolated environment. Each can run independently.

```sh
python3 -m ai.training.corpus.prepare
uv run --no-project --with duckdb==1.4.4 python -m ai.training.corpus.wiki
uv run --no-project --with duckdb==1.4.4 python -m ai.training.corpus.pg19
```

The PG-19 download occupies about 6.6 GiB. Allow another 23 GiB for the prepared
files, including a copy per book for studies of scale, plus 19 GiB if building
the [optional position index](../completion/README.md). Use `--workers 1` on the
last command to reduce memory and network concurrency. The default is four
workers.

## Prepared text

Tokens include punctuation. Removed counts are rows for the first three corpora
and whole books for PG-19.

| Text  | Split | Documents |       Rows |        Tokens | Removed | Blanks |
| ----- | ----- | --------: | ---------: | ------------: | ------: | -----: |
| Brown | train |       396 |     45,583 |       919,318 |       0 |        |
| Brown | dev   |        52 |      5,849 |       120,372 |      53 |  5,020 |
| Brown | test  |        52 |      5,775 |       121,147 |      80 |  4,908 |
| Books | train |         7 |     46,001 |       992,834 |       0 |        |
| Books | dev   |         2 |      6,538 |       123,811 |     188 |  5,561 |
| Books | test  |         2 |      5,303 |       130,813 |     138 |  3,983 |
| Wiki  | train |    28,472 |    860,942 |    99,203,929 |       0 |        |
| Wiki  | dev   |        60 |      1,826 |       209,061 |      15 |  1,758 |
| Wiki  | test  |        59 |      2,074 |       229,878 |      79 |  1,952 |
| PG-19 | train |    28,600 | 37,304,246 | 2,379,580,332 |       2 |        |
| PG-19 | dev   |        50 |     48,133 |     3,600,077 |       0 |        |
| PG-19 | test  |       100 |    139,022 |     8,370,882 |       0 |        |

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

Each source is processed separately. Brown, Books and Wiki keep repetitions
within a split and remove case-folded exact row duplicates in later splits,
prioritizing train, then dev, then test. PG-19 retains rows in their original
book context. All four contain repeated phrases and possible near-duplicates.
The original collections can contain outdated and offensive language.

**Check for overlapping editions before interpreting a score.** Our
[passage audit](overlap.md) found matches to training covering 12.85% of PG-19
test words, including nearly complete books. Excluding the 41 books with a match
of 256 words or at least 1,000 words covered leaves 59 books with 0.26%
coverage. This is a sensitivity check. Shorter or edited passages can survive.
All four Books holdouts recur in PG-19 training. Use them to evaluate systems
built independently of PG-19.

## Interface

Within each of `brown`, `books`, `wiki` and `pg19`, the UTF-8 files
`<split>.txt` and `<split>.ids` have one matching line per row, in document
order. Tokens are space-separated in original case. Row and token indices start
at zero. No artificial start or end is stored. Analyses can retain punctuation,
change the unit, or add boundaries explicitly.

Brown, Books and Wiki include an optional single-hole task. Development and test
TSV files contain document ID, row index, token index and the complete tokenized
row, with no header. The full row is for scoring. Hide the indexed token before
constructing the query. Select one internal alphabetic token by a fixed hash per
eligible row, without consulting the training observations. Require 6–40 tokens
for Brown and Books, at least 6 for Wiki paragraphs. Positions include
punctuation. Exact recovery rewards the writer's particular choice. Many other
continuations may be coherent.
