# Dividing a corpus without seeing its spaces

Can the [same letter alignments](README.md) produce inputs for another
experiment? We removed all spaces from two more English corpora, inferred cuts
and put the original case back. We used the Wiki thresholds throughout. Each
corpus supplied its own evidence.

Both corpora give the correct division of `Thehorsejumpedoverthe`. For
`SomeWordsAreEasierThanOthers` the Tatoeba result is
`Some Words Are Easier Than Others`. The Structured result is
`Some Words Are EasierTh anOther s`. Capital letters survive in the output. They
have no say in the divisions.

## Reproduce

Use Python 3.12 or newer and a C++20 compiler named `g++`. First prepare
[Tatoeba](../corpus/tatoeba.md) and [Structured Wikipedia](../corpus/README.md).
Each can be run separately. The Tatoeba archive changes weekly. Exact
replication needs the saved export. Run from the repository root.

```sh
python3 -m ai.training.wordspaces.stream tatoeba
python3 -m ai.training.wordspaces.stream structured
python3 -m ai.training.wordspaces.stream tatoeba --score test
python3 -m ai.training.wordspaces.stream structured --score test
python3 -m ai.training.wordspaces.stream structured --prompt Thehorsejumpedoverthe --prompt SomeWordsAreEasierThanOthers
sha256sum --check ai/training/wordspaces/segmented.sha256
```

[stream.py](stream.py) writes `tmp/symbols/unspaced/<corpus>/`. Each
`train.txt`, `dev.txt` and `test.txt` holds the inferred divisions. The matching
`.orig` keeps the source token divisions. In both, discard everything except
ASCII letters, skip tokens that become empty and separate units with a single
space. Each input row retains its position, even when the result is an empty
line. Before publishing a split the script checks every row against the unspaced
input, including case and letter order. Use the original IDs and attribution
files by row number.

The working files, compiled program and local binary copy of the counts go in
`tmp/symbols/wordspaces/stream/<corpus>/`. The cache uses the compiler's binary
layout. Regenerate it when transferring between systems. The prompt command uses
that cache. For a separate experiment, pass `--source`, `--work` and `--output`
with an existing source and fresh working and output directories on the same
filesystem. The source needs the three tokenized `.txt` files. In Python call
`stream.segment(source, output, work)` with three `Path` arguments, then
`stream.predict(work, prompts)` with a list of strings.

For Structured allow about 9 GiB for working files and output, beyond the
prepared input. On one core building its counts took 39 seconds and peaked at
1.2 GiB of RAM. Applying them to all seven million training rows took another 9
minutes 40 seconds and peaked at 183 MiB. These times exclude stripping
characters and verifying the output. Fresh runs on Tatoeba under Python 3.12 and
3.14 produced byte-identical files.

## Which observations enter the counts?

The projection creates both the reference and unspaced files. The
[alignment program](align.cpp) receives only the training letter file when
computing counts. It rejects spaces and folds case. Nothing from development,
test, titles, links or author records enters those counts. Each subsequent call
receives the saved counts and one file to divide. Rows in a query file do not
supply evidence to one another.

| Training observation              |    Tatoeba |    Structured |
| --------------------------------- | ---------: | ------------: |
| Rows in full source               |  1,635,630 |     7,024,915 |
| Letters in full source            | 52,047,800 | 2,505,250,239 |
| Rows for the first alignment      |  1,635,630 |     1,361,695 |
| Letters in that alignment         | 52,047,800 |   399,999,110 |
| Runs occurring at least 100 times |    327,794 |     2,455,988 |
| Rows in each recount              |    257,832 |        32,067 |
| Letters in each recount           |  8,000,006 |     8,000,453 |

Take complete rows in file order, stopping before the first that would cross 400
million letters. This limits the initial sort. The recounts use the first
complete rows through eight million letters. All the other rules, including the
initial cutoff of 12 alternatives, the four recounts and the whole-unit
revision, are as for Wiki. Apply the result to **every** row, including the
training rows outside these limits.

