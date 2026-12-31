# Independent replay of the key removals

Run from the repository root after preparing the four indexed training bags.

```bash
python3 -m unittest ai.training.allpairs.recover.check.test_replay
python3 -m ai.training.allpairs.recover.check.verify
```

The second command checks each integer table's SHA-256, runs the unmodified
`extend.cpp --trace` search, compares its progress with the saved key summaries,
and sends only the key labels and original table to [replay.cpp](replay.cpp).
Both programs write their residual bags in lexicographic order with copies
first. The driver compares them byte for byte and checks
[results.tsv](results.tsv). Traces and binaries stay under
`tmp/symbols/allpairs/recover/check/`.

The checker counts equal rows in an ordered map and indexes all occurrences of
each Mass by position. For each key it scans the shortest applicable list. Every
match must occur in that list. For an absolute key, the listed position must
equal the key position. For a relative key, subtracting the specified offset
gives the only possible origin for that hit. The checker tests every cell
against the row there, ignoring removed types.

- Order two requires one occurrence across all copies.
- An absolute key of at most $k-2$ cells requires one remaining type.
- A relative key of at most $k-1$ cells requires one placement in one remaining
  type, even if the row contains repeated Masses.

Each accepted key removes all copies. The first three numeric columns count keys
(one per type), and the last three record removed rows, remaining rows and
remaining types. Tatoeba's two orders are separate runs on the same bag.

This checks the conditions for the [recovery steps](../plan.md) using the
prepared rows. It does not build joint counts, check exhaustion, or solve the
residual. Recovering positions of Masses preserves evidence of observed
Mobility. It cannot by itself decide which unobserved placements are allowed or
which Meaning a Mass expresses.
