# Replaying the paragraph comparison

Use Python 3.14 standard library, a C++20 compiler and a little-endian host.
Start with the [paragraph opening files](../reproduce.md) from the original
frequency threshold, including `.votes`, `.ties` and `.primary`. This pass also
uses [One and the exposure screens](../../files.md). It reads the shared
training text by memory mapping. Allow about 1 GiB for extra outputs and enough
memory for the existing training and position tables.

Run from the repository root. The [synthetic test](test_transfer.py) gives the
writer three competing origins. The best contributor changes when the donor's
interior is reversed. Changing all the hidden words leaves the original 19
answers intact. A truncated observation list must fail.

```sh
a=ai/training/prose/opening/interior
t=tmp/symbols/prose/opening/interior
sha256sum -c "$a/plan.sha256"
sha256sum -c "$a/before.sha256"
python3 -m unittest ai.training.prose.opening.interior.test_transfer
```

## Check equivalence before using the new paragraphs

Use the [original interval ledgers](../../../recurrence/interior/reproduce.md)
on development and the corresponding `--earlier` files from the
[opening experiment](../reproduce.md#small-data-and-earlier-decisions). To
include the pilot check, make the same opening files with `--pilot`.

```sh
python3 -m ai.training.prose.opening.interior.run dev --sample earlier
python3 -m ai.training.prose.opening.interior.audit dev --sample earlier > "$t/replay"
cmp "$a/earlier.txt" "$t/replay"
python3 -m ai.training.prose.opening.interior.run dev --sample pilot
python3 -m ai.training.prose.opening.interior.audit dev --sample pilot
python3 -m ai.training.prose.opening.interior.report dev --pilot
sha256sum -c "$a/samples.sha256"
```

[The replay](earlier.txt) checks **every** retained training address for the
fourteen common choices at 68,183 earlier opportunities. The 954,562 selected
addresses and the corresponding spelled answers all agree despite the changed
storage. The small 2026 pilot has zero active ties, so it only checks that the
earlier rule is preserved.

## Run on full paragraph sets

```sh
set -e
for s in dev test
do
    python3 -m ai.training.prose.opening.interior.run "$s" > "$t/$s-write.txt"
    python3 -m ai.training.prose.opening.interior.audit "$s" > "$t/$s-audit.txt"
    python3 -m ai.training.prose.opening.interior.report "$s" > "$t/$s-report.txt"
    for name in write audit report
    do
        cmp "$t/$s-$name.txt" "$a/$s-$name.txt"
    done
    sha256sum -c "$a/$s.sha256"
done
```

[The writer](transfer.cpp) uses only the prompt, training observations, saved
decisions and suffix width. The [audit](audit.py) checks the order of all
training address lists and every change to `.primary`. On the first and every
317th active decision thereafter, Python independently overlays the two
intervals by direct comparison at each displacement, checks the prior selection
and repeats all 19 decisions. [The report](report.py) also verifies that changes
measured on the active ties account for the full differences computed by the
[common scorer](../../score.cpp) on all, overlap-screened, first and later rows,
and absent answers.

## Files and columns

- `.tie` has the same layout and set of override positions as the opening
  experiment's `.primary`. One supplies every answer outside those positions.
  The active ties are the subset with a real tie between complete proposals, the
  original decision to use the alignment and a nonempty J.
- `.ballots` records each active tie as 145 little-endian unsigned four-byte
  integers. The first twelve give the request number, row, visible count,
  opening width, two trims, number of supporting sites for all co-leaders
  combined, votes per leading proposal, position of the selected return or six
  for no return, and the selected agreement counts S, F, R. Next come 19
  selected training indices in [the recorded order](audit.py) followed by their
  19 six-position answers with zero padding from End onward.
- `all-cut` counts every opportunity. `panel` counts the active ties only.
  Denominators include all first positions (including End), requests with two,
  three and six real tokens remaining, then articles with a six-token
  opportunity. The rule lines count hits at those four horizons and agreement
  through six or an earlier End. Then come changes against Edge on the six-token
  opportunities, gains, losses and articles with a net gain or loss. The last
  five columns repeat this for the first position. `pair` compares the two named
  procedures directly.
- `first_page` takes the first active tie per article before checking remaining
  length. `singleton` and `repeated` distinguish whether each co-leading answer
  had one or more supporting observations. `new_origin` uses the selected
  witness for Tie and requires `S ≥ 2` and `S > max(F,R)`. `return` asks whether
  the selected witness uses X. `clear` and `new` are the overlap and
  answer-exposure screens.
