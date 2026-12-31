# Reproduce the article continuations

Run from the repository root. The study uses
[the article preparation, lookup and overlap files](../../corpus/articles/README.md),
including all four training shards. It does not need a dictionary, annotation
package or outside inference service. We used Python 3.14 and `g++` with C++20
on Linux. Keep the Unicode implementation consistent with the article index. The
answer comparisons depend on the original tokenization.

## Start with a prompt

Enter one paragraph per nonempty line, ending in a partial opening at a cut
between positions 4 and 64. The following invented example works with the
repository alone.

```sh
printf '%s\n' \
  'A road links Vale and Lakewood. Its endpoints are Vale and Lakewood.' \
  'A road links Farley and Bayside. Its endpoints are' |
  python3 -m ai.training.parallel.articles.suggest
```

The original and new intervals are displayed with their positions. The proposed
ending is `Farley and Bayside . <paragraph-end>`. If the visible opening fails
the selection test, this command explains which input is missing or reports that
no suitable alignment was found.

With the training shards in place, add `--training` to read the signed positions
and attempt the reciprocal transfer. This also shows the first training witness
for each qualifying spelling. Add `--direct` for the extended whole and greedy
direct answers, including for a single opening. Progress goes to standard error.
The [interactive examples](live/README.md) also show realignment on the text
just generated and use of a broader set of openings.

## Run the study

