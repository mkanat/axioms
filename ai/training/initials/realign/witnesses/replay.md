# Replaying the boundary checks

Run at the repository root with Python 3.12 or later and a C++20 compiler. Use
the
[article split, location tables and overlap lists](../../../corpus/articles/README.md),
the [original windows and training list](../../README.md), and the
[proposed positions](../predict.py). These inputs describe the same prepared
articles. The scan takes one sequential pass through the paragraphs and uses a
single CPU. The independent check reads every line again.

## Literal evidence

```bash
set -euo pipefail
source_dir=ai/training/initials/realign/witnesses
work_dir=tmp/symbols/initial-realign/witnesses
module=ai.training.initials.realign.witnesses
mkdir -p "$work_dir"
sha256sum -c "$source_dir/before.sha256"
sha256sum -c "$source_dir/score.sha256"
sha256sum -c "$source_dir/sensitivity.sha256"
python3 -m unittest "$module.test_witnesses"
g++ -std=c++20 -O3 -Wall -Wextra -Werror \
  "$source_dir/boundaries.cpp" -o "$work_dir/boundaries"
for split in train dev test
do
  marks="$work_dir/$split.marked"
  if test -f "$marks"
  then
    "$work_dir/boundaries" < "tmp/symbols/articles/$split.txt" | cmp - "$marks"
  else
    "$work_dir/boundaries" < "tmp/symbols/articles/$split.txt" > "$marks"
  fi
done
python3 -m "$module.check" --scan train dev
python3 -c 'from ai.training.initials.realign.witnesses.check import check_scan; check_scan("test")'
```

The raw `.marked` files have no header. Their five tab-separated fields are the
paragraph number, the opening parenthesis column, the order (`reverse` or
`start`), the short spelling and the exact long spelling. Both coordinates start
at zero. The scan checks the two delimiters and the extent of each span. The
[independent replay](check.py) instead uses regular expressions on whole
paragraph strings and compares every output byte. A raw match can be unrelated
to the intended use of the letters. The test scan supplies checks for the
[parent expansion writer](../inverse.py). This boundary study uses only training
and development marks as witnesses.

## Labels and comparisons

```bash
for split in dev test
do
  python3 -m "$module.labels" "$split"
  python3 -m "$module.check" --labels "$split"
  python3 -m "$module.score" "$split"
  python3 -m "$module.sensitivity" "$split"
  python3 -m "$module.sources" "$split"
  python3 -m "$module.errors" "$split"
  for kind in coverage scores of sources errors
  do
    cmp "$source_dir/$split.$kind.tsv" "$work_dir/$split.$kind.tsv"
  done
done
sha256sum -c "$source_dir/results.sha256"
```

The `.labels.tsv` file stays with the corpus. The `row`, `column` and `page`
locate the query. The `source` identifies the split used as evidence. A
`channel` identifies the check. The `width` counts all tokens in the chosen
span. Subtract it from `column` to locate the long form. The `ref` coordinates
identify one witness and the `second` coordinates an independent page for Agree.
The `support_pages` field counts distinct sources for the chosen boundary, with
exactly the two exhibited sources counted for Agree. Labels, counts and
comparisons are written once. A rerun verifies equality and fails on any
difference.

The `.coverage.tsv` files give the eligible population, conflicts among widths,
unique labels, distinct short spelling and folded long form pairs, and counts
after excluding overlapping paragraphs and prior forward mentions. In the Agree
row `conflict` counts disagreements between individually unique labels. It
excludes cases with ambiguous support within either order.

The `.scores.tsv` and `.of.tsv` files report both sides of each comparison.
`a_right` and `b_right` count correct starts, `a_only` and `b_only` count paired
wins. `change_mask` includes internal differences with no change in the start.
`page_a` and `page_b` count query pages with a positive balance for either
choice. `pair_a` and `pair_b` do the same for distinct pairs of spellings. In
`.of.tsv`, `other` groups initials beginning with any letter except `O`. The two
`O` subgroups separate queries by whether the lowercase word `of` could start
any candidate.

The `.sources.tsv` files compare two independently derived label dictionaries.
Each row partitions all ambiguous starts into left alone, right alone, equal
widths, different widths and no result on either side. Start, Article and Body
each check uniqueness within their own source. An ambiguous Start may have a
unique label from Article and a different one from Body. These comparisons use
the [same title lookup](../assess.py) as the main study.

The retrospective `.errors.tsv` lists all Reverse queries where at least one of
Near, Of, Keep or Single missed. The method columns give the predicted widths.
`ref_row` and `ref_col` locate a matching training witness.

The [initial checksums](before.sha256) cover the pretest rules and label
construction. The [scoring checksum](score.sha256) precedes reading the first
development scores. The [additional checksums](sensitivity.sha256) document the
follow-up after development. Both plans precede access to the test articles for
this study.
