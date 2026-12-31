# Repeating the opening transfer

Run from the repository root on a little-endian machine using Python 3.14, the
standard library and GNU C++20. The [common files](../files.md) supply
case-folded positions and spelling IDs. The training pass requires `counts`,
`text`, `starts` and the training `pages` and `letters`. It does not require the
list of positions sorted by spelling. All outputs are in
`tmp/symbols/prose/opening/`, referred to below as `d`.

The full training pass on this machine took about 11 minutes on one CPU
alongside other jobs. The training text is memory-mapped and about 13 GiB. Peak
resident size was 13.3 GiB including mapped pages. The shared frames and sites
for both cutoffs total about 1.5 GiB. Allow several GiB beyond that during
training for the temporary partitions. Use `--workers 1` to run the whole vote
on one CPU or up to four workers for disjoint groups of requests.

## Check the code and small examples without the corpus

The [combined manifest](ready.sha256) points to the frozen plans, programs and
development outputs. For the
[one corrected display audit](reference/reproduce.md#the-publication-step),
first check the current file and stored change. Then check the original file by
reversing that change on standard output. This leaves both versions' checksums
intact. Run the following in Bash with GNU `patch` and `sha256sum`. The tests
create their own small inputs.

```bash
set -e -o pipefail
p=ai/training/prose/opening
for folder in "$p" "$p"/{endings,following,following/carry,families,books}
do
    sha256sum --quiet -c "$folder"/*.sha256
done
ref="$p/reference"
grep -v '/displays.py$' "$ref/design.sha256" | sha256sum --quiet -c -
sha256sum --quiet -c "$ref/publication.sha256"
original=$(awk '/\/displays.py$/ {print $1}' "$ref/design.sha256")
patch --reverse --silent -o - "$ref/displays.py" "$ref/publication.diff" |
    sha256sum | grep "$original"
python3 -m unittest "$p"/test_*.py \
    "$p"/{endings,reference,following,following/carry,families,books}/test_*.py
```

The [separate tie study](interior/) has its own checks and decisions.

## Small data and earlier decisions

The [direct tests](test_opening.py) generate all their own data. The
[manual enumeration](direct.py) tries every admissible pair of flank lengths and
counts each vote independently. The tests cover several paragraphs per page,
repeated spellings on different pages, partial returns, altered hidden text, a
cutoff of precisely 100,000, the secondary lookup for large groups, source
order, parsing and the interactive path. The [score tests](test_counts.py)
include overlapping copies, displaced starts, an early End taking the first
opportunity and cancelling effects on one page.

```sh
python3 -m unittest ai.training.prose.opening.test_opening ai.training.prose.opening.test_counts
```

For an end-to-end dry run use [the pilot](../pilot.py) with the matching
`--pilot` passes of the [literal](../literal/write.py) and
[exposure](../overlap/run.py) programs, then add `--pilot` to each training,
writing, scoring and audit command below. Use only `dev`. The pilot output
folder is `$d/pilot`. One development cut qualified in this subset.

For the earlier corpus, first prepare the
[two original ledgers](../../recurrence/structure/reproduce.md) and
[literal controls](../../recurrence/single/README.md) on development. Then run

```sh
d=tmp/symbols/prose/opening
python3 -m ai.training.prose.opening.run train --earlier
python3 -m ai.training.prose.opening.run forecast --earlier
python3 -m ai.training.prose.opening.earlier
cmp "$d/earlier/dev.primary" tmp/symbols/recurrence/single/dev.longer_return
cmp "$d/earlier/dev.column" tmp/symbols/recurrence/single/dev.longer_return_column
```

[The check](earlier.py) requires identical supporting sites, including
nonreturns, despite the different physical layout and second threshold. It
verifies counts, tie flags, first contributors and seven replies per request
against the earlier unencoded decisions. The comparisons of compact files check
the switch as well.

## Full transport

Train once. Provide the corresponding 2026 paragraph files and the literal One
ledger for each writing pass. Only at scoring time are the shared `.three` and
exposure files needed. The [comparison](compare.py) also reads
`tmp/symbols/encyclopedia/<split>.ids` for its page-reuse check.

```sh
d=tmp/symbols/prose/opening
sha256sum -c ai/training/prose/opening/initial.sha256
python3 -m ai.training.prose.opening.run train
for s in dev test
do
    python3 -m ai.training.prose.opening.run forecast "$s" --workers 1
    python3 -m ai.training.prose.opening.run forecast "$s" --scaled --workers 1
    python3 -m ai.training.prose.opening.score "$s" >"$d/$s.total"
    python3 -m ai.training.prose.opening.score "$s" --scaled >"$d/$s.scaled.total"
    python3 -m ai.training.prose.opening.compare "$s"
    python3 -m ai.training.prose.opening.audit "$s"
done
```

`forecast` means `select`, `write` and `combine` in order. The first two can run
before the literal forecasts exist. For the last one the only information needed
from One is W, the length of the matching Collection. We kept decision files and
code separate from the evaluation. The [shared all-cut scorer](../score.cpp)
compares the primary and secondary writers to One, and the column rule to One by
column. The [local comparisons](compare.py) operate on every eligible cut,
including unchanged replies. The [audit](audit.py) requires agreement between
these two sets of counts and sends a sample of eligible and arbitrary prompts
through the live path.

## Reading the files

- [Training](train.cpp) writes `frames` and `sites`. The
  [frame table](training.hpp) has five spelling IDs, the first eligible
  threshold (0 or 1), a 64-bit site offset and a 64-bit length. A site has a
  paragraph and cut (both four-byte unsigned integers), a one-byte width, a
  one-byte offset h, a one-byte threshold and one padding byte. Use sites of
  threshold zero for the original rule, both values for the scale check. h
  equals six for a nonreturn. Within each frame the order is paragraph, cut,
  width. Partitions used for efficient counting never decide equality.
- [Selection](select.cpp) writes `<split>.choices`. Each [record](positions.hpp)
  gives the request number, paragraph, cut, frame index and number of supporting
  returns. Four bytes give w, B length, C length and zero. The exact comparison
  of B and C includes both anchors and forbids overlap.
- [Voting](write.cpp) writes `<split>.votes`. Decode it with
  [the reader](ledger.py). Each 120-byte record starts with its choice, then
  counts on the original observations and their moving whole vote, an
  exact-interior flag, L, the first retained address, counts on the retained
  observations, and four [votes](ballots.hpp). The latter are literal whole,
  literal column, moving whole and moving column. A vote records the number
  supporting the final whole reply, a tie flag (any column for a column vote)
  and the index of its earliest supporter in `sites`. The counts on a group are
  sites, distinct articles and returns.
- The original-threshold write pass also emits `<split>.ties`. Each group gives
  the request number, number of retained sites and all their indices. It
  includes only whole moving ties with L and `b + 3` both less than the length
  of P. This is for a separate examination of intermediate positions. It cannot
  alter a vote.
- [Combining the rules](combine.py) writes
  [seven-integer overrides](../files.md) for each method. `primary` and `column`
  use the original switch. `literal`, `after` and `shift` use its whole-answer
  choices of **when** to switch. `all`, `all_literal` and `all_after` use every
  eligible opening. `longer` and `return` each require just one of the two
  conditions. `earlier` calls the whole moving writer on the original site group
  when at least two votes agree on a return. `column_literal` uses the switch of
  the moving column rule. Only the last one and `column` use One by column
  elsewhere. `scaled` is the secondary rule with the higher training frequency
  limit.
- `.paired` and `.placement` have descriptive column names. `first`, `two`,
  `three` and `six` count correct prefixes. `through` counts exact answers
  through an earlier End or six positions. `changes`, `wins`, `losses`, `up` and
  `down` are for cuts with six real reference tokens, the last two comparing
  article totals. Placement `mean_x60` is sixty times the sum of the fractions
  of possible starts that placed X.

## Calling a rule on other prompts

[The live program](live.cpp) needs only training data. Supply W separately from
the literal control. It scans all matching training candidates for each prompt
directly and reports both answers even when the corresponding switch prefers
One.

```sh
python3 -c "from ai.training.prose.run import compile_program; print(compile_program('opening/live'))"
tmp/symbols/prose/opening/live
```

For each prompt send a line with W, n (visible length), a string of 0/1 values
for whether each of the first `min(5, n)` Masses is alphabetic, and n positive
token IDs. Give each case-folded unknown spelling a unique ID at or above the
training vocabulary size, smaller than 2³⁰. Reuse the ID for every occurrence of
that spelling within the prompt.

An unsupported prompt prints `0`. Otherwise the line contains 28 unsigned
integers. Positions count from zero.

| Fields | Meaning                                                                                |
| ------ | -------------------------------------------------------------------------------------- |
| 0–4    | Whole switch flag, L, width of X, B length, C length                                   |
| 5–9    | Whole h, final supporters, tie flag, absolute last matched donor position, donor width |
| 10–15  | Whole reply, padded with zeros after End                                               |
| 16     | Column switch flag                                                                     |
| 17–21  | The five corresponding column details                                                  |
| 22–27  | Column reply                                                                           |

For example, after building the pilot, the following prompt uses its separate
spelling IDs. With W of six and L of five, both rules switch on a return at
offset zero.

```sh
printf '%s\n' '6 8 10110 21 333 12736 1005 41 6 7 8' |
    tmp/symbols/prose/opening/live tmp/symbols/prose/pilot tmp/symbols/prose/opening/pilot
```

## Placement controls and individual inspections

After the full comparisons, [the timing check](offsets.md) re-enumerates the
placement windows. The supplemental [design manifest](additions.sha256) also
covers [the role check](reference/reproduce.md) through its own manifest.

```sh
sha256sum -c ai/training/prose/opening/transport.sha256
ref=ai/training/prose/opening/reference
grep -v '/displays.py$' "$ref/design.sha256" | sha256sum -c -
sha256sum -c "$ref/publication.sha256"
sha256sum -c ai/training/prose/opening/additions.sha256
python3 -m unittest ai.training.prose.opening.test_offsets
python3 -m ai.training.prose.opening.offsets dev
python3 -m ai.training.prose.opening.offsets test
```

[The display correction](reference/reproduce.md#the-publication-step) explains
why the original digest for one file is checked separately.

In `.offsets`, `start` is the earliest best fixed start within a group of one
width and first or later paragraphs. A value of −1 marks a sum across groups,
each with its own best choice. The last two columns count paired gains and
losses against those choices. `reassigned` is the exact expectation under
uniform reassignment, rounded only for display.

[The viewer](show.py) takes a split followed by one or more request numbers from
the decision ledger. It prints both four-part openings, the winning support, the
two possible answers and the next positions in the supplied paragraph, with
source attribution. The vertical bars delimit X (or Y), B, G and C. The reported
six-token strings are case-folded.
