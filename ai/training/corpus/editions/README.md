# Six English renderings of the same passages

Each of **30,682** verse numbers has six English texts. The versions of Genesis
1:1 offer one small test of [alignment](../../../symbols.md). `In the beginning`
and `At the first` put different Masses at the same distance from `God`. In a
third wording, `of` occurs before `God's`. An alignment on Start and one on
`God` see different possibilities.

Book, chapter and verse supply an external way to check a proposed
correspondence. They say very little about which individual words in the two
rows should correspond. A verse can span several sentences or end part way
through one. Translations can differ in interpretation and underlying text.

**Keep the edition files separate when the correspondence is the question.**
Handing the writer two rows with the same line number gives away their
correspondence. Independently reorder them and withhold the numbers if the task
is to discover the alignment. For a writing task, specify which versions supply
the wording at training time, what part of a new row the writer can read, and
whether it also gets another version of that verse.

## Obtain and check the text

From the repository root, with Python 3.12 or later and curl, run

```sh
python3 -m ai.training.corpus.editions.prepare
python3 -m ai.training.corpus.editions.overlap
sha256sum -c ai/training/corpus/editions/prepared.sha256
python3 -m ai.training.corpus.editions.audit
```

The download is 41,641,596 bytes. The prepared rows, locations and first overlap
checks use another 27,992,514 bytes. Everything stays under
`tmp/symbols/editions/`. Preparing the six editions together used about 410 MiB
of memory here. We reproduced all 33 files in [prepared.sha256](prepared.sha256)
on Python 3.12 and 3.14.

The [downloader](archive.py) obtains the USFM and verse-per-line (VPL) archives
at `https://ebible.org/Scriptures/<source>_<format>.zip`, using lowercase `usfm`
and `vpl`. These are the [original ZIP checksums](raw.sha256). All 402 inputs
used inside them have ZIP dates of December 25, 2026. The service repackages its
archives. We check the [contents actually read](books.sha256) on fresh and
cached downloads. For each archive, sort the used filenames, write the SHA-256
digest of each member, two spaces, its filename and a newline, and hash the
result. A changed book or verse export requires the cached source for exact
replay.

## Sources and relationships

All six sources are identified as public domain by eBible.org. Follow the links
for the editions and their notices.