We recorded the [original plan](PLAN.md) and the code it depends on before the
first test request for this study. The [checkout manifest](freeze.sha256)
accounts for [one final blank line](#check-the-original-manifests) removed for
repository formatting. The demonstration, publication tables and
[additional check of suggested sequences](ISSUED.md) and
[availability of each word](EXPOSURE.md) are separate. The following procedure
uses `tmp/symbols/parallel-articles/` for all generated files. The direct
controls can require approximately 16 GB of temporary space on top of the
corpus. The position readers map one training shard at a time, about 8 GiB for
each of the largest three. The scans compete for the same file cache, so the
commands below run sequentially.

```sh
folder=ai/training/parallel/articles
for manifest in "$folder"/freeze.sha256 "$folder"/*/freeze.sha256 "$folder"/*/*/freeze.sha256
do
  sha256sum --check "$manifest"
done
base=ai.training.parallel.articles
python3 -m unittest \
  "$base.test_articles" "$base.test_positions" "$base.history.test_history" \
  "$base.literal.test_run" "$base.words.test_scan" "$base.test_diagnostics" \
  "$base.recheck.test_recheck" "$base.reciprocal.test_reciprocal" \
  "$base.feedback.test_feedback" "$base.live.test_live" \
  "$base.breadth.test_breadth" "$base.history.synthesis.test_project"

for split in dev test
do
  python3 -m "$base.origins" --split "$split"
  python3 -m "$base.history.run" --split "$split"
  python3 -m "$base.history.replay" --split "$split"
  python3 -m "$base.endings" --split "$split"
  python3 -m "$base.choices" --split "$split"
  python3 -m "$base.placements" --split "$split"
  python3 -m "$base.forecast" --split "$split"
  python3 -m "$base.literal.run" --split "$split"
  python3 -m "$base.literal.audit" --split "$split"
  python3 -m "$base.admit" --split "$split"
  python3 -m "$base.recheck.scan" --split "$split"
  python3 -m "$base.reciprocal.check" --split "$split"
  python3 -m "$base.feedback.revisit" --split "$split"

  python3 -m "$base.answers" --split "$split"
  python3 -m "$base.words.run" --split "$split"
  python3 -m "$base.evaluate" --split "$split"
  python3 -m "$base.issued" --split "$split"
  python3 -m "$base.exposure" --split "$split"
  python3 -m "$base.reciprocal.score" --split "$split"
  python3 -m "$base.feedback.score" --split "$split"
  python3 -m "$base.consistency" --split "$split"
done
python3 -m "$base.tables"
sha256sum --check "$folder/output.sha256"
```

The first group writes the actual predictions. The second accesses the author's
remaining positions and computes all comparisons. The
[earlier-paragraph analyses](history/README.md),
[construction from separate prior paragraphs](history/synthesis/README.md),
[direct observations](literal/README.md) and
[fixed-position check](breadth/README.md) have additional controls. Run that
last study before the [broader confirmation calculation](recheck/README.md). The
[feedback](feedback/README.md) and [reciprocal](reciprocal/README.md)
supplements are included in the commands above. Each has its own plan and record
of what was already known. The separate
[comparison of equal-width intervals](results/COMPONENTS.md) gives its own
replay commands for the extra paired counts and one further scan of unfamiliar
suggestions.

## Inspect a row

A cut counts the visible tokens in the current paragraph. Paragraph IDs are
zero-based and absolute within the split. The selected source's cut can differ
from the current one. The request file contains a visible prefix and the old row
split at its donor cut. The `.predictions` file includes the chosen source,
longest matched suffix, indicators for necessary transferred intervals and the
actual continuations. The `.evidence` file records changes and their training
witnesses in the same order. The `.complete` file gives whole endings
independently of the six-position test. The `.admitted` file records choices
informed by longer literal alignments.

This development example displays the recorded alternatives without reading the
author's ending.

```sh
python3 - <<'PY'
from ai.training.parallel.articles.forecast import forecasts
from ai.training.parallel.articles.origins import prompts

for request, result in zip(prompts("dev"), forecasts("dev"), strict=True):
    if request.key() == (1659822, 8):
        print(" ".join(request.old + request.tail))
        print(" ".join(request.start))
        for name in ("copy", "reuse", "agreement", "two"):
            print(name, " ".join(result.answers[name]))
        break
PY
```

## Compare the aggregates

[Counts](results/counts.tsv) gives a row for each group and measurement. `NA`
method cells indicate a different prediction horizon. A zero is an actual score.
The group article and paragraph counts refer to the entire group. `requests` is
the denominator for that specific measurement. All scoring here uses case
folding.

- `exact` compares six positions or the first End. `at1`, `at3` and `at6`
  require at least that many positions in the reference, counting End once. The
  `six_text` group excludes End from the six. `lexical` compares only alphabetic
  words when the reference contains at least two in the horizon.
- `complete` compares the independently generated whole paragraph remainders.
  `long` requires at least twelve hidden positions before End. `long_new` adds
  the whole-remainder novelty check.
- `screened` is the main group. `strict` extends the overlap screen to short
  rows embedded within longer training paragraphs. `first` keeps the first
  selected cut of a paragraph if it passes the screen. `lower5` and `lower12`
  are the visible lowercase criteria in the plan.
- `novel` and `new_whole` check respectively the clipped and complete author
  targets. `novel4` also requires at least four alphabetic words. `novel6`
  requires six actual positions. `new_join` checks the transition across the
  cut. The `two_origins` group requires two visible, necessary contributions to
  the original donor transfer. `selected_two_origins` applies that test to the
  agreement answer from its selected donor. `outside` requires a reciprocal
  change introducing a word absent from all visible text.
- `changed_*` groups condition on a particular change of answer, and `many`
  requires two or more matching donors. The longer and shorter-or-equal groups
  compare the training and prompt suffix widths.

[Paired comparisons](results/pairs.tsv) report which answers differ, how often
each alone succeeds and how that difference varies across articles. `minus_ten`
and `minus_best` are net recoveries remaining after removal. `mean_change` is
the mean of per-article differences in proportions. The six-position pair table
keeps group-wide article sizes for the sensitivity checks. In that table an
unavailable sixth position contributes no change to its article. Use the
`six_text` group to restrict the entire calculation to six actual tokens.
[Issued suggestions](results/issued.tsv) checks the reverse direction. It
includes the false proposals in the counts of unfamiliar material.

The word availability tables for [development](results/dev.exposure.tsv) and
[test](results/test.exposure.tsv) compare the same success counts with the
inventory of spellings supplied by each source.

## Method columns

| Methods                                                  | Interpretation                                                                                                                                     |
| -------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| `copy`, `columns`, `reuse`, `split`                      | Original donor, retaining its ending or transferring absolute positions, intervals, or intervals with equally long internal columns                |
| `direct`, `left`, `right`, `whole`                       | Transfer inside changed intervals by equal width, either edge, or the entire new interval                                                          |
| `projected`, `unmoved`, `reverse`                        | Rank internal placements using the new neighbors, the old neighbors or reversed new neighbors                                                      |
| `single`, `literal`, `transfer`                          | Longest suffix with one strongest source, or earlier paragraphs voting just by copying or just by transferring                                     |
| `count`, `agreement`                                     | Earlier paragraph votes over multiple proposals, with the latter also preferring distinct earlier endings                                          |
| `frequent`, `majority`                                   | One further change at the new origin if there is a unique leader or a strict majority, supported by two pages                                      |
| `mutual`, `two`, `sole`                                  | Check the old and new origins with no crossed placements. Require a strict majority on each side, add a second old witness, then require no rivals |
| `origin_two`                                             | Apply the two-page rule to the original donor alone                                                                                                |
| `greedy3`, `greedy12`, `whole3`, `whole12`               | Direct training controls, from the local or extended literal suffix                                                                                |
| `once`, `attested`                                       | Replace the agreement proposal with a uniquely supported alternative after the same suffix, using one or two independent pages                     |
| `length`, `confirmed`, `together`                        | Prefer a longer direct suffix, require confirmation, or combine that confirmation with the reciprocal rule                                         |
| `origin_copy`, `origin_moved`, `best_copy`, `best_moved` | Take the complete remainder from the original or strongest single source, copying it or transferring its intervals                                 |
| `vote_copy`, `vote_moved`, `vote_both`                   | Compare complete observed remainders, interval transfers, or both                                                                                  |

## Replay the readings

The [rubric](RUBRIC.md) accompanies the blinded reading. The original packets
include corpus text and can be recreated locally from the recorded proposals.
The [ratings](readings/) contain only identifiers and two integer scores.

```sh
base=ai.training.parallel.articles
python3 -m "$base.blind" --split test
cp ai/training/parallel/articles/readings/r*.tsv tmp/symbols/parallel-articles/blind/test/
sha256sum --check ai/training/parallel/articles/readings/packets.sha256
python3 -m "$base.blind" --split test --score
python3 -m "$base.readings.check" --split test --score
```

To collect new judgments, keep the mapping private and assign each `p0.jsonl`
through `p7.jsonl` to a different independent reader. A fresh reading can differ
from the published one.

## Check the original manifests

After all main forecasts, scoring and cross-checks, we removed one extra line
feed at the end of [index.hpp](index.hpp) to meet the repository's end-of-file
check. The preprocessed C++ sources before and after were byte-identical in all
four readers that use the header. The checkout hashes above reflect that
one-byte difference and the three references to the main manifest in
supplementary manifests. No plan or algorithm changed. Reconstruct the original
manifest digests without writing to the source tree.

```sh
python3 - <<'PYTHON'
from hashlib import sha256
from pathlib import Path

root = Path("ai/training/parallel/articles")
header = (root / "index.hpp").read_bytes()
main = (root / "freeze.sha256").read_bytes()

def digest(data):
    return sha256(data).hexdigest().encode()

original = main.replace(digest(header), digest(header + b"\n"))
assert digest(original) == b"68b63dd7d11c102d1dc839a9a3db49a973e151cd8d3ed2c4cbbc0d62eee171e2"
for folder, expected in {
    "feedback": b"f01222eece73f4fadc425ce6843d5409fe0db518bac33ff68fa44bd04d79d290",
    "recheck": b"84d2a83d5dae196202cda44c17abf1ccebe669fbbe68e8c5b2d7205bab8f4e04",
    "reciprocal": b"c332565c92af454d3914ee963209990328157a5f4711e2fe3c0ffa918ba1b521",
}.items():
    record = (root / folder / "freeze.sha256").read_bytes()
    assert digest(record.replace(digest(main), digest(original))) == expected
PYTHON
```
