# Repeating the page revision experiments

Run from the repository root. The [plan](plan.md),
[reading questions](rubric.md) and programs are covered by
[before.sha256](before.sha256). The [joint changes](joint.sha256) and
[recurrence screens](templates.sha256) have separate manifests. The unit tests
need no corpus files. The corpus runs use Python 3.14.11 and the standard
library. Python 3.12.13 reproduced the development pilot's proposed text and
evidence byte for byte with the unrelated-page comparison disabled. Removing
that table also left every development score outside the unrelated-page
comparisons and their exposure groups unchanged.

```bash
set -e
d=ai/training/revisions/reuse
m=ai.training.revisions.reuse
w=tmp/symbols/revisions/reuse
sha256sum -c --quiet "$d"/before.sha256 "$d"/joint.sha256 "$d"/templates.sha256
python3 -m unittest "$m".test_reuse "$m".test_joint "$m".test_templates
```

## Inputs

Use the tokenized 2023 [articles](../../corpus/articles/README.md), 2026
[paragraphs and overlap tables](../../corpus/links/README.md) and
[common page tables](../../corpus/revisions/README.md). Keep original row
numbers. The first two provide `.pages` and `.txt` files, the second also
`.repeats.tsv`, the third `.leads.tsv`, `.pairs.tsv` and `.dates.tsv`. We use
the paired and overlap files only on development and test. No language library,
network access or fit to previous answers is needed.

## Order of operations

```bash
python3 -m "$m".background

for sample in dev test reserve
do
  python3 -m "$m".issue "$sample"
  if [ "$sample" != reserve ]
  then
    python3 -m "$m".issue "$sample" --paired
  fi
  if [ "$sample" != test ]
  then
    python3 -m "$m".joint "$sample" issue
  fi
  python3 -m "$m".reveal "$sample"
  python3 -m "$m".depth "$sample" expose
  python3 -m "$m".depth "$sample" issue
  if [ "$sample" != reserve ]
  then
    python3 -m "$m".reveal "$sample" --paired
  fi
  python3 -m "$m".score "$sample"
  if [ "$sample" != reserve ]
  then
    python3 -m "$m".score "$sample" --paired
    python3 -m "$m".robust "$sample" paired
  fi
  python3 -m "$m".depth "$sample" score
  python3 -m "$m".robust "$sample" blind
  python3 -m "$m".robust "$sample" depth
  python3 -m "$m".audit "$sample"
  python3 -m "$m".templates "$sample"
  if [ "$sample" != test ]
  then
    python3 -m "$m".joint "$sample" score
  fi
done
python3 -m "$m".reading prepare
python3 -m "$m".reading score
```

The background table comes solely from the training pages outside the reserve. A
pilot can run without it. Add `--pilot` to `issue dev`, `reveal dev` and
`score dev`, substitute `pilot` for `dev` with `depth`, `robust` and `audit`,
and skip joint changes, template checks and the test reading. That pilot has no
unrelated-page votes.

[Issuance](issue.py) preserves the entire old body plus sparse decisions.
[Reveal](reveal.py) spools the corresponding reference articles separately. For
the [six-row experiment](depth.py), `expose` extracts only the visible prefix
from this spool. The next `issue` consumes that prefix and the original ledger.
Each stage records the SHA-256 of uncompressed records and checks each shard on
reading. `truth.txt` and `visible.txt` may include additional 2026 pages with no
2023 counterpart. The relevant question counts come from `issued.txt` and
`depth.txt`. The [independent check](audit.py) reconstructs the
single-introduction proposals and two-use decisions with explicit positions and
compares their totals against the scoring tables.

In development we added the [joint](joint.md) and [template](templates.md)
comparisons after inspecting the errors. Both use the same original output. The
commands above repeat them for the designated splits.

[Reading](reading.py) regenerates two question files in `$w/test.blind`. The two
response files `votes.a.txt` and `votes.b.txt` are inputs to `score`. The
[reading stage](CHECKPOINT.md) is pending. A new reader should see only the
[rubric](rubric.md) and one question file, each card in full. The two orders and
orientations differ.

## Comparing results

```bash
sha256sum -c --quiet "$d"/results.sha256
sha256sum -c --quiet "$d"/inputs.sha256
for file in "$d"/results/*/*
do
  cmp "$file" "$w/$(basename "$(dirname "$file")")/$(basename "$file")"
done
```

Inspect two recurrent changes in the reserve with the following additional
command. A line gives the distinct edits used within one paragraph, its
individual outcome and the number of such paragraphs.

```sh
awk -F '\t' '$2 == "Draft → draft" || $2 == "Entry Draft → entry draft"' "$w"/reserve.blind/spelling.tsv
```

The comparisons include the raw integer tables and the ledger digests. Keep full
text, card excerpts and the list of edit strings in the ignored working
directory. Programs can reproduce them there.

- `totals.tsv` counts all questions. `places` counts candidate positions,
  `candidate_rows` their paragraphs and `candidates` their pages.
- `rows.tsv` gives the page and paragraph counts **changed** by each rule,
  capped gains and losses, pages up and down and largest page differences
  against copying. `correct` includes unchanged answers. `win`, `lose`, `both`
  and `neither` check individual outputs without a shared quota. `above_signed`
  and `below_signed` compare page totals with Signed.
- `depth.tsv` gives corresponding totals on pages with six visible rows.
  `pairings` counts the visible pairs used by the alignment procedure. `above`
  and `below` compare with `aligned_extend`.
- `influence.*.tsv` compares exact matches on the same pages, taking differences
  before averaging or deleting favorable pages. `all_first` retains the first
  changed **paragraph** per article. `clear` removes references found in
  previous sources or revealed text. `clear_first` does both. The
  single-introduction and paired contrasts omit pages without any proposals
  because they contribute zero to both sides. Use the denominators in
  `totals.tsv`, or `depth.tsv` for the six-row study. The separate rule `first`
  in `rows.tsv` changes the first proposed **site** in each applicable
  paragraph.
- `parts.tsv` gives overlapping groups of **individual** paragraph changes.
  `local.tsv` scores the target word interval and its immediate surroundings.
  `competition.tsv` compares three alternatives at one occurrence, retaining
  indeterminate cases. In `parts.tsv`, `fresh_on_page` requires the old
  paragraph to occur once in the supplied old body and differ from the old
  introduction. The proposed paragraph must be absent from the whole old body,
  the introductions and any new paragraphs already revealed.
- `choices.tsv` gives comparisons with one change and one retention. `first`
  takes at most one per page. `by_relation` allows one per page and exchange.
  `WW` through `LL` cross the difference method (first letter) with the
  indicated alternative (second), including ties. `d_` comparisons use all
  earlier new uses of X and Y. `signed` here measures agreement with one witness
  before any other requirements.
- `review.tsv` puts the actual change first on mixed cards and reverses the
  readers' choices accordingly. `review_pairs.tsv` scores the resulting
  preferences on mixed cards, with `Y` ranked above `?` above `N`.
