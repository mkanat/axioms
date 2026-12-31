# Repeating the opening Collection experiment

Run from the repository root using Python 3.12 or later, GNU C++20 and a
little-endian machine with four-byte unsigned integers. The recorded case-folded
indices came from Python 3.14. See the
[corpus instructions](../corpus/README.md) for download sizes, checksums and
sources. The [small tests](test_recurrence.py) can run without the corpus.

```sh
python3 -m unittest ai.training.recurrence.test_recurrence
```

## Train and write

These commands suffice for the demonstration. Omit the first two if the 2023
introductions and index are available. All large files stay in `tmp/symbols/`.
The two main tables beside the original index occupy about 500 MiB. The two
writers load their tables in sequence.

```sh
uv run --no-project --with duckdb==1.4.4 python -m ai.training.corpus.encyclopedia
python3 -m ai.training.completion.build_large encyclopedia
python3 -m ai.training.recurrence.survey
python3 -m ai.training.recurrence.align
python3 -m ai.training.recurrence.demo \
    --prompt 'Kofçaz is a town in Kırklareli Province in the Marmara region of Turkey. It is' \
    --prompt 'Tulva Nest is a town in Kırklareli Province in the Marmara region of Turkey. It is'
```

- [Survey](survey.cpp) records the first occurrence of each alphabetic Mass in a
  row and each later occurrence of that Mass. The first-position column caps the
  position at 16. Bands split exposure at 10, 1,000 and 100,000 occurrences. The
  width columns measure how many subsequent positions also agree, including the
  initial match, counting up to six and stopping before the two spans overlap.
  The distance columns group signed separations by the greatest listed lower
  bound up to 64.
- [Align](align.cpp) writes `recurrence/encyclopedia/frames` and `sites` from
  training only. The first is an ASCII list of five token IDs, first site
  number, population and returns per frame. Sites are native unsigned quadruples
  (training row, cut, opening width, offset of first return). Offset six records
  no return in the requested interval.
- [Your own prompts](demo.py) use the [same writing code](write.cpp) as the
  scored openings. Word IDs come from the
  [shared index](../completion/index.py). Unknown spellings are assigned fresh
  IDs, independently per split. These are equality labels. The writer sees no
  counts from the new text.

## Score all cuts

Prepare the [full articles](../corpus/articles/README.md#reproduce), their
indices and the [passage overlap check](../corpus/articles/positions.md). The
larger corpus is needed only for measurement. Use a machine with space for the
files in those instructions plus roughly 4 GiB for the main experiment and
literal control. Allow at least 12 GiB of available memory for one process when
checking for absent answers. Running the controls on all prefixes is much more
work than answering a prompt.

```sh
uv run --no-project --with duckdb==1.4.4 python -m ai.training.corpus.articles.prepare
python3 -m ai.training.corpus.articles.lookup
python3 -m ai.training.corpus.articles.index --workers 1
python3 -m ai.training.corpus.articles.overlap --workers 1
python3 -m ai.training.corpus.articles.verify
```

The [plan](plan.md) fixes the primary comparison and describes what we knew from
development. From the repository root run the following. The subset writer needs
the training tables above. All predictions and evidence precede the novelty and
scoring stages. Redirect scores to the work area to compare them with the
checked-in reports.

```sh
set -e
base=ai/training/recurrence
d=tmp/symbols/recurrence
sha256sum -c "$base/before.sha256"
sha256sum -c "$base/suffix/before.sha256"
cmp "$d/encyclopedia/survey.txt" "$base/results/survey.txt"
for split in dev test
do
    python3 -m ai.training.recurrence.openings "$split"
    python3 -m ai.training.recurrence.write "$split"
    python3 -m ai.training.recurrence.suffix.write "$split"
    python3 -m ai.training.recurrence.suffix.write "$split" --all
    python3 -m ai.training.recurrence.suffix.every "$split" > "$d/suffix/$split.all.score"
    python3 -m ai.training.recurrence.novel "$split"
    python3 -m ai.training.recurrence.measure "$split" > "$d/$split.txt"
    python3 -m ai.training.recurrence.broad "$split" > "$d/broad-$split.txt"
    python3 -m ai.training.recurrence.placement "$split" > "$d/placement-$split.txt"
    for prefix in '' broad- placement-
    do
        cmp "$d/$prefix$split.txt" "$base/results/$prefix$split.txt"
    done
done
sha256sum -c "$base/development.sha256"
sha256sum -c "$base/issued.sha256"
sha256sum -c "$base/rechecked.sha256"
```

The results distinguish
[training and development artifacts](development.sha256), the
[sealed test requests and replies](issued.sha256) and the
[remaining checks](rechecked.sha256). See the
[suffix controls](suffix/README.md) and
[independent reconstruction](checks/README.md) for their own procedures.

## How to read the ledgers

Each `*.requests` under `recurrence/encyclopedia` contains a row, cut, all
visible position IDs, count of alternatives and pairs of (opening width, frame
number). The parallel `*.cuts` supplies just row and cut. The `*.tsv` file lists
the [chosen alignment](matrix.hpp) and its [votes](choose.hpp). Each vote field
gives the winning count, tie flag, first supporting site and offset of X (six if
absent). End has ID zero. The control tables under `recurrence/suffix` give the
strongest supported width, populations and literal answers. All positions and
rows are zero-based.

[Join](ledger.py) checks the visible requests against the source text before
revealing each target. [Exposure](novel.py) searches the complete training
introductions and then all four training article indices. A line in `*.seen`
gives a matching lead and position, a matching paragraph and position, then the
requested token IDs in the lead vocabulary. A pair of minus ones records
absence. Each query must fit entirely within one row. The entry gives one
witness in lookup order. There can be many.

In [the counts](results/test.txt) each panel begins with pages, pages with six
further positions, then the available sample sizes. Each subsequent line gives
exact counts by horizon and changes at six real positions against `end_whole`.
The [all-prefix scores](results/broad-test.txt) include prompts where no B and C
were found. Their paired comparisons are against the corresponding whole or
column control. In the [placement table](results/placement-test.txt) rows index
proposals and columns the first actual start. An opening can be credited for a
later correct occurrence in the separate placement totals.