| Key   | Source  | Text                                                                                         | Train tokens | Dev tokens | Test tokens |
| ----- | ------- | -------------------------------------------------------------------------------------------- | -----------: | ---------: | ----------: |
| asv   | eng-asv | [American Standard Version, 1901](https://ebible.org/Bible/details.php?id=eng-asv)           |      682,956 |     90,092 |     124,314 |
| bbe   | engBBE  | [Bible in Basic English, Samuel Henry Hooke](https://ebible.org/Bible/details.php?id=engBBE) |      710,823 |     97,088 |     131,315 |
| bsb   | engbsb  | [Berean Standard Bible](https://ebible.org/Bible/details.php?id=engbsb)                      |      633,217 |     83,999 |     115,682 |
| dby   | engDBY  | [Darby Translation, J. N. Darby](https://ebible.org/bible/details.php?id=engDBY)             |      673,545 |     88,581 |     122,488 |
| web   | engwebp | [World English Bible Updated](https://ebible.org/Bible/details.php?id=engwebp)               |      670,509 |     87,618 |     122,662 |
| ylt   | engylt  | [Young's Literal Translation, Robert Young](https://ebible.org/Bible/details.php?id=engylt)  |      701,727 |     91,813 |     129,044 |
| Total |         |                                                                                              |    4,072,777 |    539,191 |     745,505 |

The [Berean publishers](https://berean.bible/terms.htm) and
[eBible.org](https://ebible.org/engwebp/copyright.htm) ask that the editions'
names be reserved for faithful reproductions. These keys identify the _sources_
of tokenized research data. Attribute any new prose to the writing experiment.

The versions share a tradition and sometimes much more. The
[World English preface](https://ebible.org/study/content/texts/engwebp/FR0.html)
describes its revision of ASV. Measure the actual overlap too. Fold case and
keep alphabetic tokens. In 22,875 training addresses, how often do both versions
supply exactly the same words in order, a common run of eight or more words, or
no shared word at all?

| Pair      | Identical | Share eight | No shared word |
| --------- | --------: | ----------: | -------------: |
| asv / web |       653 |      13,967 |              0 |
| asv / dby |     1,657 |      15,919 |              0 |
| bbe / ylt |        77 |       1,452 |              7 |
| bsb / ylt |        36 |       1,340 |              8 |

The columns can overlap. [All 15 pairs](audit.txt) show why a test of Meaning
needs a check for literal clues, even with very different word choices.

## What constitutes a row?

Use the 66 books in [lookup.py](lookup.py). We fixed the split by book before
the downstream experiments. All versions of a book stay together. The Synoptic
Gospels and Acts are in training, as are the books of Samuel, Kings and
Chronicles. The holdouts have narrative, poetry, prophecy and letters. The
different books can still tell related stories and quote one another.

| Split | Books | Chapters | Shared rows | Excluded addresses |
| ----- | ----: | -------: | ----------: | -----------------: |
| Train |    37 |      871 |      22,875 |                372 |
| Dev   |    12 |      137 |       3,327 |                 14 |
| Test  |    17 |      181 |       4,480 |                 37 |

[Read the source markup](usfm.py) by explicit book, chapter and verse. The
parser handles the
[USFM markers](https://docs.usfm.bible/usfm/3.1.1/syntax.html) present in these
files. Discard titles, captions, cross-references, notes, speaker labels,
lexical attributes and styling. Join continuation lines. Retain supplied words,
dropping square brackets and asterisks. Apply
[the same tokenizer as the article corpus](../encyclopedia.py), preserving case,
straightening single quotes, separating punctuation and retaining internal
apostrophes and hyphens.

Independently [read the VPL export](plain.py), translating eleven different book
abbreviations. Verify agreement on the addresses in each edition. All
**184,092** retained rows agree after tokenization in both formats. The exports
come from the same project. Agreement checks extraction and cannot certify the
original numbering or the translation.

[The join](prepare.py) keeps only explicit, single, positive verse numbers. It
rejects unrecognized ranges and duplicate or out-of-order records. Among 31,105
distinct addresses, exclude the following, counting each once in this order.

| Reason                              | Addresses | Why                                                                                                      |
| ----------------------------------- | --------: | -------------------------------------------------------------------------------------------------------- |
| Missing in at least one version     |        21 | For example, three verses near the end of Romans appear in chapter 14 of `web` and chapter 16 elsewhere. |
| No letter in a version              |        20 | Some numbered units have only marks or a footnote.                                                       |
| Next to either kind of gap          |        51 | An adjacent verse in that chapter could contain some of the missing text.                                |
| Psalm openings or acrostic lines    |       171 | Headings can be embedded in the text or recorded separately.                                             |
| Other caption disagreements         |        26 | The two exports place descriptive material differently, including speaker labels.                        |
| Three consecutive dots or asterisks |       126 | A possible omission. This conservative screen also removes ordinary ellipses.                            |
| Shifted divisions in Genesis        |         8 | Young combines and divides material differently in 8:15–17 and 18:10–14.                                 |

[Check for shifts](audit.py) even when the numbers agree. Within a chapter
compare runs of letters `a`–`z` after case folding. If a word occurs exactly
once in each of two editions, count their verse-number difference. For a given
edition and verse, flag a shift of one in either direction when at least two
such observations support it and they outnumber zero differences. Look for the
same shift at two consecutive verses. This diagnostic found the two Genesis
passages above. It also flagged Berean Romans 13:6–7. Inspection there suggested
a change of words around paying taxes and owing money across adjacent verses. We
kept that passage. This exploratory check can miss short shifts or treat
repeated ideas as displacements. The remaining numbers are evidence of
correspondence, with no guarantee of an identical assertion.

## Use the files

```python
from ai.training.corpus.editions.lookup import rows
from ai.training.corpus.editions.overlap import flagged

r = next(rows("dev", ("bbe", "ylt")))
print(r.row, r.ref.book, r.ref.chapter, r.ref.verse)
print(r.text["bbe"])
print(r.row in flagged("dev"))
```

The files are UTF-8 with no header. Row and token offsets start at zero.
Original book line numbers, chapters and verses start at one.

- `<split>.ids` gives book code, chapter and verse separated by tabs. Use
  `r.ref.follows(previous.ref)` to require consecutive numbers within a chapter.
  Consecutive file rows can straddle an omitted verse.
- `<split>.<key>.txt` contains space-separated tokens, one row per address. Use
  these files without the IDs to withhold the source numbers.
- `<split>.lines.tsv` gives the USFM verse line for each version in table order.
- `<split>.breaks.tsv` gives row, edition, offset of next token, source line and
  USFM layout marker. This includes paragraphs, blank lines, poetry and lists.
  Several markers can precede one word. Some versions, such as Young, mark only
  the first paragraph of each chapter.
- `<split>.excluded.tsv` gives book, chapter, verse and every applicable flag.

## Check for earlier occurrences

[The main screen](overlap.py) folds case, then discards all tokens that do not
consist entirely of letters, including hyphenated words and contractions. Find
eight consecutive remaining words in a single earlier verse in any edition, or
the whole projected target if shorter. This screen can bring words together
across punctuation or an omitted token. We separately check
[complete case-folded rows with punctuation and all tokens retained](literal.py).
Both searches allow a hit inside a longer source row.

| Target | Earlier source | Any projected hit | At least 16 projected words | Whole projected row | Whole row retaining punctuation |
| ------ | -------------- | ----------------: | --------------------------: | ------------------: | ------------------------------: |
| Dev    | Train          |               354 |                          31 |                  22 |                               8 |
| Test   | Train          |               766 |                          28 |                  12 |                              11 |
| Test   | Dev            |               101 |                           1 |                   3 |                               2 |
| Dev    | PG-19 train    |             3,222 |                       2,028 |               1,981 |                           1,513 |
| Test   | PG-19 train    |             4,323 |                       2,720 |               2,545 |                           2,125 |

A hit in **any** version counts once per address. [Projected](audit.txt) and
[literal](literal.txt) counts also report each edition separately. Use the flags
for reporting after generating predictions. They can depend on a hidden part of
the verse.

**PG-19 exposes extensive parts of these holdouts.** Even with punctuation,
2,050 of 4,480 test rows from ASV recur within a PG-19 training paragraph. For
3,337 complete projected test matches counting versions separately, the first
witness was in [The Bible Story](https://www.gutenberg.org/ebooks/32736) 655
times and in [His Life](https://www.gutenberg.org/ebooks/16184) 599 times.
Removing only books called _The Bible_ would leave these witnesses available.
Use the dedicated edition split when the question concerns learning from other
passages.

Each `<split>.against-<source>.tsv` row gives target row, edition, projected
start, run length, source row, source edition and projected source start. One
longest occurrence per matching target version survives. For ties use the first
source row, edition, source start, then target start. For PG-19 the source row
is the training paragraph number and its edition field says `pg19`. The
`<split>.literal-<source>.tsv` files use the same columns with offsets in the
entire token sequence. The literal files contain only complete matches.

## Additional checks

With g++ and C++20, check the extraction fixtures, run the complete matching
comparison and compare the Python interval search with a
[separate streaming implementation](scan.cpp).

```sh
python3 -m unittest ai.training.corpus.editions.test_editions
python3 -m ai.training.corpus.editions.literal
python3 -m ai.training.corpus.editions.verify --literal
```

For the external comparison, prepare [PG-19](../README.md) and its
[full index](../../completion/README.md) first. The scanner reads the text and
vocabulary in one pass per projection. It uses integer lookups to skip
impossible intervals and checks each match against the actual IDs.

```sh
python3 -m ai.training.corpus.editions.books
python3 -m ai.training.corpus.editions.literal --books
python3 -m ai.training.corpus.editions.verify --books --literal
python3 -m ai.training.corpus.editions.audit --books
sha256sum -c ai/training/corpus/editions/additional.sha256
```

The [verification](verify.py) repeats all within-corpus comparisons in the other
implementation, including absences and tie choices, and checks all 26,348
projected and 4,514 literal PG-19 matches against the original prepared training
paragraphs and book IDs.
