# Which dictionary claims have literal source text?

The [English index](../README.md) preserves which links Wiktextract attributes
to a particular sense without a separate source marker. This independent check
asks whether the _same ordered spellings_ appear under the same relation
directly in the archived markup. A match provides evidence for that relation on
the page. It cannot guarantee interchangeability in a new context or even that
the extractor chose the right sense.

## What survives a direct check

The [pair counts](counts.txt) compare spelling pairs in the same direction with
the same case. For the last row we test whether the extractor included the
near-synonym in its broader synonym category.

| Literal marker in source | Distinct pairs | Also reported on a sense |
| ------------------------ | -------------: | -----------------------: |
| Synonym                  |        105,471 |                  105,388 |
| Antonym                  |         14,066 |                   14,048 |
| Near-synonym             |          4,255 |                    4,237 |

In the reverse direction these strict markers support **105,388 of 165,140**
reported synonym pairs and **14,048 of 15,599** reported antonym pairs. 4,237
reported synonyms have an explicit near-synonym marker. These categories can
overlap. Unchecked pairs can occur in different kinds of markup.

Of 85 reported pairs with both main labels, **50** have both explicitly in
source. Of 23 pairs reported with both on a single sense, **six** have both on
one source definition. All six agree with the extraction about the conflict.
This rules out a blanket explanation of the ambiguous pairs by extraction
errors. A single dictionary definition can group different nuances together.

Of 98,053 records classed as usage examples, [76,982](uses.txt) match our narrow
source check for identical spelling and sentence text and 76,570 also match the
marked character positions. For the 412 mismatches one should check the original
emphasis before relying on the reported span. A direct template is evidence that
someone supplied a usage example. It cannot establish who wrote it or where else
it has appeared.

A [second XML traversal](replay.py) read back
[all 128,491 fields on 54,411 pages](positions.txt) by page, revision, line and
argument. One reason a real editor link can go missing is the
[extractor's argument range](https://github.com/tatuylonen/wiktextract/blob/19f9a30/src/wiktextract/extractor/en/page.py#L732-L763).
Restrict the comparison to templates with no named parameters. It recovers
95,099 of 95,161 distinct synonym pairs at arguments 2 through 19 and none of
the 12 at argument 20 or later. For near-synonyms the counts are 4,060 of 4,063
and zero of 15. No ordered pair in that check appears in both ranges for the
same label. Missing links can therefore depend on where an editor put a word.

## How the check works

The [source scan](scan.py) sees only English Wiktionary contributors'
[1 October 2026 dump](https://dumps.wikimedia.org/enwiktionary/20261001/). See
also the
[archive mirror](https://dumps.wikimedia.your.org/enwiktionary/20261001/). It
uses the main namespace and takes a complete numbered list item under
`==English==` followed at the same indentation depth by an explicit
[synonym](https://en.wiktionary.org/wiki/Template:synonyms) or
[antonym](https://en.wiktionary.org/wiki/Template:antonyms) marker on its own
line. We take the most recent definition and reset on other section headings.
The exact template arguments apply to that occurrence, and one definition can
have several.

The spelling is a plain positional field after the language code `en`, trimmed
at its ends. We reject template lines containing nested templates or bracketed
links and lines touched by comments, references or several verbatim regions. We
omit blank arguments, separators, fields with `=`, cross-references like
`Thesaurus:`, fragments and inline modifiers. Keep `syn` and `synonyms` apart
from the five near-synonym markers that
[the English extractor groups with them](https://github.com/tatuylonen/wiktextract/blob/19f9a30/src/wiktextract/extractor/en/page.py#L732-L763).
For antonyms take `ant` and `antonyms`. This deliberately narrow search can miss
links on a valid page. It does not identify a human author or expand templates.

[Comparison](check.py) excludes empty and identical targets, preserves direction
and case, and counts each distinct pair once per label. The ordered spelling
pairs are checked both ways. A conflict on one definition means both labels on
one source line's definition or both under the same `(entry, sense)` in the
extraction. The comparison never assumes a bijection between those two units.

## Reading the supporting records

`direct.tsv` has one row per matched field, tab separated with no header. The
fields are `head target kind page revision definition line argument template`.
Definition and template lines count from **one** inside the revision text.
`argument` is the pipe-separated field number starting at zero for the template
name and one for the language. The full argument position includes named fields.
`kind` can be `synonyms`, `antonyms` or `near`.

```python
from ai.training.corpus.entries.markup.scan import read

for x in read():
    if x.head == "cat":
        print(x.kind, x.target, x.definition, x.line)
        print(f"https://en.wiktionary.org/w/index.php?oldid={x.revision}")
```

The [usage check](uses.py) separately looks for examples explicitly given in an
English `ux`, `uxi` or `usex` template. Require a single bare text argument with
exactly one bold span and no nested markup. Match the page title and the text
with those bold markers removed, including case and whitespace. Compare the
character offsets independently. `uses.tsv` is a headerless tab-separated file
with `entry sense ordinal page revision line start stop exact`. Its first three
fields are the example's database key. The last column tests equality to the
single half-open range in the source. A repeated sentence can match more than
one database key or page position. This check leaves the assignment to numbered
senses open.

## Reproduce

The [parent preparation](../README.md#reproduce) supplies the reference tables.
The extra
[XML archive](https://dumps.wikimedia.org/enwiktionary/20261001/enwiktionary-20261001-pages-articles.xml.bz2)
is 1,647,823,823 bytes. Allow 2 GiB more space. It matched the published
[dump status](https://dumps.wikimedia.org/enwiktionary/20261001/dumpstatus.json)
size and SHA-1. We verify the locally pinned SHA-256 before parsing. Archives
rotate. Retain the matching file in ignored `tmp/symbols/entries/` for replay.
The same [license and attribution notes](../README.md#inventory-and-source)
apply. No original text is committed here.

```sh
python3 -m unittest ai.training.corpus.entries.markup.test_markup
python3 -m ai.training.corpus.entries.markup.scan
python3 -m ai.training.corpus.entries.markup.uses | diff - ai/training/corpus/entries/markup/uses.txt
sha256sum --quiet -c ai/training/corpus/entries/markup/prepared.sha256
python3 -m ai.training.corpus.entries.markup.check | diff - ai/training/corpus/entries/markup/counts.txt
python3 -m ai.training.corpus.entries.markup.replay | diff - ai/training/corpus/entries/markup/positions.txt
```
