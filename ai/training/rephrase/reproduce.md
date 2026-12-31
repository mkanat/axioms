# Reproduce the rephrasing experiments

Use Python 3.12 or later and the repository root. The small checks need no
download. For the corpus experiments, use
[the English Tatoeba instructions](../corpus/tatoeba.md). The 26 December 2026
export is pinned by hash. Tatoeba replaces the files weekly. A later export will
give different results, including different texts for blind review.

## Discover exchanges and try your own sentences

```sh
python3 -m unittest ai.training.rephrase.test_rephrase
python3 -m ai.training.corpus.tatoeba
python3 -m ai.training.rephrase.exchanges
python3 -m ai.training.rephrase.optional
python3 -m ai.training.rephrase.positions
python3 -m ai.training.rephrase.suggest 'The sun disappeared behind a cloud.' 'I think Tom remembers.'
python3 -m ai.training.rephrase.compose --text 'They told everybody they were tired.'
```

The first and last English corpus examples are from
[CK](https://tatoeba.org/en/sentences/show/275051) and
[CH](https://tatoeba.org/en/sentences/show/7445294) on Tatoeba,
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/). `suggest`
prints both primary decisions including those below cutoff. `compose` prints the
broader optional rule and both possible second changes. Use
`python3 -m ai.training.rephrase.run 'I think Tom remembers.'` to see the other
one-step controls.

## Rebuild the panels

The complete run here used Python 3.14. Allow about 1 GiB for additional files
under `tmp/symbols/rephrase` and 2 GiB of RAM when running sequentially.
`study`, `compose` and `transfer` generate all proposals from text alone. Their
output rows follow the original corpus order. Each field describes the starting
position, number of tokens removed, two support counts and the proposed
replacement. A dash indicates abstention. `transfer` stores actual full-row
exchange evidence and the sum on other beginnings for a spelling transfer.

```sh
python3 -m ai.training.rephrase.families
for part in dev test
do
  python3 -m ai.training.rephrase.study "$part"
  python3 -m ai.training.rephrase.compose --panel "$part"
  python3 -m ai.training.rephrase.transfer "$part"
done
python3 -m ai.training.rephrase.partition prepare
python3 -m ai.training.rephrase.partition discover
python3 -m ai.training.rephrase.partition test
python3 -m ai.training.rephrase.review test
```

We inspected development scores before settling on the [plan](plan.md). The
combined rule matched 15,304/20,765 direct and 2,027/13,778 indirect development
sources. The free nonempty exchange matched 4,071/7,351 and 1,836/10,170,
compared with 3,468 and 1,711 under the shared neighbor requirement. This
motivated the choice of the primary exchange. The conditional spelling,
capitalization, count and co-use controls, including unsuccessful ones, are in
the same output files.

We recorded hashes of the test proposals before scoring them against links. A
separate check using exact fractions replayed the winning free and combined
edits on all 203,203 rows for all three training selections with no differences.

## Check links, ratings and prose

```sh
for part in dev test
do
  python3 -m ai.training.rephrase.score "$part"
  python3 -m ai.training.rephrase.summary "$part"
  python3 -m ai.training.rephrase.audit "$part"
done
for training in no_ck matched
do
  REPHRASE_TRAIN="$training" python3 -m ai.training.rephrase.summary test
done
python3 -m ai.training.rephrase.breadth
python3 -m ai.training.rephrase.review report
python3 -m ai.training.corpus.prepare
python3 -m ai.training.rephrase.prose render
python3 -m ai.training.rephrase.prose report
sha256sum --check ai/training/rephrase/results.sha256
```

`score` prints hits divided by **attempts** under each column and the full
number of eligible sources in the header. The report uses the full number. `D`
marks direct links and `I` the disjoint indirect link set. The same source may
have both kinds of links. `summary` counts paired gains, losses and double
changes. `audit` checks the training positions for exact outputs. `breadth`
checks training overlap, distinct changes and known ownership.

The generated `test-review` and `prose` directories contain the anonymous
displays and a separate key. Two readers saw each batch, with order determined
by a digest of the original words and proposed words. For the main readings, we
separated different answers to one source into different batches. Agent
judgments used the [same rubric](reading.md). [Utterance grades](ratings.tsv)
and [prose grades](prose.tsv) contain the display key and both ratings. The
reports verify the display digests against the saved grades. A new independent
reading may reasonably yield different judgments.
