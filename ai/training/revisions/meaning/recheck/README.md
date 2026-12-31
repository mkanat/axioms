# Independent dictionary check

[The plan](../plan.md#checking-inferred-meaning) compares each proposed synonym
with each proposed antonym of the same spelling X. Ties earn half credit.
Average within each X first, then give each X equal weight.

| Evidence           | X's | Comparisons | Wins | Ties |     Mean | Signed wins | Signed ties | Signed mean |
| ------------------ | --: | ----------: | ---: | ---: | -------: | ----------: | ----------: | ----------: |
| Direct pages       | 353 |       1,201 |  529 |  252 | 56.1353% |         541 |          78 |    46.2825% |
| Shared substitutes |  69 |         211 |   36 |  128 | 46.1946% |          99 |          17 |    51.2056% |

Each row uses its own candidate inventory. The direct rule wins fewer individual
comparisons than signed agreement, but it ties more often and does better on
average across spellings. The indirect rule falls below signed agreement in its
own panel. Neither result establishes equivalence in a particular sentence.

## What was checked?

[The reconstruction](dictionary.py) starts from training spellings, individual
edits and ordinary samples. It counts distinct pages, finds shared substitutes
by intersecting sets of neighbors and checks the union of the two arms' page
sets. It recomputes signed agreement after dropping every shared sample page.
The only external data are the
[English index](../../../corpus/entries/README.md) and
[literal markers](../../../corpus/entries/markup/README.md). Direction matters
when matching a marker with a sense. A conflict in either direction at an
unmarked sense or whole entry disqualifies the pair.

We saved the per-X counts before inspecting the published scores.
[The comparison](compare.py) finds exact agreement for both methods in the
complete and strict panels and the three checks requiring literal markers, a
single extracted sense, or both a single sense and a single definition. All
**20** rows match, including the counts of X's favoring each method and the
percentages to four decimal places.

Both support counts and the strict spelling decision also match for all **9,760
direct and 1,780 indirect** labeled proposals, counting both directions.
Choosing unique positive leaders again from the frozen scores gives the same
**16** open rows, including abstentions and unresolved choices. This takes the
scores of unlabeled candidates as given. The check also assumes the original
edit extraction, ordinary sampling, dictionary index and source scan.

## Reproduce

After [training and dictionary scoring](../reproduce.md), run from the
repository root. Only the comparison step reads the issued scores and tables.

```sh
r=ai/training/revisions/meaning/recheck
q=tmp/symbols/revisions/meaning/recheck
python3 -m unittest "$r/test_dictionary.py"
python3 "$r/dictionary.py" "$q"
python3 "$r/compare.py" "$q"
sha256sum "$q/origins" "$q/pairs"
```

The local `origins` file contains counts by spelling ID. It also keeps the
strict subset of each source check for inspection. The `pairs` file includes
resolved dictionary labels between training spellings even when the pair has no
proposal.

| File      | SHA-256                                                            |
| --------- | ------------------------------------------------------------------ |
| `origins` | `d3586857c3f615cf8757ce3246b87119a354da4f2360e13f8b4f5e6ae147f7a6` |
| `pairs`   | `9498b0685b51821244b0fa43ce1e2d1c4860d7c109f9046def0dc5908712b3a4` |
