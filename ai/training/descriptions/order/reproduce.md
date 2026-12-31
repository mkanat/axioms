# Reproducing the ordering studies

Use Python 3.13.15 and a C++20 compiler. The final runs use g++ 16.2.1 on Linux.
The writers use only the standard libraries. Start at the repository root with
the [paired rows](../../corpus/descriptions/) prepared. Leave test files
unopened for a fresh study until all decisions are fixed.

The first development runs used Python 3.14.11. The
[omission plan](delete/plan.md) specified 3.13. Repeating preparation with
3.13.15 left all 6,263,048 teaching and supplemental rows, all order requests
and all omission draws byte-identical. One occurrence in a paragraph changed at
development ordinal 69,070. Case folding retained U+A7DA on 3.13 and gave U+A7DB
on 3.14. Replaying the omission writer with 3.13 gave byte-identical spelling
proposals, order requests, winning orders, pointers and score tables. Use the
pinned version to reproduce the [input checksums](delete/prepared.sha256).

## Development

The commands below include the [missing word study](delete/). Compiling the
writers in temporary directories leaves no installed binaries.

```bash
module=ai.training.descriptions.order
order_python=$(uv python find 3.13.15)
dir=ai/training/descriptions/order
sha256sum --check "$dir/before.sha256" "$dir/delete/before.sha256"
"$order_python" -m unittest "$module.test_order" "$module.delete.test_delete" "$module.delete.test_pairs" "$module.delete.test_reserve" "$module.delete.test_words"
"$order_python" -m "$module.prepare" train
"$order_python" -m "$module.prepare" dev
"$order_python" -m "$module.write" dev
"$order_python" -m "$module.score" dev
"$order_python" -m "$module.projection" dev
"$order_python" -m "$module.audit" dev
"$order_python" -m "$module.delete.prepare" dev
"$order_python" -m "$module.delete.write" dev
"$order_python" -m "$module.delete.score" dev
"$order_python" -m "$module.delete.audit" dev
"$order_python" -m "$module.delete.pairs" dev
"$order_python" -m "$module.delete.words" dev
"$order_python" -m "$module.invariants" dev
```

The first training command prepares three separate projections. Teachers see
5,010,254 complete pairs. An extra file has 1,252,794 more, to restore the whole
training split later. The reserved file contains only eligible ordering problems
among the extra rows, excluding repeated entities. The development writers above
never open either later file. The omission scorer needs the saved ordinary
answers to check for exact agreement on identical requests.

## Reserved comparisons

The original plan and question generator were recorded in
[source.sha256](source.sha256). The full [ordering](before.sha256) and
[deletion](delete/before.sha256) checksums cover decisions before opening the
reserve. Now check every projection, then ask both order questions on the same
contrasts.

```bash
"$order_python" -m "$module.projection" train
"$order_python" -m "$module.prepare" reserve
"$order_python" -m "$module.projection" reserve
"$order_python" -m "$module.write" reserve
"$order_python" -m "$module.score" reserve
"$order_python" -m "$module.audit" reserve
```

The [supplemental contrasts](delete/reserve.md) were added after the preceding
exercise. Their input selection depends on the original order comparison, which
supplies the ordinals to exclude.

```bash
sha256sum --check "$dir/delete/pairs.before.sha256" "$dir/delete/words.before.sha256" "$dir/delete/reserve.before.sha256"
"$order_python" -m "$module.delete.reserve"
"$order_python" -m "$module.delete.contrast" write
"$order_python" -m "$module.delete.contrast" score
"$order_python" -m "$module.delete.contrast" audit
"$order_python" -m "$module.invariants" reserve
```

## All teaching examples

For the full development replay, use the exact development requests above. For
the shared test the first two commands require the corresponding
[corpus files](../../corpus/descriptions/files.md).

```bash
"$order_python" -m "$module.prepare" test
"$order_python" -m "$module.delete.prepare" test
"$order_python" -m "$module.projection" test
for study in dev-full test
do
  "$order_python" -m "$module.write" "$study"
  "$order_python" -m "$module.score" "$study"
  "$order_python" -m "$module.audit" "$study"
  "$order_python" -m "$module.delete.write" "$study"
  "$order_python" -m "$module.delete.score" "$study"
  "$order_python" -m "$module.delete.audit" "$study"
  "$order_python" -m "$module.delete.pairs" "$study"
  "$order_python" -m "$module.delete.words" "$study"
  "$order_python" -m "$module.invariants" "$study"
done
sha256sum --check "$dir/prepared.sha256" "$dir/delete/prepared.sha256"
```

