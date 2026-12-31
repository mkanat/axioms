# The same word after the same beginning

Suppose a writer knows only that a target starts `if`. Its source starts
`if you`. Is it able to use the **following** source positions to decide which
word should come after `if`?

With the bsb to asv pair, these two requests got different correct first words.
We looked up [the recorded responses](../issued.sha256) after the main
experiment. The displayed endings are the writer's.

| Passage    | Source starts                  | Writer adds after `if`        | Reference continues           |
| ---------- | ------------------------------ | ----------------------------- | ----------------------------- |
| Job 22:23  | if you return to the almighty  | thou return to the almighty , | thou return to the almighty , |
| John 14:15 | if you love me , you will keep | ye love me , thou shalt       | ye love me , ye will          |

In each case the source at zero is `you` and the previous word in the opening is
`if`. At source +1, `return` gave `thou` from two of five eligible votes. In the
other case `love` gave `ye` from two of two. Both exchanges took one Mass and
wrote one Mass. A single-word substitution independent of context gave `thee`
both times. This observation does little to establish a general understanding of
singular and plural. In the second case, the same writer lost the distinction
just four positions later. We [tested ways to preserve it](../repeat/) by using
the earlier change as another origin.

## The comparison

Hold the source edition, target edition, entire target opening, same opening in
the source and following source word X fixed. Require two different source
continuations after X and different lexical answers in the references. Check the
recorded source cursor on every request. The difference can only come from what
follows X in the source, including its length. [These choices](plan.md) were
made while counting possible pairs after the main study. This is an exploratory
test of the
[paper's question about multiple Meanings](../../../../symbols.md#multiple-meanings).

| Cases                                              |   Pairs | Different answers | Both correct | Both reversed | Both sixes correct / possible |
| -------------------------------------------------- | ------: | ----------------: | -----------: | ------------: | ----------------------------: |
| All                                                | 178,496 |            49,698 |       32,573 |           459 |               2,226 / 178,341 |
| Both addresses clear                               |  91,979 |            23,080 |       14,740 |           274 |                  653 / 91,866 |
| Also both words absent from both sources           |   9,633 |             3,344 |          363 |            89 |                    56 / 9,617 |
| As above with at least two positions given         |   1,253 |               451 |           88 |            18 |                    18 / 1,237 |
| Instead require the same source token just after X |   1,613 |                74 |            9 |             6 |                     3 / 1,613 |

The **main screen** here is the 9,633 pairs in the third row. Clear means
neither verse failed the [prior overlap check](../results.md). Simply copying X
cannot be right on either. Applying a constant exchange for X, including an
exchange discovered by the writer's own alignment of the paired texts, cannot be
right on both. We checked that all applicable controls issued identical first
responses throughout.

| Writer on the main screen                                     | Different answers | Both correct | Both reversed | Both sixes correct |
| ------------------------------------------------------------- | ----------------: | -----------: | ------------: | -----------------: |
| Target edition with previous context and next source neighbor |             3,392 |            3 |            21 |                  0 |
| Literal alignments in training                                |             3,216 |          345 |            77 |                 44 |
| One realignment                                               |             3,339 |          358 |            89 |                 57 |
| Strong                                                        |             3,344 |          363 |            89 |                 56 |
| Allow a single eligible observation                           |             5,045 |          382 |           238 |                 18 |

Repeating the experiment after removing punctuation from training through test
yielded 428 pairs right and 75 reversed on 10,380 screened pairs. Both sixes
succeeded 21 times out of 10,270 eligible. On development, Strong gave just 34
pairs right and eight reversed in 7,105 screened pairs including punctuation.
The books and repeated wording make a large difference.

## How concentrated are the successes?

Take pairs from the main screen in a fixed digest order. Apply each row in the
following table separately.

| Retention rule                               | Pairs | Both correct | Both reversed |
| -------------------------------------------- | ----: | -----------: | ------------: |
| A passage only once per direction            | 1,715 |           34 |            11 |
| A passage only once across all directions    |   495 |            9 |             4 |
| One pair per X and unordered pair of answers | 2,479 |           14 |             1 |

A change spanning a longer Collection can supply different words even when the
source token at zero is unchanged. In 5,944 pairs both first proposals were
supported one-to-one exchanges, including possible cases of keeping the original
word. Strong got 64 pairs right and 22 reversed. If we require that both
decisions used columns reaching the first differing source position, this falls
to 32 right and 13 reversed in 1,450 opportunities.

Those 32 pairs involve **only three** spelling distinctions. Nineteen `saith` →
`said` or `says` comparisons share one occurrence in John 2:8. Eleven `you` →
`thou` or `ye` comparisons share the Job 22:23 example. Two compare `was` →
`hath` or `is` on the same addresses. See the
[list of all 32](results/test.examples.tsv). We have a test of context
dependence, with quite sparse evidence for a broad distinction of senses.

## Replay

Run the [primary forecasts](../reproduce.md) first. The following uses the
existing outputs and stages counts in `tmp/symbols/editions/write/senses/`.

```sh
for part in dev test
do
  python3 -m ai.training.editions.write.senses.examine "$part"
  python3 -m ai.training.editions.write.senses.examine "$part" --words-only
done
python3 -m ai.training.editions.write.compare ai/training/editions/write/senses/results/test.tsv
```

Each [test](results/test.tsv) and [words-only](results/test.words.tsv) row
identifies the direction, panel and writer. The `simple` and `reached` panels
are conditioned on the first proposals of Strong. Groups without any pairs do
not produce rows.
