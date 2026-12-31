# What changes when the titles differ?

These [paired pages](../../../corpus/simple/plan.md) share a verified subject
identifier. The title spellings differ between editions. The writers never
receive those titles as metadata. A difference in the titles can leave the
beginnings of the paragraphs identical.

In calibration, 221 articles qualified for the single-position transfer. In 127
cases, both accounts started with the same four tokens. In 80 cases, the visible
first four differed. In just five of those 80, the first four shared no spelling
at all. On 14 articles at least one visible opening had fewer than four tokens.
The [design](plan.md) keeps the effects of a new origin and a new training
alignment separate.

## How two uses of an earlier change differ

Suppose the accounts begin

> the old railway bridge opened in 1892 ...
>
> the bridge opened in ...

The last shared alphabetic word that moved is `in`. It occurs at position 5 and
at position 3 respectively, counting from zero and assuming it occurs only once
in each visible text. If we want position 4 in the second account, we can look
near position 6 of the first. The original comparison without a change of origin
would have looked near position 4. A repeated word is ineligible, and the
ordinary occurrence of a unique word can lie beyond the correct place. This is a
fallible preference.

The second change is to give the original tables some **additional articles**.
Call them C. These earlier different-title training articles must differ in at
least one of the first four tokens and have enough evidence to align two later
origins in both directions. Withhold the numerical identities, align by
agreement of the six preceding positions ignoring order and count each admitted
page using its inferred assignment. For a control, reverse every assignment in C
without changing anything in A or B.

## Reproduce

The [placement and construction procedures](../methods.md) also apply here.
After the [paired corpus](../../../corpus/simple/README.md) is ready, run from
the repository root.

```bash
python3 -m unittest ai.training.simple.reading.transfer.test_transfer
sha256sum --check ai/training/simple/reading/transfer/*.sha256
python3 -m ai.training.simple.reading.transfer.study dev calibrate test reserve
```

The transfer run writes the score of each possible position and the proposed
four-symbol continuations under `tmp/symbols/simple/reading/transfer/`. The
training table `results/training/transfer.tsv` records all C candidates,
including unresolved ones. Each partition's public results have four tables.

- `transfer_roles.tsv` uses the original position outcomes and their
  [orientation weights](../methods.md#position-recovery). `anchor` uses the
  moved origin, `reflection` reverses its displacement and `nearest` keeps
  Start. `add_c` extends the second pass of signed correspondences. `reverse_c`
  reverses just those new alignments.
- `transfer_role_changes.tsv` gives the paired wins, ties and losses before and
  after each intervention.
- `transfer_collections.tsv` records the spelling and movement procedures for
  [four requested positions](../collections.md). `nearest`, `anchor` and
  `reflection` initially retain all positions tied for the shortest distance to
  their respective proposed sites. `add_c` and `reverse_c` here extend the
  original movement procedure. `moved` counts a change of at least one word's
  signed position in every winning pattern. `exact_moved` additionally requires
  the intended continuation. These outcomes are separate from `moved_origin`,
  which identifies the **availability** of a visible shifted origin.
- `transfer_collection_changes.tsv` counts exact wins gained and lost. A tie
  among equally supported, distinct proposals and an absence of eligible
  proposals both fail, with separate counts in the preceding table.

Groups overlap. The label `short` means the ordinary opening or the supplied
Simple prefix has fewer than four positions. For a four-symbol continuation the
writer sees three fewer Simple words than it would at the value itself. `new_4`
retains a case if the required four-symbol run does not occur in the ordinary
source. No thresholds are adjusted after seeing results.
