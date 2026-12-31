# Repeating the passage search

Use Python 3.12 or later, g++ with C++20 support and the standard SHA-256
utility. From the repository root, first prepare the two independent lists per
collection as in the [common study](../). The discovery calls below read no
reference file. For the full pilot, the earlier BBE and YLT lists contained
22,875 passages apiece. The sixteen searches together took about 51 seconds on
one CPU, including compilation, and wrote 113 MiB.

## Check the procedure and synthetic tests

```sh
D=ai/training/editions/unpaired/align
M=ai.training.editions.unpaired.align
C=tmp/symbols/editions/unpaired/cohort
A=tmp/symbols/editions/unpaired/align
mkdir -p "$A"
sha256sum -c "$D/before.sha256"
python3 -m unittest "$M.test_align" "$M.test_direction" "$M.uniform.test_uniform"
```

## Issue the main selections

Run this once per original orientation. The [cohort controls](../controls.py)
use each selected pair in the other writing direction too. They exchange forward
and backward when seeking a one-sided choice.

```sh
for pair in bbe-ylt one-two bbe-one bbe-two ylt-one ylt-two
do
    P="$C/$pair"
    python3 -m "$M.run" "$P/left.txt" "$P/right.txt" "$P/align"
done
```

The two inputs are full-token casefolded text. Each output directory contains
the following files.

- `left.txt` and `right.txt` keep alphabetic words in the independent
  **full-token** orders.
- `<method>.rows` gives left and right indices, then the positions this path
  matched, all starting at zero. Positions refer to the projected passages. For
  mirror and words they refer to the transformed projections described in
  [the plan](plan.md).
- `<method>.ids` gives only the two indices. `<method>.tsv` instead gives the
  two full folded passages including punctuation, in their original word order.
  Both files are tab-separated without headers.
- `counts.txt`, the two files ending in `.counts` and the word lists ending in
  `.words` include the
  [earlier program's diagnostic files](../../discover/reproduce.md). The learned
  links used in the second and third passage searches are `edge.words` and
  `again.words`. The spelling control adds `letters.words`. The distance screen
  adds `different.words`.

To repeat the comparison with the earlier independent sort, prepare its
[training outputs](../../discover/reproduce.md), then run the following.

```sh
python3 -m "$M.audit" "$C/bbe-ylt/align" \
    --compare-bbe-ylt tmp/symbols/editions/discover/bbe-ylt/train \
    > "$A/pilot-changes.tsv"
```

This asserts equality of the projected text pairs and aligned occurrences in all
three rounds. It also compares eight inventories of word links. For another pair
use just the path to the new alignment directory. Each line after the header
describes a pairing gained or lost in the next round. The
[common scorer](../recovery.py) repeats this calculation when restoring
reference keys.

## Issue and record the two supplementary comparisons

Exchanging the inputs during discovery tests the path tie rule. The
[uniform procedure](uniform/plan.md) removes all uses of exposure counts except
in two explicit controls. Neither supplement changes any file in the main study.

```sh
for pair in bbe-ylt one-two
do
    P="$C/$pair"
    O="$A/$pair"
    python3 -m "$M.run" "$P/right.txt" "$P/left.txt" "$O/exchanged" --core
    python3 -m "$M.uniform.run" "$P/left.txt" "$P/right.txt" "$O/uniform"
    (
        cd "$O" || exit
        find exchanged uniform -maxdepth 1 -type f | LC_ALL=C sort | xargs sha256sum
    ) > "$O/issued.sha256"
done
sha256sum -c "$D/issued.sha256"
```

Use clean output directories for a new run. The exchanged search stores all
three rounds and the earlier program's auxiliary observations. The uniform
search writes one word list per method, including an empty list for the initial
literal search.

## Check the supplementary selections against the addresses

```sh
for pair in bbe-ylt one-two
do
    P="$C/$pair"
    O="$A/$pair"
    python3 -m "$M.direction" "$pair" "$P" "$O/exchanged" > "$O/direction.tsv"
    python3 -m "$M.uniform.score" "$pair" "$P" "$O/uniform" > "$O/uniform.tsv"
    cmp "$O/direction.tsv" "$D/results/$pair.direction.tsv"
    cmp "$O/uniform.tsv" "$D/results/$pair.uniform.tsv"
done
```

For each supplementary comparison the scorer first checks the two anonymous
inputs and all paired outputs. It then restores the independent index of every
full passage and counts agreement with the external address. The exchanged word
link sets are compared **after** each round. In the uniform table, shared links
are those also in the uniform second search. Columns beginning with `n_` give
the number of uniquely worded addresses in each overlap group, and the
immediately following column gives how many of those were recovered. The
`before` column names the comparator for the four final gain and loss counts.

## Inspect the contests behind the writing interventions

After the [intervention](../intervene.py) has selected its cases, use the
following command for each pair it examined. Set the pair to the direction used
in discovery even when the affected reply uses the other direction.

```sh
pair=bbe-ylt
python3 -m "$M.explain" "$C/$pair/align" "$C/$pair.trace.txt" \
    > "$A/$pair.margins.txt"
```

Each reported word rival is the best alternative when the word on the named side
is held fixed. Its numerator counts supporting intervals once per passage pair.
Each reported passage rival is the highest scoring eligible alternative when the
passage on the named side is held fixed. Its numerator is the sum of votes, its
denominator the sum for both whole passages. The aligned positions are on
alphabetic words, starting at zero. The required two distinct uncommon origins
must occur on each side, including in the trials that omit permissions.
