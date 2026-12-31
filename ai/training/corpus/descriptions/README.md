# Two English rows about one subject

The first paragraph of an article can state a fact that its short description
expresses in a different order. Sometimes the short row supplies words missing
from the long one. This lets us ask how much a writer could do just by moving
[Collections of Masses](../../../symbols.md#alignment-of-collections) and where
it would have to find other words.

We took the first nonempty prose paragraph and a short `description` from the
same page and revision of
[Wikimedia Enterprise's English Wikipedia release](https://huggingface.co/datasets/wikimedia/structured-wikipedia/tree/693ec78d0facb1bda16ed3356728f184cf2c4c83/enwiki/data).
These are two fields from one record. We know neither the process that produced
each short row nor how independently the two fields were written. The pairing is
given. The writer has to find any correspondence between positions.

- [Write a complete short description](../../descriptions/write/plan.md)
- [Place the short words when all are supplied](../../descriptions/order/plan.md)
- [Use a changed word to find another alignment](../../descriptions/meaning/plan.md)
- [Expand in the other direction](../../descriptions/expand/plan.md)
- [Check exact answers, changes and alternatives](../../descriptions/checks/plan.md)

## Can a Collection move?

On development page 100, counting from zero, the article about the
[16th Pennsylvania Cavalry Regiment](https://en.wikipedia.org/w/index.php?oldid=1272103204)
says “cavalry regiment that served in the Union Army”. Its short row is **Union
Army cavalry regiment**. Two Collections exchange order. The intervening words
disappear. There is no way to delete words alone and recover this particular
four-word answer.

```python
from ai.training.corpus.descriptions.lookup import Descriptions, Introductions
from ai.training.corpus.descriptions.pieces import cover, ordered

with Introductions("dev") as prose, Descriptions("dev") as short:
    paragraph = prose.text(100).casefold().split()
    description = short.text(100).casefold().split()
    print(cover(paragraph, description))
    print(ordered(paragraph, description))
```

The [minimum-piece comparison](bounds.md) returns intervals `[16, 18)` and
`[10, 12)` in that order, and `None` when preserving the original order. It uses
the answer to identify possible sources. Producing that answer without seeing it
is the separate writing experiment.

## What is supplied

Use the [file guide](files.md) and [independent readers](lookup.py) to give the
writer just one row, or both when training. Every page retains its earlier
[split and ordinal](../links/README.md), even when a field is empty. We do not
move a page between splits. A shared nonempty entity ID across two splits causes
both rows of the less protected occurrence to be blanked. Test has priority over
development, then training. No title field, link, entity ID, identifier or
status need enter the writer. A missing ID leaves possible duplication
undetected. Disjoint pages can use exactly the same description.

The first paragraph can contain signs of mathematical markup. It stays
byte-identical to the corresponding row in the prose experiment, except for any
withheld entity. The description required another check.

## A copying problem in the raw fields

A first development pass showed that **448 descriptions accounted for 228,274 of
556,102 description tokens**. These rows included long runs of stylesheet text
starting with `.mw-parser-output`. A writer repeatedly completing CSS could
score well on the next position with little evidence about English. We changed
preparation before writing and scoring the full study.

The [style screen](clean.py) works on a single description, with no article or
other description to guide it. It removes a block starting at the tokenized
marker and ending at the final closing brace. It requires balanced braces in
that block, a colon, and text remaining at exactly one end. It blanks doubtful
cases. The same screen blanks indications of markup elsewhere, including
unbalanced square brackets, braces, angle brackets, vertical bars, backslashes,
equal signs and signs of embedded styles. There is no maximum length. A genuine
chemical description with an equality sign was lost in development. This is a
cost of the screen.

Of the 448 affected development rows, 442 retained an opening and four kept text
following a stylesheet. The remaining two were uncertain. The screen also
blanked three other descriptions. The [independent audit](audit.py) checks both
edges, each retained token and the removed material. The raw description files
are reserved for these checks. All writing experiments use the `.clean.txt`
stream.

## Coverage

| Article or token count                                |      Training | Development |
| ----------------------------------------------------- | ------------: | ----------: |
| Original pages                                        |     7,024,915 |      71,624 |
| Withheld for a shared entity                          |            12 |           0 |
| Description absent in the release, excluding withheld |       760,402 |       7,770 |
| Description blanked by the screen                     |           558 |           5 |
| Description repaired and retained                     |        43,122 |         446 |
| Nonempty descriptions including repairs               |     6,263,943 |      63,849 |
| Paragraph only                                        |       760,239 |       7,770 |
| Description only                                      |           895 |          16 |
| Neither, including withheld                           |           733 |           5 |
| **Complete pairs**                                    | **6,263,048** |  **63,833** |
| All available first paragraph tokens                  |   366,306,373 |   3,747,826 |
| All available description tokens                      |    32,327,175 |     330,214 |

The [entity comparison](results/overlap.json) reads metadata alone. Six training
articles share IDs with development, six with test, and none of the development
IDs occur in test. Within training, 135 instances repeat a known identifier.
Missing IDs number 57,958, 590 and 568 for training, development and test
respectively. We checked all style removals. The training material alone
contains 40 distinct stripped blocks. The screen kept one training description
longer than 32 tokens. Its 56 tokens include non-Latin text.

On complete pairs the median length is 43 tokens for a paragraph and five for a
description, both in training and in development. Among the paragraphs, 3,283 in
training and 23 in development contain `displaystyle`. None contains
`mw-parser-output`. Neither marker appears in the paired descriptions after the
screen. These checks can miss other markup or other languages.

## Limits of copying

We folded case, kept punctuation and counted only complete pairs. Each row in
this table is **additional** to the preceding ones.

| Least change that can give the exact description |  Training | Development |
| ------------------------------------------------ | --------: | ----------: |
| Use the entire paragraph                         |        76 |           1 |
| Copy one shorter consecutive run                 | 1,006,051 |      10,188 |
| Delete words while keeping order                 | 1,091,280 |      11,205 |
| Also change order                                | 1,008,216 |      10,169 |
| Also reuse one or more positions                 |     7,047 |          63 |
| Bring in one or more absent tokens               | 3,150,378 |      32,207 |

Keeping the original order permits **33.52%** of development answers. Moving
spans and permitting reuse raises the limit to **49.54%**. Of the 31,626 answers
now possible, the [shortest partitions](bounds.md) take one span for 10,189, two
for 8,763, three for 6,534 and more for 6,140. Of the 32,207 impossible answers,
30,046 lack at least one purely alphabetic token. In 16,812 pairs the very first
token of the description is missing from the paragraph.

Can other articles supply the words? Repetition is considerable. Of the
6,263,048 training pairs, 367,975 share one description. The ten most frequent
descriptions account for 723,809 pairs. There are 2,369,391 distinct
descriptions, of which 2,075,419 occur once. In development, **42,607 of
63,833** descriptions already occur among training pairs. Only 53 of the
paragraphs do, and 35 repeat the whole pair. A recurrent answer can be
appropriate to many subjects. A high overall match rate therefore need not show
that the writer can construct a new answer. See the
[training](results/train.quality.json) and
[development](results/dev.quality.json) counts.

## Reproduce

Run from the repository root after
[preparing the article files](../links/README.md) and
[the original ID files](../README.md). We used Python 3.13.15 and DuckDB 1.4.4.
The Parquet sources are the same 86 files as the article study. The commands
below use one thread for each scan.

```bash
uv run --no-project --python 3.13.15 --with duckdb==1.4.4 python -m unittest ai/training/corpus/descriptions/test_*.py
uv run --no-project --python 3.13.15 --with duckdb==1.4.4 python -m ai.training.corpus.descriptions.entities test
description_python=$(uv python find 3.13.15)
for split in dev train test
do
  uv run --no-project --python 3.13.15 --with duckdb==1.4.4 python -m ai.training.corpus.descriptions.build "$split"
  "$description_python" -m ai.training.corpus.descriptions.clean "$split"
  if [ "$split" != test ]
  then
    "$description_python" -m ai.training.corpus.descriptions.entities "$split"
  fi
  "$description_python" -m ai.training.corpus.descriptions.audit "$split"
  uv run --no-project --python 3.13.15 --with duckdb==1.4.4 python -m ai.training.corpus.descriptions.verify "$split"
done
"$description_python" -m ai.training.corpus.descriptions.entities overlap
for split in dev train test
do
  "$description_python" -m ai.training.corpus.descriptions.quality "$split"
done
sha256sum --check ai/training/corpus/descriptions/prepared.sha256
```

For a new blind experiment use only `dev` and `train` in both loops until the
procedures are fixed. The first `entities test` step projects metadata alone. It
reads no test description or paragraph. [Preparation](build.py) also checks this
metadata before releasing the other two splits. [Verification](verify.py) joins
original page, revision and physical source row, independently tokenizes the
field and retrieves every first paragraph by its original row offset.

When one writer must finish before the other row is opened, the
[paragraph-only projection](prose.py) can issue the input for that first round.
After `entities test` and after fixing the decisions, run

```bash
"$description_python" -m ai.training.corpus.descriptions.prose test
```

This step reads the prepared paragraph stream and metadata only. It retains the
checks on page order, revision, entity and all paragraph bytes. Save the first
writer's replies before running the ordinary test preparation. Repeating the
paragraph-only command after full preparation checks that the published
paragraphs and offsets agree byte for byte. The
[original source checksums](before.sha256) and
[separate paragraph helper checksums](prose.sha256) identify the versions.

The prose and descriptions adapt text by English Wikipedia contributors, via
Wikimedia Enterprise, 13 May 2026,
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). We selected
fields, normalized whitespace and apostrophes, split punctuation and removed
style material. Use each page's title, URL and exact revision from
[the provenance table](../links/README.md#reading-the-data) when providing
examples. See
[the attribution guidance](https://huggingface.co/datasets/wikimedia/structured-wikipedia/blob/main/README.md#attribution-information).
