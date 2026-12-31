# Give the writer an opening and let it continue

[Study and rules](../README.md) · [Sampling plan](plan.md) ·
[Try a prompt](../live/README.md) ·
[New prompts and reader judgments](../prompts/README.md)

The writer saw earlier paragraphs of the article and the supplied part of this
paragraph. After the opening it saw only **its own continuation**. It could
stop, decline to write or continue to 36 positions. The index held 3.39 billion
training positions. The writer used the same [rules](../combined/plan.md)
throughout, including after mistakes.

## How much came back?

Each of 8,990 reserved articles in the random sample supplied one opening. Every
visible position in that article was equally eligible, including its last. The
table compares the combined rules with strong literal alignment in training.
Each writer takes up to six positions, then decides again.

| Exact positions required          | Openings with that much left | Combined | Literal | Gained | Lost |
| --------------------------------- | ---------------------------: | -------: | ------: | -----: | ---: |
| 6                                 |                        7,358 |      710 |     669 |     60 |   19 |
| 12                                |                        6,110 |      290 |     275 |     20 |    5 |
| 24                                |                        4,363 |      106 |      96 |     11 |    1 |
| 36                                |                        3,136 |       52 |      49 |      4 |    1 |
| Through 36 or correct earlier End |                        8,990 |    1,029 |   1,024 |     34 |   29 |

See [reserved outcomes](tables/test.outcomes.tsv) and
[paired changes](tables/test.pairs.tsv). The first four rows require actual
positions including any punctuation. The last row credits an earlier stop only
with exactly the right text and End. The writer is never told how much remains.
Every comparison includes refusals to write. The development sample got
[58 vs 59](tables/dev.outcomes.tsv) at 36, among 3,167 eligible openings. A
difference of three cases in the reserved sample gives little evidence about
long continuations.

**All 52 exact long answers came from paragraphs with a whole match or a
32-position training match.** The overlap check asks about the entire paragraph.
It cannot by itself identify the source of any particular answer. Removing those
paragraphs leaves 458 vs 419 exact sixes in 6,900 trials, 118 vs 107 exact
twelves in 5,727 trials and **zero for both** in 2,910 trials at 36. The
[full enumeration](../combined/chains/test.md) includes many overlapping
openings and found some rare exceptions. It gives long articles more weight.

**Deciding one position at a time** uses column votes instead of whole replies.
The combined writer got 3,947 of 8,990 first decisions right, counting End,
against 3,866 for the literal column rule. Continuing on their own replies gave
685 vs 647 exact sixes, 280 vs 269 exact twelves and 51 vs 49 at 36. Taking a
whole Collection can preserve later positions even when a different choice is
better at the first one.

## Where do the rules make different choices?

The [two other draws](plan.md#pick-openings-once) were deliberately selected on
disagreement, never on the answer. Each uses a separate set of articles. Keep
them separate from the random sample.

| Openings selected for         | Articles | Six correct, combined vs literal |    Twelve correct |      36 correct |
| ----------------------------- | -------: | -------------------------------: | ----------------: | --------------: |
| Different first replies       |    4,004 |               213 vs 70 of 3,492 | 90 vs 25 of 2,976 | 9 vs 3 of 1,512 |
| Changed by a confirmed return |    3,158 |               172 vs 34 of 2,940 | 42 vs 16 of 2,584 | 4 vs 4 of 1,527 |

The confirmed return places an earlier Collection where a different occupant
recurred in a training passage. Its initial advantage can disappear a few
choices later. See the
[worked example and counterexample](../returns/shorter/examples.md) and the
[test of how long to wait](../returns/shorter/results.md).

## Can we avoid a loop?

The [repetition trial](echo/plan.md) asked whether a six-position Collection had
recurred at the **same distance** in training or the visible article. If a
proposed second occurrence lacked that evidence, try the next acceptable reply.
When every alternative failed the check, keep the original. The comparison
called `never` rejects any repeat when another reply is available.

| Drafts containing a repeated six | Author | Original | Same distance | Reject any repeat |
| -------------------------------- | -----: | -------: | ------------: | ----------------: |
| Random                           |     20 |       83 |            38 |                36 |
| Disagreement                     |      5 |      221 |            34 |                30 |
| Confirmed return                 |     17 |      390 |            35 |                32 |

[These counts](echo/tables/test.outcomes.tsv) allow overlap. Comparing only the
length written by both writers, the distance rule removed 40, 141 and 326
repetitions respectively and added none. It also eliminated the measured
terminal cycles in these drafts. But the two ways of discouraging repeats
differed on just two, four and four drafts. Every one of the 51, 191 and 371
changes from the original occurred **after** a previous block had already
diverged from the author. [Paired counts](echo/tables/test.pairs.tsv) show why
literal agreement with the author cannot decide which of these changes improves
the writing. The planned [blind comparison](echo/reading/README.md) and
[separate scan of natural repeats](echo/natural/plan.md) remain incomplete. We
make no claim about how readable the changed passages were.

## What was checked?

We saved the [original drafts](tables/test.sha256) and
[repetition variants](echo/tables/test.sha256) before scoring.
[Trace replay](tables/test.checked.tsv) checked 177,672 drafts from eleven
writers and 2,259,415 decisions. When a prefix still matched the supplied
article we could also compare the decision to the full article ledger. Separate
[checks of unfamiliar prompts](../prompts/README.md) use agent judgments.
Scoring a sequence against the author here gives no credit to another acceptable
wording.

With the [shared inputs](../files.md) prepared, the commands from the repository
root are

```sh
for step in sample run score replay
do
  python3 -m "ai.training.prose.free.$step" test
done
python3 -m ai.training.prose.free.echo.run test
python3 -m ai.training.prose.free.echo.report test
```

To check the published aggregate counts without the corpus, run
`python3 -m ai.training.prose.verify_tables test`. The
[pause record](CHECKPOINT.md) covers separate reader assignments and uncompleted
follow-ups.
