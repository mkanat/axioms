# First paragraphs and short descriptions

Each article supplies a pair of English texts. One is the first nonempty
paragraph of prose in the [article release](../links/README.md). The other is
the release's separate `description` field. Both are observed forms. An article
can admit many accurate descriptions, and the supplied one can itself be
misleading. The pair gives a way to study
[alignments between Collections](../../../symbols.md#alignment-of-collections)
when a shorter row changes the wording, positions or amount of detail.

## Input to a writer

All paths below are relative to `tmp/symbols/descriptions/`. For a split named
`dev`, each of the following two files gives one line per article. The
zero-based page ordinal is the line number from zero in each file, exactly the
order of `links/dev.pages` and `structured/dev.ids`.

| File            | Text                                                           |
| --------------- | -------------------------------------------------------------- |
| `dev.first.txt` | Full first paragraph, blank if unavailable                     |
| `dev.clean.txt` | Short description after the style screen, blank if unavailable |

The same layout applies to `train` and `test`. Files are UTF-8 without a header.
Each line ends with LF. Tokens are separated by one space, with case retained
and punctuation separate as in [the other prose](../encyclopedia.py). The
`description` field differs from both the article title and the `abstract`. We
apply the same tokenization to that field. The prepared first paragraph comes
directly from the prose stream, unchanged.

Use the `.clean.txt` file for **all writing and scoring experiments**. The
`dev.txt` file before removing embedded styles is for extraction checks only.
For example, in development, 448 rows with stylesheet text contained 41% of all
description tokens. The cleaned file keeps the article order unchanged. This
[screen](clean.py) uses signs of markup. It does not limit the number of words
or check the answer against the first paragraph.

A writer given the paragraph can read the paragraph file independently. For
writing the other way around, read only the descriptions. When both texts are
allowed during training, pairing means the texts came from one article record.
No match between individual words or clauses is supplied. Do not filter ordinals
by what is present in the hidden file before issuing responses. An experiment
can score just the complete pairs afterwards and count missing observations
separately.

```python
from ai.training.corpus.descriptions.lookup import Descriptions, Introductions

with Introductions("dev") as prompts:
    for ordinal in range(len(prompts)):
        words = prompts.text(ordinal).split()

with Descriptions("train") as short, Introductions("train") as long:
    pairs = ((long.text(i), short.text(i)) for i in range(len(short)))
    first = next(pairs)
```

The [reader](lookup.py) needs only its own text and corresponding `.idx` file,
for example `dev.first.idx` for first paragraphs. Offsets are unsigned
little-endian 64-bit byte positions. Each points at the start of one line, with
an extra final offset at the exclusive end of the file. An empty line occupies a
single byte.

## Audit fields

The files ending in `.clean.meta` contain page ID, revision ID, the entity
identifier from `main_entity.identifier` or `-`, and status. These are
tab-separated fields in the same order. Status applies to the description.

- `present` means at least one token and no changes by the style screen.
- `cleaned` means at least one token retained after stripping style text.
- `removed` means the description was blanked because of uncertain markup.
- `null` means there was no value.
- `empty` means there was a value and no tokens.
- `held` means that this entity also appeared in a more protected split. Both
  the first paragraph and the description are blanked for this ordinal. Test has
  priority over development, then training. The protection includes entities
  with missing descriptions. Two missing entity identifiers supply no evidence
  of identity.

The matching `.entities` file has the first three fields only. It can be
prepared for test before either text is available. Raw extraction files ending
in `.meta` without `.clean` assign `present` to all nonblank rows, including
those later changed by the screen.

An article without a first paragraph can still have a description. Identity
checks and status are for auditing. Keep them out of experiments that learn from
unlabelled text. The same applies to titles, URLs and link evidence in other
files. Each split's `.json` file gives extraction counts. The
[quality check](quality.py) compares **complete pairs** after case-folding. For
test it compares separately with development and training. For development it
can see only training.
