# Recreate the training observations

Use g++ with C++20 and the [paragraph reconstruction](../reproduce.md) files.
The training source is `tmp/symbols/revisions/train.leads.tsv`. None of the
training paragraphs have artificial omissions. Build once from the full paired
training leads.

```bash
set -euo pipefail
d=ai/training/revisions/locations/construct/observations
m=ai.training.revisions.locations.construct.observations
w=tmp/symbols/revisions/locations/construct
a=$w/observations
mkdir -p "$a/train"
sha256sum -c "$d"/*.sha256
python3 -m unittest "$d/test_observations.py"
for command in cache observe
do
    g++ -std=c++20 -O3 -Wall -Wextra -Werror "$d/$command.cpp" -o "$a/$command"
done
"$a/cache" "$a/train" < tmp/symbols/revisions/train.leads.tsv > "$a/train/counts.tsv"
cmp "$a/train/counts.tsv" "$d/results/train.tsv"
```

The [cache](cache.cpp) assigns spelling IDs in first observation order. IDs one
and two designate Start and End. IDs from three refer to consecutive lines of
`train/words`. Each `train/paragraphs` record consists of a page ID, an earlier
length and those word IDs, and a later length and those IDs. A zero later length
denotes a byte-identical lead. The source requires both paragraphs to be
nonempty. [The integer encoding](tokens.hpp) uses seven bits per byte, low bits
first, setting bit seven when another byte follows.

## Issue requests, then write and score

Use the same fixed order of the four lead presentations. Only the earlier row
address is projected from `key`. The training questions require the earlier
spellings and the existing numerical answers, with no removed positions, target
length or later text. `ask` reads the identical first lines from the 2023
opening directory, checking all used earlier positions against the local IDs.
The article comparison is outside the scope of this first-paragraph supplement.

```bash
s=dev
p=$a/$s
mkdir -p "$p"
for n in occurrences none families blocks
do
    f=$w/$s/$n
    cut -f3 "$f/key" | paste - "$f/requests" "$f/answers"
done | python3 -m "$m.ask" "$s" > "$p/questions"
"$a/observe" "$a/train" < "$p/questions" > "$p/evidence" 2> "$p/scan.log"
grep -E '^(pages|same|earlier|later|spellings)' "$p/scan.log" | cmp - "$a/train/counts.tsv"
cat "$w/$s"/{occurrences,none,families,blocks}/answers |
    python3 -m "$m.issue" "$p/evidence" > "$p/decisions"
python3 -m "$m.grade" "$s"
python3 -m "$m.verify" "$s"
python3 -m "$m.concentration" "$s"
for name in scores support verified withdrawals concentration
do
    cmp "$p/$name.tsv" "$d/results/$s/$name.tsv"
done
sha256sum -c "$d/results/$s/local.sha256"
```

Repeat the second block with `s=test` only after the procedure is fixed.
[The lookup](observe.cpp) makes a directory of the requested exact ordered
Collections. It reads the training cache sequentially, counting each Collection
separately in each version up to two occurrences. That suffices to distinguish
absence, uniqueness and repetition. The reported page count, identical versions,
token totals and vocabulary size must match the original cache build.

Each line of `evidence` gives the visible gap, two sets of eight counts and
witnesses, and the number of training pages with a unique earlier donor and its
disappearance count. Each interval set gives eligible pages, retentions,
contractions, identical leads, expansions, complete disappearances of the donor
among eligible pages, then the first retention and first contraction page IDs
where available. Zero witness denotes no qualifying observation.
[Issuance](issue.py) uses only these counts and the existing proposals. It
records the rejected gap IDs for each method. [Scoring](grade.py) opens the
private addresses, later text and held-out positions.

The [direct check](test_observations.py) compares the complete C++ evidence
records to literal scans over a synthetic corpus, including boundaries,
multi-byte word IDs, capitalization, punctuation, ambiguous occurrences, unknown
spellings and reversed directions.

[A separate source check](verify.py) examines the first training page cited for
each available observation on a fixed sample of the requested intervals. Take
the first eight bytes of SHA-256 of `revisions/construct-witness/<number>` as a
big-endian integer, using the zero-based query line number in decimal. Check all
four witnesses on records whose integer is divisible by 1,024. Also check the
contractions wherever the same calculation with `construct-loss` gives a
multiple of 128. Repeated requests and a single page supporting both widths can
lead to multiple checks.

The verifier uses only the page IDs in `train.dates.tsv` to locate the later
article in source order. It verifies the training partition, opens the two
original prose tables and directly recounts both alternatives in both
paragraphs, allowing overlapping occurrences. This check comes after issuance
and measures the accuracy of individual observations. It does not establish that
the lookup found all possible witnesses.

An [additional check](concentration-plan.md) reconstructs the outcomes for eight
fixed contrasts, checking their totals against `scores.tsv`.
[`withdrawals.tsv`](results/dev/withdrawals.tsv) counts withdrawals by page for
each time period and in total. An outcome with a single withdrawal can be
assigned to that particular interval. For those gains and losses
[`concentration.tsv`](results/dev/concentration.tsv) lists the numbers of
distinct donors and intervals, and the number of pages accounted for by the most
common one and ten of each. Here `letters`, `digits` and `marks` divide the same
pages independently of the dates. Groups with no such observations have no row.

## Exclude complete repeats

This [additional check](../../../../corpus/revisions/overlap-plan.md) is run
only after scoring the [interval comparison](../text/reproduce.md) and preparing
the
[corpus counts](../../../../corpus/revisions/reproduce.md#check-overlap-after-scoring).
It compares the first path, gap agreement and agreement on interval wording to
each one's original combination with the training evidence. It reconstructs each
answer by inserting from right to left. Every full-panel count must agree with
the earlier results, including the sum of the disjoint groups.

```bash
python3 -m "$m.overlap" "$s"
cmp "$p/overlap.tsv" "$d/results/$s/overlap.tsv"
```