## What each process receives

Data live under `tmp/symbols/descriptions/order/`, with the omission study in
its `delete/` subdirectory.

- [Question preparation](prepare.py) alone needs both rows. Every training line
  gives one ordered short row and the first and last positions of each of its
  Masses in the paragraph, one-based. Two zeros mean absence. Sorting the Masses
  and carrying their positions with them gives a request in `.asks`. The `.gold`
  answers are separate.
- The [writer](write.cpp) reads these requests and the specified training
  projections. It computes counts only for spellings and Collections a request
  could possibly use. It enumerates each different order and writes the set of
  winning ranks for each rule to `.open`. Ranks start at zero in sorted order.
  An asterisk denotes every rank, a dash the empty set. After all open orders
  are saved, a separate invocation sees two sorted alternatives in `.rivals` for
  matched contrasts and writes `.two` answers. Training tables for both
  questions are reconstructed independently.
- [Scoring](score.py) joins these replies to the recorded answers. It checks
  that the observed complete rows agree between the two requests with an
  identical multiset, and that readers using only the bag always give the same
  answer. [Rank recovery](ranking.py) uses multiplicities in each remaining
  suffix. [An independent check](audit.py) constructs the sorted list of
  distinct permutations directly on a sample and reconstructs all winners from
  literal spellings. [Projection verification](projection.py) checks the
  complete question set and every measured position against the original inputs.
- The [omission writer](delete/write.py) has a different input, the reduced
  multiset and the whole paragraph. It writes `.proposed`, adds each chosen Mass
  back into the multiset and writes one anonymous question per distinct result
  to `.orders`. A pass has pointer zero. A single possible order made of
  repeated identical tokens has pointer −1. Each other pointer goes to one line
  of `.orders` counting from one. The original C++ writer produces `.ordered`
  choices on exactly these questions. No order proposals from other runs are
  read. The [omission scorer](delete/score.py) checks each completed question
  against its proposed Mass. When that Mass is correct, it also requires every
  winning set to be byte-identical to the ordinary writer's answer. The
  [independent omission check](delete/audit.py) reconstructs a sample of those
  spelling decisions separately.

## Reading the result files

[Complete consistency checks](invariants.py) need no references. Without
directional votes, an earlier complete row always attains the maximum possible
number of known pairs and triples. If at least one such order is available, the
direct decision also selects a most frequent complete row. If none is available
they all have zero whole observations. Thus `literal`, putting complete counts
first, and `direct`, putting them after known triples and pairs, are exactly
equivalent. We check their winning sets on every request. We also check that
reflecting a paragraph with no strict direction changes no vote, that ordinary
requests repeated in the matched comparison get identical answers, and that a
missing origin or failed transfer gives the specified fallback.

The `.score.tsv` files give **numerator totals**. Divide credit by requests to
get a proportion. `possible` counts all distinct orders considered before any
two-choice restriction. `chance` sums the reciprocal counts per question, or one
half per two-choice question. `first` counts exact first choices, `ties` the
questions with more than one winner. `joint_changed` compares winning sets. A
gain or loss means that the conditional rule received more or less credit than
the row's comparison on that request.

The `.paired.tsv` tables count matched **pairs** of requests. Their last column
sums the shared credit for the recorded assignments minus the credit for
exchanging the two paragraph assignments. A pair can contribute between −2 and
+2. The three preceding columns count positive, negative and zero differences.

In the omission `.score.tsv`, `signed_possible` counts opportunities for the
original signed rule, including every literal filling. Other rules can exceed
this count. `all_given_joint_first` gives the ordinary result with every word
supplied. `available` counts nonempty proposals, `mass` the correct ones, and
`ties` the decisions with tied spellings. `joint_first` and `short_first` count
complete responses using the first selected order. The signed, combined and
generic gain and loss columns compare the stated method with the method on that
row, on the same requests. The two shared credit columns divide credit among
tied **orders** after selecting one spelling.
