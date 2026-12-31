# Did the same words already occur in training?

A change in commas or a different year can make a familiar continuation look
new. This check asks whether its words occurred together in order anywhere in
the [complete Wikipedia training articles](../../../corpus/articles/README.md).
It runs after prediction and cannot choose the continuation.

We use the paragraph as the unit and compare the Masses remaining after one
fixed projection. Casefold the tokenized text, split on whitespace, then keep
each token for which Python's `str.isalpha()` is true. This drops punctuation,
numbers, mixed tokens and some spellings with combining marks. A match requires
**every surviving word in order with no intervening surviving words**. For
example, `Blue , 1972 , Lake` matches `blue lake`. The extra word in
`blue mountain lake` prevents a match even if no query asks about `mountain`. A
paragraph boundary always interrupts a match.

[The scanner](scan.cpp) aligns each query on a least frequent Mass and checks
all offsets from that origin together in the same paragraph, as in
[alignment by Mass](../../../../symbols.md#alignment-by-mass). Choosing the
origin saves work. The answer is identical for any origin. We read all four
training shards in paragraph order, using a separate vocabulary conversion for
each. The first match retires a query. Every further match would have an equal
or greater paragraph number.

An absent sequence establishes a limited kind of novelty. It may combine
familiar fragments, recur in the prompt, or occur in a different corpus. This
test alone cannot establish a new Meaning or a good completion.

## Reproduce

Use the article indices linked above, Python with the same Unicode tables used
for indexing, and a C++20 compiler (`g++`). Run from the repository root after
the article study writes its query files.

```sh
python3 -m unittest ai.training.parallel.articles.words.test_scan
python3 -m ai.training.parallel.articles.words.sample
python3 -m ai.training.parallel.articles.words.run --split dev
python3 -m ai.training.parallel.articles.words.run --split test
```

[The driver](run.py) reads `tmp/symbols/parallel-articles/words/dev.keys` or
`test.keys`. Each line is a distinct normalized sequence in ascending order,
with single spaces between words. The corresponding `.hits` file holds one
integer per line in that same order. Each integer gives the earliest zero-based
paragraph number in the entire training file, or `-1` for absence. After
checking the result length and bounds, the driver checks every positive match
directly against the original training paragraphs. Rerun the scan whenever the
sequences change.

## Checks

The [small tests](test_scan.py) compare the scan with direct enumeration for
every sequence of one to four words over three spellings, plus five further
queries. The fixtures include case changes, an empty paragraph, different shard
vocabularies, a 12-word query, repeated words and an intervening word absent
from the query list.

[The full-data check](sample.py) takes three pages in each shard, at the first,
middle and last paragraph numbers. On each page it takes the first paragraph
with at least twelve surviving words. Each prefix supplies a known upper bound
on the earliest matching row.

| Prefix length | Found by the known row | First seen earlier | First seen at that row |
| ------------: | ---------------------: | -----------------: | ---------------------: |
|             2 |               12 of 12 |                  8 |                      4 |
|             5 |               12 of 12 |                  3 |                      9 |
|            12 |               12 of 12 |                  0 |                     12 |

All three common control strings occurred and both invented controls were
absent. We checked all 39 positive witnesses in the original paragraphs. This
exercise verifies the search procedure and says nothing about completion
accuracy.
