# Reproduce the article studies

Run from the repository root with Python 3.12 or later. Prepare the
[November 2023 articles](../corpus/articles/README.md) including their compact
lookup. Only the optional overlap check for the first study needs the four
position indices. The other commands use standard Python and the tokenized
article files. The [reference panel](reference/README.md) lists source checksums
and the optional extraction command for the original API data.

We regenerated the first study in a separate directory with
`PYTHONHASHSEED=19477`. With its verified tables available, we rebuilt the
two-clause and state extensions in another directory with
`PYTHONHASHSEED=521344`. Every listed table and prediction matched byte for
byte. The [career study](career/README.md) reports its own replay.

## First experiment

The 30 development prompts and the test names are already present. Keep the
answer record separate. The table-building commands each read the 3.56 billion
training tokens once. The second command below took about three minutes in the
original run. The first hash list includes the pre-scoring protocol, programs,
names and two resulting observations.

```sh
python3 -m unittest ai.training.paragraph_facts.test_paragraphs ai.training.paragraph_facts.reference.test_prepare
python3 -m ai.training.paragraph_facts.learn --stride 1 --build
python3 -m ai.training.paragraph_facts.placements --stride 1
sha256sum --quiet -c ai/training/paragraph_facts/before.sha256
for panel in dev title known full
do
    python3 -m ai.training.paragraph_facts.run --panel "$panel"
done
sha256sum --quiet -c ai/training/paragraph_facts/outputs.sha256
```

The two development passes with `--stride 8` take every page whose numeric ID is
divisible by eight and omit the same subject spellings. For the scored run the
stride is one. The [saved digests](outputs.sha256) identify unscored JSON
records in `tmp/symbols/paragraph_facts/`. Each record keeps the supplied ID,
matching and displaced page IDs, request, selected roles, decimal witnesses, and
each candidate's original text and coordinates. The source lookup numbers both
paragraphs and tokens from zero.

```sh
mkdir -p tmp/symbols/paragraph_facts/reference
cp ai/training/paragraph_facts/reference/answers.tsv tmp/symbols/paragraph_facts/reference/answers.tsv
for panel in dev title known full
do
    python3 -m ai.training.paragraph_facts.score --panel "$panel"
done
python3 -m ai.training.paragraph_facts.audit --trace
python3 -m ai.training.paragraph_facts.challenge
python3 -m ai.training.paragraph_facts.readers
```

In the score output, gains and losses always compare the full method `both`
against the named row. The [audit](audit.py) recomputes each selected name for
the main rule, lead, event word and number comparison. Its trace prints every
change in correctness from adding the decimal observation to the word. To
inspect a particular query and its source positions, run the following.

```sh
python3 -m ai.training.paragraph_facts.run --title 'Max Born' \
    'Max Born was born in the city of' 'The place of death of Max Born was'
```

The [reader command](readers.py) regenerates the masked displays and checks
their digests against the saved judgments. We used `--prepare` once to assign
each item to two different agents. They received the rubric and only their own
packet. We used `--gather` with their files present to create the rating table.
Repeat the optional full-corpus check with the position indices available.

```sh
python3 -m ai.training.paragraph_facts.overlap
```

## Independent register

[Make the player panel](baseball/README.md) before the second and third studies.
The commands below assume the full article lookup, first study tables and
`tmp/symbols/paragraph_facts/baseball/people.tsv`. The first two new scans and a
shorter verification pass read the article text. The largest new intermediate,
`pairs.tsv`, contains about 160 MiB. Case, ordering and page counts matter to
the digests.

```sh
python3 -m unittest ai.training.paragraph_facts.baseball.test_prepare ai.training.paragraph_facts.transfer.test_transfer
python3 -m ai.training.paragraph_facts.baseball.prepare
python3 -m ai.training.paragraph_facts.transfer.discover
python3 -m ai.training.paragraph_facts.transfer.pairs
python3 -m ai.training.paragraph_facts.transfer.clauses
python3 -m ai.training.paragraph_facts.transfer.returning prompt
python3 -m ai.training.paragraph_facts.transfer.returning clause
python3 -m ai.training.paragraph_facts.transfer.generate --panel title
python3 -m ai.training.paragraph_facts.transfer.evaluate --panel title
sha256sum --quiet -c ai/training/paragraph_facts/transfer/before.sha256
python3 -m ai.training.paragraph_facts.transfer.generate --panel baseball
sha256sum --quiet -c ai/training/paragraph_facts/transfer/outputs.sha256
python3 -m ai.training.paragraph_facts.transfer.evaluate --panel baseball
python3 -m ai.training.paragraph_facts.transfer.audit
python3 -m ai.training.paragraph_facts.transfer.read
python3 -m ai.training.paragraph_facts.transfer.overlap
python3 -m ai.training.paragraph_facts.transfer.generate --title 'Red Badgro'
```

Here the `title` panel is development. The `baseball` panel alone measures new
performance of the two-clause continuation. `four_up` and `four_down` report the
gains and losses of `clause_next_expand` against the corresponding row. The
second [reading](transfer/read.py) uses new packets and judgments with the same
preparation and replay procedure. The last overlap check scans all paragraphs
directly. See the
[separate instructions for the two career years](career/README.md).

To expand each place Collection by a second name, follow the
[additional cohort and next-name study](regions/README.md). This keeps the
previous city decisions. Its scoring key uses new state fields.

After both sets of predictions are present, run
`python3 -m ai.training.paragraph_facts.joint` to count how often the same
player received correct answers to the six-field and two game-year requests.
This check rejects mismatches in player identifiers or article numbers.
