# Three substitutions from a fixed book vocabulary

Applying all three substitutions without a grammar check gave **527 accepted
paragraphs in 600** (87.83%). The readers rejected 68 and left five uncertain.
Even the 50 triples rejected by both initial readers exceed the 5% failure
benchmark.

Most failures could already be seen in a single edit. Of the 68 failed triples,
63 had a failed single and two more had an uncertain single. **When all three
singles passed, 519 of 523 triples passed**, three failed and one was uncertain.
Checking singles here requires outside grammar judgments. The word map alone
cannot make that selection.

| Applied to each of 600 books  | Exact | Accepted alternative | Failed | Uncertain |
| ----------------------------- | ----: | -------------------: | -----: | --------: |
| No edits                      |   600 |                    0 |      0 |         0 |
| Three single edits separately |     0 |                1,709 |     85 |         6 |
| Three double edits separately |     0 |                1,653 |    138 |         9 |
| One triple                    |     0 |                  527 |     68 |         5 |

No selected row was skipped. Depending on the five unresolved triples, the
failure fraction is between 11.33% and 12.17%. The two initial readers agreed
decisively on 511 triple passes and 50 failures.

In `pg38189` paragraph 616, “each sheep” became “each cattle.” The other
changes, “winter” to “summer” and “food” to “bread”, could not repair this. In
`pg4692` paragraph 342, “two series” became “two collection.” All seven
judgments in each example were unanimous.

The map also paired “jumped” and “leaped.” Each direction appeared once. Every
variant passed both readers in `pg57199` paragraph 1272 and `pg27061`
paragraph 476.

## Did successful single changes break in combination?

Of the 523 titles with three passing singles, 515 passed every combination.
**Five had at least one failure and three remained unresolved** (0.96% to 1.53%
failures). The 1,569 doubles for those titles had 1,562 passes, four failures
and three uncertain. Among 525 titles with three passing doubles, three triples
failed and three were uncertain. Requiring all six simpler edits to pass left
517 titles, with one failed triple and one uncertain.

Only one of the 481 titles with unanimous decisions on all seven edits and three
passing singles had a combined failure. In `pg4347` paragraph 1203, “some way
off” became “some manner off.” Both readers assigned to that single accepted it.
A different pair rejected the same phrase after “sheep” changed to “cattle” **in
the next sentence**. Both cited the lack of a distance expression before “off.”
That explanation applies equally to the single. The discrepancy looks like
judgment noise.

The other four cases also warrant caution. Readers differed on omitted objects
after “completed” (`pg29207`, `pg40702`) and “respected” (`pg54807`), and on
article omission in a terse parliamentary report (`pg45094`). These counts give
little evidence of a new grammatical dependency. They cannot establish a
guarantee that acceptable edits compose.

As a diagnostic, allow a double or triple exactly when its component singles all
pass. Across 2,400 combined outputs this admitted 2,147 accepted, eight failed
and four unresolved outputs. The rule excluded 33 accepted, 198 failed and ten
unresolved outputs.

## Who judged?

Seven pairs of fresh GPT-6.2 Sol readers at high reasoning effort each saw one
change pattern per book. Independent readers saw entire paragraphs in shuffled
order with no original, sibling edit, source ID or method.
[Only grammar counted](../plan.md#reader-instructions). They agreed decisively
on 3,994 of 4,200 changed paragraphs. For the other 206, a fresh GPT-6.3 Astra
reader at medium reasoning effort per pair judged independently, without either
initial vote. Exact originals were accepted automatically, including any
original fragments or nonstandard forms. A changed paragraph could fail for a
preexisting issue.

## Which titles qualified?

Use the [606 reciprocal word pairs](../../scale/mutual.tsv) in both directions.
Each member uniquely maximized the other's fraction of shared joint positions in
the union. The two words shared at least 100 distinct immediate-neighbor pairs,
each witnessed around a word in one paragraph, and scored at least 0.10. The map
and position checks use exact tokens and case, through the entire paragraph
reaching 100 million training tokens (100,000,002 total). Each substitution
depends only on its source word.

The [plan](plan.md) selected a new slice of 2,000 PG-19 book IDs starting after
200 million tokens and disjoint from the preceding book tests. A title here
means one corpus book ID. Editions and related authors may recur. Among
2,743,963 paragraphs, 540,623 had 6–45 supplied tokens, an initial uppercase
character and final punctuation. Removing exact training matches and all
repetitions in this slice left 526,570.

We required three distinct mapped words, all replacement pairs unseen in
training at the signed distances they would occupy in this paragraph. In 1,736
titles at least one paragraph qualified. Requiring at least two changes to be
adjacent left 3,166 paragraphs in 1,063 titles. We took the first 600 titles in
the fixed digest order and selected one paragraph and triple per title by
closest spacing then shortest span, breaking ties by digest. This selects
positions using the paragraph while keeping the substitutes fixed.

The 1,800 edits used 770 directed changes from 516 distinct reciprocal pairs.
The 1,800 pairs of replacements imposed 1,754 distinct requirements for words in
a particular order at a particular distance. We checked them directly against
the training prefix. Only 13 of the 1,800 pairs had never shared a training
paragraph in either order. All 13 passed. The other 1,787 had occurred at
different separations or in the opposite order.

## How much could the test detect?

We judged the entire designated set of 600. These fractions describe those
paragraphs under the stated judgments. There is no sampling error within that
set. The cutoff of 5% corresponds to 30 failures. Reader disagreement and
uncertainty still matter.

For planning only, if titles were independent draws, an exact binomial test
against 5%, with 2.5% per tail, would reject at 19 or fewer or 42 or more
failures. Its power would be 99.9996% at 1% and 99.575% at 10%. For the
conditional question, 320 qualifying titles would give 99.46% and 92.30%
respectively. The census makes no independence assumption or inference to other
books.

## Reproduce

With [PG-19 prepared](../../../../corpus/README.md), run from the repository
root. The first command rebuilds [the selected positions](rows.tsv) and can be
skipped to replay the saved review.

```sh
python3 -m ai.training.mobility.transfer.compose.books.generate
python3 -m ai.training.mobility.transfer.compose.books.test_books
python3 -m ai.training.mobility.transfer.compose.books.run --prepare
python3 -m ai.training.mobility.transfer.compose.books.run
```

Each row records the PG-19 ID, zero-based paragraph and three token indices,
then a mask with bits 1, 2, 4 for pairs AB, AC, BC never seen in a training
paragraph in either order. The letter order is left to right. The `--prepare`
command writes the anonymous texts to `tmp/mobility-compose/books/`. Its
`manifest.tsv` maps the book and paragraph to the seven reader IDs in order A,
B, C, AB, AC, BC, ABC. ID `1a023` means item 23 in `1a.txt`. The
[ballots](votes.tsv) record both votes and, where needed, the review decision
and reason. P, F and U indicate pass, fail and uncertain.
