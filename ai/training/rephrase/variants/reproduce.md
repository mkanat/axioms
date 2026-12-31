# Reproduce the variant checks

Run in the repository root on Python 3.12 or later with `REPHRASE_TRAIN` unset.
The runs here used 3.14 and the standard library. Use the
[original inventory](../reproduce.md) and its
[December 2026 Tatoeba snapshot](../../corpus/tatoeba.md). The checks here use
the nonempty exchange file only. The reading panels also need
[PG-19, Brown and Books](../../corpus/README.md).

```sh
python3 -m unittest ai.training.rephrase.variants.test_variants
python3 -m ai.training.corpus.tatoeba
python3 -m ai.training.rephrase.exchanges
python3 -m ai.training.corpus.prepare
uv run --no-project --with duckdb==1.4.4 python -m ai.training.corpus.pg19
```

Next rebuild the five smaller inventories and make the choices. On our run
`collect` took about four minutes and 1.1 GiB peak RAM. The extra files under
`tmp/symbols/rephrase/variants` require about 80 MiB. The command with word
arguments prints winners for the full inventory, followed by evidence for the
leading alternatives by original coverage. The last command in this block writes
one edit or abstention per rule per English training row.

```sh
python3 -m ai.training.rephrase.variants.collect
python3 -m ai.training.rephrase.variants.variants permitted these tallest
python3 -m ai.training.rephrase.variants.variants
```

Try an input before any link check. The middle answer in each set of three holds
the original position fixed and changes how the word is chosen.

```sh
python3 -m ai.training.rephrase.variants.placement try 'Those are the tallest buildings on the street.'
```

For each partition, including `-1` for the full inventory, `evidence` lists both
words, shared frame count, sum of occurrence counts, and rows containing both.
In `choices`, each input word is followed by the six winning words with integer
ranks ordered by exact scores, and counts of wins under rotations. `open.tsv`
uses zero-based positions followed by the proposed replacement. We also replayed
the final six rules independently using an index by pairs of initial three
letters, checking all winning words, rotation counts and 9,813,780 open
decisions. With the six evidence tables held fixed, Python 3.12 reproduced all
58 choice, open edit, display and key files byte for byte.

The following steps check links, generate blind displays and verify the recorded
grades. Run in this order to omit earlier displays from later source selection.
Comparison within the link panel uses only the material written before scoring.

```sh
python3 -m ai.training.rephrase.variants.check
for panel in original dev brown
do
    python3 -m ai.training.rephrase.variants.panel render "$panel"
    python3 -m ai.training.rephrase.variants.panel report "$panel"
done
python3 -m ai.training.rephrase.variants.panel persist
python3 -m ai.training.rephrase.variants.placement render
python3 -m ai.training.rephrase.variants.placement report
sha256sum --check ai/training/rephrase/variants/results.sha256
```

The `review`, `dev`, `brown` and `placement` directories each hold `readN.tsv`
files. A reader saw one such file and the [grading guide](../reading.md). We
used two new AI agents per file with no conversation history. They used the same
model family. The leftmost column is the first twelve hexadecimal digits of
SHA-256 of the two texts joined by one tab. `key.tsv` ties them back to the
source and method. Each grade file contains the display digest and the two
integer judgments. The original grades are in [grades.tsv](grades.tsv), the
repetitions in [dev.tsv](dev.tsv) and [brown.tsv](brown.tsv), and the final open
reading in [placement.tsv](placement.tsv). Readers can reasonably disagree on
these examples. The saved grades make the reported counts reproducible.
