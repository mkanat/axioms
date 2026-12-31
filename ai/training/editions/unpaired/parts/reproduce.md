# Reproducing the partial-overlap study

Start with the prepared English editions and the two directions of shared
requests for each pair, as in the [unpaired study](../README.md). This follow-up
uses only the pilot pair in development and the two new editions on test. It has
its own inventories and ledgers. Use Python 3.12 or later and a C++20 compiler
from the repository root.

```sh
set -eu
p=ai/training/editions/unpaired/parts
d=tmp/symbols/editions/unpaired/parts
m=ai.training.editions.unpaired.parts
python3 -m "$m.test_parts"
sha256sum --quiet -c "$p/before.sha256"
for phase in pilot test; do
    case "$phase" in
        pilot) folder="$d/bbe-ylt" ;;
        test) folder="$d/one-two" ;;
    esac
    for step in inputs align bind write; do
        python3 -m "$m.run" "$phase" "$step"
    done
    cmp "$p/tables/$phase.issued.sha256" "$folder/issued.sha256"
    sha256sum --quiet -c "$folder/issued.sha256"
    while read -r digest manifest; do
        sha256sum --quiet -c "$manifest"
    done < "$folder/issued.sha256"
    python3 -m "$m.measure" "$phase"
    python3 -m "$m.verify" "$phase"
    python3 -m "$m.trace" "$phase" > "$folder/trace.txt"
    for file in recovery.tsv results.tsv trace.tsv trace.txt; do
        cmp "$p/tables/$phase.$file" "$folder/$file"
    done
done
```

## Reading the files

The [plan](plan.md) defines the masks, eligibility and intervention rules. There
are 14 trials of discovery, with two writing directions each. The four disjoint
trials have eight sets of training evidence. The ten others have nine. This
makes 244 fresh invocations of the writer per pair of editions. Each invocation
issues seven methods on all the same prompts for that direction.

- `rows1b` is half B with one quarter shared. `books0a` is half A with disjoint
  books. `books4b` gives both editions the same whole books. Pair selection sees
  only the independently sorted `left.txt` and `right.txt` in each trial
  directory. The three rounds under `aligned/` are separated from evaluation.
  Each writing direction has text-only training files in `pairs/`, separate
  independent indices in `slots/` and replies in `issued/`. The manifest in
  `issued.sha256` covers 28 lists of checksums for requests, training evidence
  and replies.
- `recovery.tsv` counts the training pairings. `gained` and `lost` refer to
  correct addresses against the preceding round, starting at zero. For controls
  the comparison is always with the second round. `neither`, `one` and `both`
  partition the erroneous proposals by how many of the two addresses occur on
  both sides. All remaining fields are checks on those errors and can overlap.
  `attested` counts a pair of full wordings also found at a single address
  anywhere in the complete training set.
- `results.tsv` pools halves and writing directions. `choice` wins `gains` and
  `baseline` wins `losses` on the same openings. `exact` and `other` include
  successes common to both. `up`, `down` and `tied` count whole books after
  summing over all eligible openings. The corresponding breakdown in
  `trials.tsv` stays in the working directory. The
  [weight of each request](../write/reference.py) depends only on the panel. The
  special `continue` panel checks whether the writer issued anything when it
  should continue.
- A condition without a suffix uses Strong. `second.seed` uses the same
  second-round pairs with the literal version of the writer. A suffix of
  `.disjoint` refers to the zero-overlap trial with the same unit, first edition
  half and writing direction. The primary contrast has
  `rows 1 six second second.disjoint` in the first five columns.
- `trace.txt` counts selected gains and losses against the shuffled targets. It
  records first the eligible questions, then distinct exchanges with two sites
  in different rows, then the number sampled. In `trace.tsv`, each question has
  two lines, one per witness. `request` and `row` are zero-based positions in
  the direction's shared requests and trial's `remote` training file. `x` and
  `y` are the start positions of the witnessed exchange in the training pair.
  `seen` counts target tokens already in the opening. `total` is all votes at
  the winning depth. `without` gives the next token after removing that witness
  and `placebo` after instead removing the row named in `control`.

The [independent recount](verify.py) rebuilds the draw in blocks and uses the
complete pair texts to recover addresses, bypassing the saved indices. It reads
the raw edition and writer outputs again, compares six real tokens directly and
checks all 508 per-trial paired comparisons on each of six panels. These cover
all sixes, clear, novel, Hard, sixes after six supplied positions and Hard after
six. It also checks the pooled totals. It uses the shared ordering of requests,
shared overlap and absence flags and earlier assignment of book families. The
[word trace](trace.py) separately replays the selected answers and their votes
from the paired text before removing evidence.
