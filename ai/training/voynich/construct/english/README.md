# Does the same grammar finish English lines?

**Almost never.** Given the first five words, the
[continuation engine](../../../continuation/README.md) finished one of 3,348
Voynich lines and two to four of 3,348 lines in each of five English samples.
Every success supplied just one word. At the level of individual signs, with or
without spaces, there were no exact endings in either text. Poor continuation
alone tells us little about whether the manuscript records language.

The [rule discovery test](constraints.md) asks a different question. Can the
system discover a choice like `a/an` and apply it to words it has never seen?

## Matching the texts

We pooled the three prepared [Brown corpus](../../../corpus/README.md)
partitions, kept alphabetic tokens, folded case and dropped empty sentences.
This removes numbers, punctuation and whole tokens containing hyphens or
apostrophes. We assigned the 500 documents once each to five sets of 100 folios
in manuscript order, sorting by the SHA-256 of `assign/` followed by the file
ID. Each excerpt starts at a sentence boundary selected by the hash of the file
ID modulo the number of starts with enough words remaining. The document
inherits its folio's [held group](../data.py).

Each sample contains **35,069 words**. The main comparison cuts the words of
each excerpt into the exact row lengths of its folio, matching all 4,130 rows
and every training and test size. These cuts can put the end of one sentence
next to the beginning of another inside a row. A second comparison keeps the
sentence divisions of the same words in the same order. Matching the word count
shortens the last sentence of 91–96 excerpts per sample. The
[source table](results/sources.tsv) gives zero-based offsets among nonempty
filtered sentences.

## What does the position matrix admit?

M requires a training witness for each pair of positions at the given distance,
including both boundaries. The extra check requires every consecutive triple as
well. Each entry sums the five held groups of one sample. Ranges show variation
across samples.

| Test                          | Voynich | Matched English | Sentence rows |
| ----------------------------- | ------: | --------------: | ------------: |
| New spelling types            |   5,204 |     4,643–4,852 |          same |
| New spellings admitted by M   |  91.72% |    89.75–90.48% |          same |
| Also passing triples          |  83.13% |    77.22–78.77% |          same |
| Rows of at least three words  |   4,045 |           4,045 |   1,880–2,194 |
| Whole rows admitted by word M |       2 |            4–10 |           0–5 |
| By sign M with spaces         |  82.13% |    73.42–76.00% |  55.27–65.36% |
| Also passing triples          |  73.25% |    58.86–62.79% |  38.19–48.13% |
| By sign M without spaces      |  85.27% |    76.98–79.01% |  59.10–69.74% |
| Also passing triples          |  76.34% |    57.45–62.00% |  36.97–47.45% |

The [inventory](results/inventory.tsv) counts new spellings once per held group
and adjacent pairs by occurrence. The [word checks](results/funnel.tsv) count
distinct rows absent from training. Of 4,045 matched rows, 902–1,003 used only
familiar words, against 1,160 in Voynich. Only 29–39 had every adjacent pair in
training, against 12. No word matrix admitted any new row of eight words or
more, even with the original English sentence boundaries.

The [sign checks](results/stream.tsv) count occurrences. Reverse the order of
the interior words, keeping the first and last fixed. With spaces and triples,
the number admitted in recorded order minus the number admitted after reversal
was −10 to +18 for matched English and +42 for Voynich. Reverse the interior
letters of each word instead and only 22–39 altered English rows passed, against
three in Voynich. Each comparison excludes unchanged rows. Much of what the test
recognizes concerns spelling.

With sentence divisions there were 0–1
[exact word endings](results/stream-tail.tsv) in 1,719–1,895 trials. Sentence
length and the number of boundaries change together. The primary match also
leaves differences in genre, vocabulary, spelling length and alphabet size.
English used 26 letters and the transcription used 95 distinct EVA units
excluding spaces.

## Reproduction

Prepare [Brown](../../../corpus/README.md) and [ZL3b](../../README.md) first.
Run from the repository root.

```sh
grep 'tmp/symbols/brown/' ai/training/corpus/prepared.sha256 | sha256sum --check
python3 -m unittest ai.training.voynich.construct.english.test_samples
python3 -m ai.training.voynich.construct.english.measure --jobs 8
```

[Sampling](samples.py) and [measurement](measure.py) use the standard library.
Sample −1 reruns the primary split reading of the manuscript. Samples 0–4 use
the same [line tests](../stream.py), [word checks](../profile.py) and
[spelling acceptance test](../capacity.py).