There is a shortcut for a new paragraph. Its fourth division depends only on the
training counts of edges at the end of pass three. Its revision uses the
training counts of whole units at the end of pass four. Save both. For each run
also save the total number of observations in the recount rows. Fewer than three
cannot affect either step. Moving a query to a different batch changes none of
these figures. The [tests](test_wordspaces.py) compare the two methods, exercise
batches with empty rows and check that changing case preserves the cuts. With
the Books settings the cached version also matched the original output byte for
byte on 46,001 training rows and 10,408 test rows and prompts.

The full Tatoeba training projection has 12,596,950 words and ten blank rows. It
became 12,669,276 inferred units. Structured training has 495,838,663 projected
words and seven blank rows. It became 434,908,293 units. These totals count
occurrences. Similar totals can conceal both missed and extra cuts.

## How much of the supplied division came back?

Percentages use the [same gap and whole-word scores](README.md). The capital
column gives exact word recall restricted to words beginning in uppercase after
the first word of the row. It includes pronouns and abbreviations. The last
column requires every gap in the row to be right.

| Corpus     | Split | Gap F1 | Word F1 | Capital recall |       Exact rows |
| ---------- | ----- | -----: | ------: | -------------: | ---------------: |
| Tatoeba    | Dev   |  90.21 |   77.37 |          67.99 | 66,240 / 205,319 |
| Tatoeba    | Test  |  90.20 |   77.34 |          67.88 | 65,179 / 203,203 |
| Structured | Dev   |  85.85 |   67.42 |          56.80 |     145 / 71,624 |
| Structured | Test  |  85.80 |   67.36 |          56.71 |     165 / 71,432 |

The Tatoeba test recovered 1,217,889 of 1,569,875 words from 1,579,768
proposals. Structured recovered 3,191,598 of 5,049,101 from 4,427,607.
Structured often left neighboring words joined. The much longer rows also give
more chances for at least one error. These comparisons do not isolate row
length, topic or training volume.

Removing spaces and case can reveal duplicate rows across splits. On Tatoeba 132
test rows have an identical complete letter sequence in training. On Structured
603 match within the part used for alignment, and 1,080 match anywhere in the
full training file. Removing all such rows leaves word F1 at 77.34% and 67.35%
respectively. This check allows partial matches and repeated passages within
longer rows.

## Does the order of the training rows matter?

We investigated this after the runs above. In Structured, 18,712 of the 32,067
recount rows (58.35%) begin with the letters `the` after case folding. The first
alignment counts all retained occurrences within rows, so reordering the same
rows leaves its evidence unchanged. The recounts, however, take only an initial
portion.

[spread.py](spread.py) changes just the order of the rows already used for the
first alignment. Divide their total letter count by eight million and round up.
This gives a stride of 50 for Structured and 7 for Tatoeba. Take every 50th or
every seventh row, respectively, then the next residue class and so on. Keep the
usual limit for the recounts. For Structured starting at zero, 4,483 of 27,176
recount rows (16.50%) now start with `the`.

```sh
for corpus in structured tatoeba; do
    for start in 0 1 2; do
        python3 -m ai.training.wordspaces.spread "$corpus" --start "$start"
    done
done
```

The extra working directories for all six checks use about 2 GiB. The first
check started at zero. We then checked the next two starting positions. These
are sensitivity checks on the same held-out rows. The distributed `.txt` files
still use the original order.

| Recount sample             | Tatoeba dev word F1 | Tatoeba test word F1 | Structured dev word F1 | Structured test word F1 |
| -------------------------- | ------------------: | -------------------: | ---------------------: | ----------------------: |
| Initial rows in file order |               77.37 |                77.34 |                  67.42 |                   67.36 |
| Spread, start 0            |               73.88 |                73.87 |                  72.16 |                   72.09 |
| Spread, start 1            |               73.63 |                73.62 |                  72.36 |                   72.25 |
| Spread, start 2            |               73.96 |                73.97 |                  72.22 |                   72.14 |

The same change helped Structured and hurt Tatoeba at all three starting
positions. The choice of examples for aligning inferred cuts matters even when
the program already knows **exactly the same** first set of letter positions.
The experiment does not tell us which features of those examples caused the
difference. To inspect an alternative set of divisions, give the prompt command
the corresponding cache directory with `--work`, for example
`tmp/symbols/wordspaces/stream/structured/spread1`. The starting position zero
uses `spread` without the digit.
