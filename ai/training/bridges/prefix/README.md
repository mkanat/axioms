# What comes after two words never seen together?

Try this PG-19 opening from book pg10146, paragraph row 79 in the test file.

> all their lands in Minnesota, except a strip ten

In our [earlier experiment](../README.md), the uses of `ten` in short utterances
linked it with `five`. What is that worth when writing a new passage? The writer
can see those links and 1,218 training books. In neither source did `strip ten`
occur. Here are three of the possibilities it finds using the books.

| Next word | After ten | After a _ ten | After a strip five |
| --------- | --------: | ------------: | -----------------: |
| years     |     2,231 |            16 |                  0 |
| feet      |       447 |            18 |                  0 |
| miles     |       798 |            14 |                  1 |

Taking the most frequent continuation of `ten` gives **years**. Looking back
past the troublesome word to `a` gives **feet**. Counting each witness in the
middle column by itself and once for each witness in the last column gives
**miles**, with 14 × (1 + 1) against 18. The author did write `miles`.

The link did less for the rest. Our single witness in pg41235 concerned someone
focusing his glasses on a strip five miles away. The writer continued with
`miles from the house , so` from pg43816. The author wrote
`miles wide on each side of`. A good alignment on a unit of length leaves the
choice between distance and width open.

## What the writer saw

The [plan](plan.md), [writer](write.py) and first [scoring procedure](score.py)
were fixed in commit `71bb397` after development. The same documents have been
used in other experiments. We chose all eligible positions here, using only the
visible opening to decide eligibility. This is a test of a **particular kind**
of unfamiliar opening.

- A is the Tatoeba training text. B consists of the first 100,039,482 PG-19
  training tokens, ending at a book boundary. Fold case and keep punctuation and
  paragraph ends. Let `x` be one of the 1,640 words in the 410 groups
  [selected in A](../README.md). Write the opening as `V u x`.
- In 59 [screened test books](../../corpus/overlap.md), 82,955 paragraphs and
  4,330,861 tokens, there were 1,156,566 openings of at least four tokens ending
  with such an x and an alphabetic u. For **46,181** of them, the pair `u x` had
  never occurred in A or B. Keep at most the final ten positions. The writer
  sees no answer choices, future words or indication of how far the author
  continued.
- Write one position at a time, up to six. At each step the new Collection T
  already written must appear in full after x in B, except when explicitly
  borrowing the continuation of another word. Use the current T even if some
  earlier choice differed from the author's. End counts once.

**Last** aligns on `x T`. **Earlier** places an open position where u would have
been, then extends to the left through V, keeping the longest exact alignment
with some follower observed in at least two books. In that alignment take the
most frequent follower. If no extension qualifies, take Last. **Align** counts
direct and paired witnesses as in the example. Its last column uses `u y T` with
exactly the same extent of V, where y is the partner from A. We repeat the
experiment with each other member of the group, or pool all three columns.
**Swap** takes the continuation of `u y` alone where possible, using Earlier on
other prompts. See the plan for tie rules.

