# Two more English editions

The [six-edition corpus](../README.md) supplies 30,682 addresses for comparing
English renderings. Two further editions give **29,516** comparable addresses
after checking the divisions, 96.2% of the original rows. The two new columns
contain **1,730,919 tokens**. They let us try the
[unpaired experiment](../../../editions/unpaired/cohort.py) on new wordings of
passages already represented in the corpus.

**Keep the keys separate from the text during discovery.** The two text files
line up exactly. Use the experiment's independent ordering for each edition.
Reserve the keys and the original order for forming the comparison set and
checking answers. A row is a printed division. It may contain parts of several
sentences.

## Sources

eBible.org lists both editions as
[public domain in the United States](https://ebible.org/Scriptures/copyright.php).
The files use the short keys supplied to the experiment while the source
identities were withheld.

| Key   | Source       | Edition and notice                                                       | Raw rows |
| ----- | ------------ | ------------------------------------------------------------------------ | -------: |
| `one` | `engwebster` | [Noah Webster Bible, 1833](https://ebible.org/details.php?id=engwebster) |   31,102 |
| `two` | `enggnv`     | [Geneva Bible, 1599](https://ebible.org/details.php?id=enggnv)           |   31,090 |

Both cover all 66 original books and all 1,189 chapters. Webster
[revised the language of the King James Bible](https://www.folger.edu/blogs/collation/the-kjv-ben-franklin-and-noah-webster/).
The
[Geneva translation](https://wwwe.lib.cam.ac.uk/CUL/exhibitions/KJV/forchurch.html)
predates it. This edition retains early spellings. A change of spelling alone
can change a symbol's [Mass](../../../../symbols.md). These are distinct
editorial sources within a shared English tradition. The experiment cannot
assume independent wording or an unfamiliar subject.

## Reproduce the files

From the repository root, prepare the [original six](../README.md) first. The
remaining commands require Python 3.12 or later and curl.

```sh
python3 -m ai.training.corpus.editions.prepare
python3 -m ai.training.corpus.editions.fresh.prepare
sha256sum -c ai/training/corpus/editions/fresh/prepared.sha256
python3 -m ai.training.corpus.editions.fresh.audit
python3 -m unittest ai.training.corpus.editions.fresh.test_fresh
```

The four downloads use 11,581,063 bytes and the 24 prepared files use another
8,854,706 bytes under `tmp/symbols/editions/unpaired/fresh/`. Preparing the
additional editions took about 161 MiB of memory here. Python 3.12, 3.13 and
3.14 reproduced [all 24 digests](prepared.sha256). The
[synthetic tests](test_fresh.py) run without a network connection or a corpus.

The [downloader](source.py) uses the two eBible.org formats at
`https://ebible.org/Scriptures/<source>_<format>.zip` with `usfm` and `vpl`. The
134 members used in these [original archives](raw.sha256) have ZIP dates of
December 25, 2026. A repackaged archive is accepted only when
[the digest of the members](books.sha256) still agrees. We use the original
[member hashing procedure](../archive.py) on both cached and new downloads. Keep
the cached ZIPs for exact replay if the publisher changes a book.

## Which numbers agree?

[Read](source.py) the USFM book, chapter and verse markers and the separate
verse-per-line export. Both give the same ordered addresses and token sequences
for **all 62,192 raw rows**. A [second reader](audit.py) also compared the
strings before tokenization. After trimming outer whitespace and expressing USFM
`\add` spans as square brackets, every string agreed. The two exports of each
edition originate in the same project. This agreement checks extraction. It
cannot establish that other editions split a passage in the same place.

The six original editions contain 31,105 distinct addresses before screening.
`one` lacks three of these. `two` lacks 42 and adds 27, bringing the union to
31,132. Start with the 30,682 rows left after the original exclusions for
headings, empty verses and other gaps. Preserve the
[whole-book assignments](../lookup.py). The [additional checks](divisions.py)
remove 1,166 rows, counted once each in this order.

| Split | Original rows | Changed chapter | Last in book | Adjoining boundary | Shift |   Kept |
| ----- | ------------: | --------------: | -----------: | -----------------: | ----: | -----: |
| Train |        22,875 |             648 |           35 |                 28 |    40 | 22,124 |
| Dev   |         3,327 |             154 |           10 |                 10 |    12 |  3,141 |
| Test  |         4,480 |             195 |           15 |                  5 |    14 |  4,251 |
| Total |        30,682 |             997 |           60 |                 43 |    66 | 29,516 |

1. Discard the whole chapter if either new edition has a different set of verse
   numbers from the original six-edition union. This happens in 41 chapters. For
   instance, `two` has 38 numbers in Job 39 where the original union has 30. The
   same printed number can refer to a different part of the passage. No attempt
   is made to renumber or reconstruct missing text.
2. Discard the last numbered verse of each book. Some final verses include
   unmarked closing material.
3. Discard the verse immediately across either chapter boundary from a changed
   chapter within the same book.
4. Discard both addresses of each displacement alert described below.

| Split | Books represented | Chapters | `one` tokens | `two` tokens |
| ----- | ----------------: | -------: | -----------: | -----------: |
| Train |                36 |      844 |      663,533 |      658,351 |
| Dev   |                12 |      131 |       84,813 |       85,537 |
| Test  |                16 |      173 |      119,546 |      119,139 |
| Total |                64 |    1,148 |      867,892 |      863,027 |

The chapter check removes both chapters of `HAG` from training and the only
chapter of `2JN` from test. All the other books retain rows. The complete
editions remain available through [`source.load`](source.py).

### When the numbers alone miss a shift

In chapters with matching inventories, consider the original retained numbers
before the extra exclusions. For each new edition separately, compare only
against `asv`, `bsb`, `dby` and `web`. These four editions are outside the pairs
under study. Case-fold and take runs of `a` through `z`. Where the same run
occurs exactly once in the chapter in each of the two columns, record its verse
in the new edition and its verse in the other column.

- Flag an adjacent pair when two or more distinct runs point across the same
  boundary in the same direction in any one comparison. This can detect a moved
  fragment even when the rest stays put.
- Also sum the observations across all four comparisons. Look for two
  consecutive verse numbers displaced by the same nonzero amount. Each must have
  at least two observations for that displacement and more than for staying put.
  One run shared by several columns can contribute several observations.

For example, in Hebrews 13, `two` has four observations pointing from 6 to 5 and
eighteen from 7 to 6. Neither has a same-number observation. The
[audit](audit.py) independently intersected sets at every possible pair of
positions and reproduced all 41 alerts, covering 66 addresses in 32 chapters. It
also checked every retained text, original index, USFM line and paragraph
marker. [Audit counts](audit.txt) include the raw coverage of each split.

Exploratory checks of verse divisions used all eight editions and all three
splits. The corpus preparer withheld the new text and its source identities from
those choosing the writing and discovery rules. The final displacement check
never compares `one` to `two` or either to `bbe` or `ylt`. It does depend on
wording, so the resulting sample may favor some kinds of passage. A rare
repeated idea can look like a shift, and a short shift or a spelling change can
escape detection. A retained address supplies evidence of correspondence,
without guaranteeing that every word, boundary or assertion agrees.

## Read the projection

```python
from ai.training.corpus.editions.fresh.lookup import rows

record = next(rows("dev", ("two",)))
print(record.row, record.ref, record.text["two"])
```

Files are UTF-8 without headers. Each `<split>` has the following files.

- `.ids` gives tab-separated book, chapter and verse. Use `ref.follows` to
  require adjacency within a chapter.
- `.one.txt` and `.two.txt` each give one space-separated token sequence per
  retained address, preserving case and punctuation with the
  [original tokenizer](../../encyclopedia.py).
- `.original.tsv` gives the zero-based row number in the original split. The
  fresh row number is the zero-based line index in this file.
- `.lines.tsv` gives the one-based USFM book line in `one` and `two`.
  `.breaks.tsv` gives fresh row, edition, zero-based token offset, one-based
  source line and layout marker.
- `.excluded.tsv` gives book, chapter, verse and every applicable reason for
  each number outside the projection. `prior` refers to the original exclusion
  file. `extra` marks a number outside the original union.
- `.drift.tsv` gives book, chapter, verse, new edition, other verse, total
  observations for that move and total observations for staying put.
