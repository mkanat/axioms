# Replay the repeated column comparisons

Use the [mutual offer tables](../reproduce.md) and earlier
[opening choices](../../../reproduce.md), including `.column`. Allow about 50
MiB extra disk. Use Python 3.14 and C++20 from the repository root.

```sh
set -e
a=ai/training/prose/opening/interior/mutual/columns
t=tmp/symbols/prose/opening/interior/mutual/columns
p=ai.training.prose.opening.interior.mutual.columns
sha256sum -c "$a/plan.sha256"
sha256sum -c "$a/before.sha256"
python3 -m unittest "$p.test_columns"
for s in dev test
do
    python3 -m "$p.run" "$s" > "$t/$s-write.txt"
    python3 -m "$p.audit" "$s" > "$t/$s-audit.txt"
    python3 -m "$p.report" "$s" > "$t/$s-report.txt"
    for name in write audit report
    do
        cmp "$t/$s-$name.txt" "$a/$s-$name.txt"
    done
    sha256sum -c "$a/$s.sha256"
done
```

[The writer](columns.cpp) only reads the two sets of leading offers. It counts
positions in each set by their prefix through each successive column. Where both
sides have any in common it multiplies those two integer counts. After each vote
keep only those maximizing prefixes and consider the next column among their
remaining offers. This implements [the pair count](plan.md) without storing all
pairs. The [separate comparison writer](run.py) recovers the five original
column controls and checks the switched one against the original sparse
overrides.

[The independent check](audit.py) instead forms every agreeing pair explicitly.
It compares all fifteen choices for the first 24 cases of each depth and every
401st double tie starting at the first. It also tests on every cut that a sole
first-place leader survives and missing agreement returns the original
decisions. The [tests](test_columns.py) include one set where a two-by-two
agreement outranks a three-by-one agreement, eliminating a later exact
possibility. The [scorer](report.py) checks all seven earlier controls and the
denominators against the preceding comparison.

## Records and counts

Both binary files use unsigned four-byte integers, little-endian. `.votes`
records the request number, comparison depth, number of possible first
agreements, number tied for best at the first column, sizes of the surviving
sets G and D, then fifteen [local labels](run.py) in order. `.prior` records the
request number and five six-position earlier replies. Labels use the
[original ordering](../reproduce.md). The measurements are conditional on
**double ties**.

- `g_only`, `a_only` and `d_only` count prefixes in their own set. `joint`
  counts matching pairs, `first` stops after the first such column, `g_count`
  and `d_count` count one side of the agreeing offers only, `internal` allows
  all A and `flipped` reverses D's real words for comparison. These rules write
  from G with any surviving competition resolved by Tie. The counterparts ending
  in `_d` take the earliest surviving outside literal contributor. `internal_a`
  takes the earliest surviving literal contributor.
- `one_col` is the complete literal column vote. `all_col` is the complete
  alignment column vote and `switched` uses the original decision when to adopt
  it. `column` and `column_tie` choose among co-leading symbolic proposals using
  prefix support from the full retained alignment pool, resolving by the
  earliest contributor and by Tie respectively. The other comparisons use
  [the preceding definitions](../plan.md).
- Group counts give openings, two, three and six real positions available and
  articles with a six-real opportunity. Rows then report correct first, two,
  three, six and through End or six. The next five fields count changes, gains,
  losses and articles with a net gain or loss on the six-real comparison. The
  last five repeat that calculation for the first position. Comparisons use
  `g_only` unless a pair is named. `tied` means two or more maximal pair counts
  after the first position. Depth is the last successfully shared column after
  the preceding votes.
