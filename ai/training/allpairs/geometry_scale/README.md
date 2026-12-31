# Can a group stay intact at one depth, then split?

Yes, even across many articles. Of **1,872** groups of eight anchors that
matched in at least 20 articles on the ordered Masses and the distance between
the two halves, **16** remained intact when we opened the 2×2 matrix of quarter
distances but split at the 4×4 matrix of individual positions. Stopping on the
first unchanged layer _within each group_ would miss those distinctions. The
total number of pairs across all groups decreased at every step, unlike the
small [Brown example](../recursive/README.md).

## How often?

Following the [plan](plan.md), use all 99,203,929 tokens in the 28,472 training
articles of [prepared WikiText-103](../../corpus/README.md). Take all
consecutive windows of occurrences of the 16 most frequent casefolded Masses,
retaining punctuation and original token positions. A window stays inside its
paragraph. Compare with other articles only. Keep the same ordered anchor names
throughout. A group contains every window identical on names and the geometry
exposed so far.

For eight anchors, start with the distance between halves. Each group either
splits at the next level, stays intact until the last level, or never splits.
Support is measured before splitting. Thresholds overlap.

| Minimum articles |    Groups | Split next | Split only at leaves | Never split |
| ---------------: | --------: | ---------: | -------------------: | ----------: |
|                2 | 1,219,405 |    586,559 |               18,002 |     614,844 |
|                5 |    45,970 |     28,465 |                  301 |      17,204 |
|               20 |     1,872 |        855 |                   16 |       1,001 |

The first two rows include many rare arrangements. At higher support the effect
can disappear. With 16 anchors, of 379,335 groups at 2×2 supported by at least
two articles, 141 split at 4×4 and another 84 split only at 8×8. All 276 groups
at that point supported by at least 20 articles remained intact through the
leaves.

## How much evidence remains?

Each entry counts unordered cross-article pairs still matching. The last matrix
at each width compares individual anchor positions.

| Anchors | All windows |     Names alone |            1×1 |           2×2 |        4×4 |       8×8 |
| ------: | ----------: | --------------: | -------------: | ------------: | ---------: | --------: |
|       4 |  30,630,791 | 109,899,194,485 | 13,289,278,514 | 7,479,517,411 |            |           |
|       8 |  27,612,966 |     175,029,389 |     13,981,578 |    10,917,991 | 10,751,108 |           |
|      16 |  21,958,795 |       3,751,006 |      1,094,319 |     1,083,807 |  1,083,454 | 1,083,261 |

Pair counts give repeated patterns considerable weight. With eight anchors,
11,048,678 windows had a partner on names and 1,640,063 at the leaves. With 16
anchors, only 910,144 had a partner even on names and 830,737 at the leaves.
Windows overlap and text can repeat across articles. Matching arrangements can
still differ in the words between anchors. These are observations about position
on this training source, with no test of interpretation, substitution or writing
quality.

## Reproduce

From the repository root, with the Wiki training files, Python 3.12+ and a C++20
compiler, run the following.

```sh
p=ai/training/allpairs/geometry_scale
q=tmp/symbols/allpairs/geometry_scale
mkdir -p "$q"
python3 -m unittest ai.training.allpairs.geometry_scale.test_count
g++ -O3 -std=c++20 "$p/count.cpp" -o "$q/count"
python3 -m ai.training.allpairs.geometry_scale.anchors | "$q/count" > "$q/results.txt"
diff -u "$p/counts.txt" "$q/results.txt"
```

[All counts](counts.txt) give total windows, parts (1 for names alone, 2k for a
k×k matrix), minimum distinct articles and surviving groups, windows and pairs.
The final columns count groups splitting immediately, groups unchanged at the
next level but splitting later, and all current pairs **in** those delayed
groups. Some pairs in such a group can still agree at the leaves.

The [counter](count.cpp) sorts by Mass sequence and then by the differences of
sibling position sums, breadth first. Equal-sized children make each difference
a fixed multiple of the signed distance between child midpoints. Given the
parent midpoint, the two children are that midpoint plus and minus half the
signed difference in their midpoints. Starting at an arbitrary root coordinate
recovers the whole frontier up to translation. Conversely, the
[recursive matrix](../recursive/README.md) determines that frontier, so these
integer prefixes give exactly the same groups. The [test](test_count.py)
independently builds the full matrices and checks every statistic by enumerating
pairs on small inputs. The compact encoding allows article IDs up to 65,535 and
anchor positions up to 4,095, both zero-based. It rejects larger values. The
counting step peaked at about 970 MiB here.
