# Which endings could the writer have reached?

On the [PG-19 test](../plan.md), only **272 of 42,625** six-position answers had
ever followed the prompt's final word in B. Allowing any of its three partners
supplied no additional answers at this length. A much looser condition supplied
three.

These are **ceilings**. We look for the author's answer after the writer has
finished. A single passage must support the entire answer, including End if
present. The writer still has to choose among the possible answers one position
at a time. A target enters a row only if the paragraph has at least that many
remaining positions, counting End once. Repeated prompts count separately.

## Which passages supply answers?

The prompt ends in `u x`, a pair never seen together in that order in A or B.
Let `T` be the next one, two, three or six positions. The column **x** counts
prompts with a witness for `x T` in B. **Two books** requires such a witness in
two different B books. That extra condition serves as a check on repetition.
Earlier's two-book rule concerns the choice of how far to look back and does not
require the winning sequence to appear twice.

The learned partner of x is y. **Active** means B contains `u y`. **Active x**
counts active prompts where `x T` is also available. **Donor** counts those with
`u y T`. Swap uses the donor whenever active and falls back to Earlier
otherwise. Its ceiling is therefore **x − Active x + Donor**. **Pooled** applies
that same rule to all three partners together.

| Split | Steps | Targets |      x | Two books | Active | Active x | Donor |   Swap | Pooled |
| ----- | ----: | ------: | -----: | --------: | -----: | -------: | ----: | -----: | -----: |
| Dev   |     1 |  18,218 | 16,987 |    16,555 |  2,543 |    2,383 |   359 | 14,963 | 13,683 |
| Dev   |     2 |  18,216 | 12,005 |    10,606 |  2,543 |    1,661 |    32 | 10,376 |  9,347 |
| Dev   |     3 |  17,971 |  5,503 |     4,112 |  2,522 |      771 |     4 |  4,736 |  4,283 |
| Dev   |     6 |  17,088 |    106 |        32 |  2,413 |       18 |     0 |     88 |     86 |
| Test  |     1 |  46,181 | 42,873 |    41,637 |  6,042 |    5,652 |   900 | 38,121 | 35,083 |
| Test  |     2 |  46,155 | 30,467 |    27,047 |  6,040 |    4,058 |    95 | 26,504 | 23,954 |
| Test  |     3 |  45,290 | 14,228 |    10,638 |  5,924 |    1,941 |    16 | 12,303 | 11,136 |
| Test  |     6 |  42,625 |    272 |        97 |  5,499 |       38 |     0 |    234 |    215 |

## What could a second source add?

Suppose we could choose either source with full knowledge of the answer. Each
**Extra** column counts targets absent after x but available from the indicated
source. **Any** admits `u y T` for any partner. **Gap** admits `u _ T` where the
intervening position can contain any one actual token, including punctuation, in
the same paragraph. Each row counts a prompt at most once per column.

| Split | Steps | Extra learned |   Any | Extra any |    Gap | Extra gap |
| ----- | ----: | ------------: | ----: | --------: | -----: | --------: |
| Dev   |     1 |             1 |   658 |         5 |  9,346 |       200 |
| Dev   |     2 |             0 |    68 |         2 |  2,762 |       394 |
| Dev   |     3 |             0 |    10 |         1 |    460 |       191 |
| Dev   |     6 |             0 |     0 |         0 |      1 |         1 |
| Test  |     1 |             4 | 1,739 |         9 | 22,503 |       420 |
| Test  |     2 |             3 |   185 |        10 |  6,749 |       804 |
| Test  |     3 |             1 |    25 |         3 |  1,159 |       439 |
| Test  |     6 |             0 |     0 |         0 |      4 |         3 |

At one step 896 of the 900 reachable donor answers had already followed x.
Forcing the donor therefore gave up 4,756 answers and made just four newly
possible. Of those four, Swap got three right. After `neither following` and
`neither ignored`, it supplied `nor` from `neither watching` and
`neither answered`. Both also had a successful alternative donor. After
`has arrive` it supplied an apostrophe from `has return`. It missed `artistic`
after `possessing enough`. At two positions it obtained one of the three extra
answers, `are !` after `fools boys` via `fools girls`. It missed the one extra
three-position answer. Pooling recovered six, one and zero of its extra answers
at these lengths.

Swap made many more new proposals. At 485 of its 6,042 active test prompts, its
own first position had never followed x. At 5,794, its complete proposal had
never followed x. A proposal ends after six positions or an earlier End. An
exact match is only one measure of whether a new proposal makes sense.

## Reproduction

After running the [writer](../write.py) for each split, run from the repository
root. The tests use a small artificial corpus.

```bash
python3 -m ai.training.bridges.prefix.checks.reach
python3 -m ai.training.bridges.prefix.checks.reach --split test --show-new
python3 -m unittest ai.training.bridges.prefix.checks.test_reach
```

The [scan](reach.py) reuses the [requests](../requests.py), the fixed sets and
the writer's spelling table. It counts the requested strings directly in
case-folded, tokenized text with two prefix trees, one literal and one allowing
the single gap. It reads complete paragraphs and stops after the first book
reaching the 100-million-token budget, book 1,218 at 100,039,482 tokens. It
checks every training row against its book ID and every book against its listed
size. A separate scan rules out any `u x` in A.

For each prompt it checks all three `u y` counts and the absence of `u x` in B.
It also requires a single complete witness for each saved output after x, or
after one permitted `u y` when borrowing. It checks that an inactive Swap
reproduces Earlier. All 364,360 development and 923,620 test outputs passed.
This check establishes the source of each proposal. It does not rerun the
writer's choice among available proposals.

The report gives totals for the unions as `either`, `either_any` and
`either_gap`. Subtract `x` from each to get the three extra counts. `new_hit`
and `new_hit_all` count recoveries of answers absent after x by Swap with the
learned donor and all donors respectively. With `--show-new` each additional
opportunity for the learned donor gets its own line showing the book, zero-based
paragraph row and final prompt position, `u x`, y, target and result.