These are choices for using the [paper's](../../../symbols.md) signed positions,
changes of origin and Collections. The paper leaves open the rules for counting
and combining witnesses.

## How much did the earlier words contribute?

Exact matches from the very first new token through the indicated position
follow. Each column includes all authors' answers long enough to compare.
Stopping early fails if the author continued.

| Rule                                 | 1 of 46,181 | 2 of 46,155 | 3 of 45,290 | 6 of 42,625 |
| ------------------------------------ | ----------: | ----------: | ----------: | ----------: |
| Last                                 |       8,830 |       1,293 |         153 |           0 |
| Earlier with V reversed              |       8,040 |       1,160 |         143 |           0 |
| Earlier, keep Last if still possible |       9,149 |       1,456 |         192 |           0 |
| Earlier                              |       9,271 |       1,600 |         230 |           2 |
| Align                                |       9,285 |       1,606 |         233 |           2 |
| Align, other partners averaged       |       9,277 |       1,601 |         228 |           2 |
| Align, pooled                        |       9,296 |       1,609 |         231 |           2 |
| Swap                                 |       8,706 |       1,447 |         204 |           1 |

**The words on the far side of the hole helped.** Earlier changed the next token
16,135 times, correcting 2,169 answers and spoiling 1,728. It won in 39 books,
tied in three and lost in 17. Of the 441 net gains, 422 came on alphabetic
targets. Keeping just the first occurrence of each distinct `u x` in the test
books left 7,772 against 7,439 out of 38,701. The very same rules went from 312
to 335 on 2,051 Brown test openings, and from 836 to 837 on 5,916 WikiText test
openings. The size of the gain varies considerably.

Merely intersecting [separate positions](columns.py) worked poorly. The most
frequent spelling two places after u earned 3,344. Ranking by the product of
that count and the count directly after x earned 6,357. These two rules use Last
when there is no suitable evidence. Borrowing from `u y` with this product rule
as the fallback earned 6,042. The table above uses Earlier as the fallback for
Swap.

## Did we need this particular partner?

Align changed 258 first tokens relative to Earlier, fixing 42 and spoiling 28.
It won in 18 books, tied in 33 and lost in eight. On 37,919 alphabetic targets
the two tied at 6,602, with 18 gains and 18 losses. Of 36,618 openings with some
V retained, Align fixed 13 and spoiled six. On the rest it fixed 29 and
spoiled 22. Its small benefit divided equally between the two groups. There was
no net first-token gain over Earlier on either Brown or WikiText.

| Evidence in B                                                        | Openings | Earlier | Align | Other mean | Pooled |
| -------------------------------------------------------------------- | -------: | ------: | ----: | ---------: | -----: |
| Any of the three after u                                             |   10,241 |   2,112 | 2,126 |      2,118 |  2,137 |
| The selected y after u                                               |    6,042 |   1,233 | 1,247 |      1,232 |  1,246 |
| Same, plus both readers judged the original use interchangeable in A |    1,109 |     266 |   274 |        266 |    272 |
| All three after u                                                    |      799 |     156 |   158 |       157½ |    161 |

The middle rows give y an opportunity its rivals may lack. The last row gives
each an opportunity, though their witness counts still differ. These results
give little reason to choose the single proposed partner over the pool. The
grades on uses in A entered only the analysis.

## How much could we write this way?

The two exact six-token hits with Earlier both use familiar Collections.

| Test book | End of opening        | Next six tokens          |
| --------- | --------------------- | ------------------------ |
| pg3608    | suppose Snatchum took | it into his head to come |
| pg6412    | and father agrees     | with me that it will be  |

A [separate scan of the full text](checks/README.md) found just 272 of 42,625
such answers anywhere after x. It checked every source constraint on the saved
dev and test proposals for PG-19. For all twenty writers combined these checks
covered 1,287,980 proposals. The scan checks whether the proposals had a
witness, leaving the ranking to the writer.

For 3,305 first tokens other than End, the author gave x an entirely new
follower. Three more answers first placed x at End. Permitting the proposed
partner added only **four** possible first tokens and **zero** six-position
answers beyond the direct evidence. Swap obtained three of the four. Two were
`nor` after `neither following` and `neither ignored`, via `neither watching`
and `neither answered`. Other partners offered both too. Swap also gave up many
direct continuations. It made 485 first-token proposals that had never followed
x. This left plenty of room to write something different and very little to
recover the author's precise choice.

## Did the other endings make sense?

Two AI readers independently applied the [same rubric](rubric.md). Each saw the
opening and up to six more tokens, with no other proposal for that opening in
the same session. They could accept conventional language or an unfinished
phrase that might reasonably continue. Count a success only when **both**
accepted the whole displayed continuation as grammatical and plausible. Treat an
unusable opening as a failure. The readers share an underlying model and can
share errors.

We first sampled 120 distinct openings per comparison by a digest of book and
position, from cases where the writers differed anywhere. There were 32 reading
sessions, with 1,007 agreements on the four grades in 1,069 distinct displays.
The human author's actual text went through the same procedure.

| First writer | Second writer | All differences | First accepted | Second accepted | Author accepted |
| ------------ | ------------- | --------------: | -------------: | --------------: | --------------: |
| Earlier      | Last          |          28,701 |             59 |              52 |             118 |
| Align        | Earlier       |             296 |             60 |              47 |             119 |
| Swap         | Earlier       |           6,032 |             48 |              65 |             118 |

**Follow-up after that sample.** Would other partners give the same benefit? We
ran a fresh reading on **every** opening where Align, either alternative,
pooling or Earlier differed. Among 2,479 distinct displays, readers in 64 new
sessions agreed on 2,324 grades. Repeated displays within this second study
share a single pair of grades.

| Changed cases                | Number | Earlier | Align | First alternative | Second alternative | Pooled | Author |
| ---------------------------- | -----: | ------: | ----: | ----------------: | -----------------: | -----: | -----: |
| PG-19                        |    695 |     294 |   319 |               307 |                313 |    338 |    687 |
| PG-19 with all three after u |    140 |      56 |    58 |                60 |                 63 |     65 |    139 |
| Brown                        |     37 |      14 |    16 |                15 |                 13 |     16 |     35 |
| WikiText                     |     82 |      23 |    29 |                22 |                 24 |     31 |     80 |

On the 296 openings Align itself changed in PG-19, it earned 155 against 130 for
Earlier and 154 for pooling. This includes 62 against 50 on the 120 openings
from the first reading and 93 against 80 on the remaining 176. These independent
sessions sometimes changed the grades on the same displays. Across the 695,
looking at grammatical form alone gave 477 for Align and 475 for Earlier.
Requiring plausibility as well gave 71 gains and 46 losses. Omitting any one
book left a net gain of 19 to 33.

With these grades, identical answers cancel. The difference of 25 amounts to
**0.054 percentage points** across all 46,181 openings. Pooling gained 44. We
cannot estimate the absolute acceptance rates for all openings from readings
limited to disagreements. Local plausibility also says little about whether a
continuation preserves the author's intended Meaning.

## Reproduction

Prepare A, the PG-19 index, comparison groups and the earlier judgments as in
[the preceding study](../README.md). The other sources use the
[ordinary corpus preparation](../../corpus/README.md). Run from the repository
root. The trace accepts an opening with the same eligibility requirements, shows
counts and finds supporting passages.

```bash
python3 -m ai.training.bridges.prefix.index
python3 -m ai.training.bridges.prefix.columns
python3 -m ai.training.bridges.prefix.columns --split test
python3 -m ai.training.bridges.prefix.write
python3 -m ai.training.bridges.prefix.score
for corpus in pg19 brown wiki
do
    python3 -m ai.training.bridges.prefix.write --corpus "$corpus" --split test
    python3 -m ai.training.bridges.prefix.score --corpus "$corpus" --split test
done
sha256sum -c ai/training/bridges/prefix/predictions.sha256
python3 -m ai.training.bridges.prefix.checks.reach
python3 -m ai.training.bridges.prefix.checks.reach --split test --show-new
python3 -m ai.training.bridges.prefix.judge
python3 -m ai.training.bridges.prefix.review
python3 -m ai.training.bridges.prefix.trace 'all their lands in Minnesota, except a strip ten'
python3 -m unittest ai.training.bridges.prefix.test_prefix ai.training.bridges.prefix.test_judge ai.training.bridges.prefix.checks.test_reach
```

The [first reading](judge.py) and [follow-up](review.py) regenerate digests of
all displays and compare them to the [saved grades](grades.tsv) and
[second set](review.tsv). Their optional `--make` writes blinded packets.
`--gather` is for collecting new judgments in matching `.ratings` files and
would replace the corresponding grade file.
