# When does a Collection call for a later word?

> The Allhighest Superdevil shrugged his Imperial

The most frequent continuation of `his Imperial` in our observation books was
`majesty` (48 of 124). The writer chose **shoulders**, exactly what followed in
pg46284, paragraph 657. The two words `Imperial shoulders` had never been
adjacent in those books.

The earlier Mass `shrugged` suggested a particular closing word. In 788 uses,
`shoulders` first appeared 657 times at +2, 35 times at +3 and three times at
+4. In the opposite direction there were only two first arrivals at those
distances or farther out to −9. Among the witnesses at +3 were
`shrugged his big shoulders` and `shrugged his heavy shoulders`.

At +3 the question is whether to close **now**. Of 127 opportunities still open,
35 closed there. Among the 84 with a letter-only last word, 32 closed. Among the
63 with a last word in the same [inferred role](roles.py) as `Imperial`, 29
closed. Only the last fraction beats 48/124. A split by frequency of use also
did, at 17/30. At another book's `to his imperial` the next word was `patron`.

**Earlier words helped, even across a changing interior.** The benefit was
concentrated in very few prompts and frequent closing words. Writing the next
two tokens improved. Getting the entire next six right remained rare.

Follow the same Collection [past its closing word](after/README.md),
[write six positions without corrections](open/README.md) or
[trace the cycles that result on longer runs](open/cycles/README.md).

## What counted as evidence?

We used the [paper's](../../symbols.md) positions of one Mass relative to
another, treating words and pairs as possible origins U. Keep marks and ignore
case. An interval `U G z` has an interior G of one to eight tokens. Let x be its
last token. Count the first appearance of z at each signed distance from U's
nearer edge. Count how often the next position is reached without an earlier z.
Thus `shrugged his shoulders` contributes evidence at +2 and leaves no
unfinished business at +3.

The [plan](plan.md), [writer](write.py) and [main scoring procedure](score.py)
were frozen in `a98705d` after development on 32 PG-19 books. The counting,
cutoffs and competition between columns are our choices. Two unusual
[bridge completions](../bridges/prefix/README.md) suggested this experiment.
There are no specified opening or closing words, grammatical labels or answer
choices.

- Observe B, the first 1,218 PG-19 training books, 100,039,482 tokens. Reserve
  the first and second groups of 256 later books in
  [digest order](population.py). Other studies used later books as witnesses. We
  read neither reserved panel for this experiment before fixing the procedure.
- The [passage screen](overlap.py) compares each reserved book against B, PG-19
  development and test books and all earlier reserved books. The first panel
  retained 238 books, 313,622 paragraphs and 20,024,273 tokens. The repeat
  retained 233 books, 263,532 paragraphs and 16,814,817 tokens.
- Take every paragraph prefix with at least four tokens whose last visible Mass
  x is a known alphabetic word. Retain at most the last ten tokens. The next
  token could be anything, including a mark, an unfamiliar word or paragraph
  End. We wrote both panels before reading results. Compare each rule against
  **Local**, the most frequent follower of the longest corroborated suffix of
  one to three tokens. See the plan for the exact witness and tie rules.

## How far did the closing word move?

The [broad search](discover.py) found 26,505 pairs of U and z. It required
arrival at +2…+9 at least three times as often as in reverse and on at least one
eighth of uses of U. At two or more distances, z had to have at least three
different preceding Masses and witnesses in three books. Requiring arrival on at
least **half** of uses left 2,336 pairs with 89 distinct z. Here are five
[observations](profile.py) from B.

| U        | z   | U uses | Reverse |     +2 |    +3 |    +4 |    +5 |    +6 |    +7 |  +8 |  +9 |
| -------- | --- | -----: | ------: | -----: | ----: | ----: | ----: | ----: | ----: | --: | --: |
| between  | and | 44,292 |   9,139 | 11,450 | 8,454 | 3,410 | 1,953 | 1,568 | 1,155 | 822 | 730 |
| either   | or  | 22,404 |   1,271 |  3,238 | 3,139 | 2,092 | 1,316 |   963 |   722 | 640 | 534 |
| not only | but | 13,215 |     408 |    381 | 1,354 | 1,503 | 1,554 | 1,306 | 1,118 | 951 | 784 |
| neither  | nor | 13,656 |     220 |  4,601 | 1,990 |   818 |   571 |   279 |   256 | 175 | 112 |
| enable   | to  |  2,342 |     190 |  1,541 |   419 |   127 |    75 |    47 |    33 |  14 |  16 |

Across the restricted pairs, always using each pair's most frequent distance
would miss **200,246 of 414,295** first arrivals. These are counts by pair. For
instance `between` and `between the` can report the same closing.

To use Mobility recursively, take all broad intervals and count how often each
interior word is the final Mass before a closing. For a proposed z remove all
intervals ending in z from this calculation. Split x's into those with a higher
final fraction than the remaining population and the rest. Recount the
opportunities and arrivals at U, z and d using this split. Fall back to unsplit
counts with insufficient evidence. **Firm** uses the half rule and requires at
least four arrivals and at least a quarter of current opportunities closing at
d. Its best fraction must beat Local. An already visible z in G disqualifies the
proposal.

## How often did this change a real completion?

| First position                                   | First panel |     Repeat |
| ------------------------------------------------ | ----------: | ---------: |
| All eligible requests                            |  15,590,054 | 13,126,892 |
| At least one restricted interval still open      |     390,189 |    337,122 |
| Firm proposal eligible before competition        |      75,432 |     64,400 |
| Stronger than Local, including the same spelling |      41,237 |     35,194 |
| Changed spelling                                 |      32,274 |     27,129 |
| Local correct on changed requests                |       4,230 |      3,424 |
| Firm correct on changed requests                 |       9,039 |      7,661 |
| Local correct on all requests                    |   3,353,459 |  2,831,096 |
| Firm correct on all requests                     |   3,358,268 |  2,835,333 |

Firm changed about **0.21%** of requests. Overall exact recovery rose from
21.510% to 21.541% and from 21.567% to 21.599%. On the very same changed
requests the simple +2 column from the penultimate Mass got 4,514 and 3,789
right. Letting that column compete with Local by fraction got 5,028 and 4,127.

Net extra exact matches over Local follow. Each rule gets all requests and can
overrule Local on its own set. In particular, the shorter and longer rules can
compete on overlapping prompts.

| Rule                                               | First panel |     Repeat |
| -------------------------------------------------- | ----------: | ---------: |
| Last word only                                     |    −730,642 |   −633,662 |
| Penultimate Mass at +2, competing                  |    −123,374 |   −105,924 |
| Broad discovery, unsplit                           |      −3,224 |     −2,706 |
| Broad discovery with final role                    |      −2,452 |     −1,752 |
| Restricted, unsplit                                |      +4,076 |     +3,541 |
| Restricted, only alphabetic x                      |      +4,068 |     +3,573 |
| Split by role at the **start** of the interior     |      +4,781 |     +4,136 |
| Borrow the final role of a neighbor by frequency   |      +4,377 |     +3,846 |
| Keep intervals ending in z when learning the role  |      +4,768 |     +4,206 |
| **Firm**, split by final role elsewhere            |  **+4,809** | **+4,237** |
| Split by at least 10,000 uses of x in B            |      +5,619 |     +4,991 |
| Firm, one-word origins alone                       |      +1,713 |     +1,443 |
| Firm, two-word origins alone                       |      +4,209 |     +3,711 |
| Firm, only +2                                      |      +3,568 |     +3,102 |
| Firm, only +3 through +9                           |      +1,975 |     +1,750 |
| Firm, allow an already visible z                   |      +3,054 |     +2,918 |
| Restricted unsplit, signs reflected                |     −15,625 |    −13,638 |
| Restricted unsplit, neighboring distance exchanged |        +996 |       +743 |

Learning the final role from other closings helped over an unsplit column. The
initial role did nearly as well, and the exposure control did better in both
panels. We cannot attribute all that improvement to a special ability to occupy
the final position. Nor does shared Mobility establish shared Meaning. The link
from `shrugged` to `shoulders` indicates one association worth investigating.

In 4,674 and 3,918 prompts the permissive rule would pick a z already inside G
**and different from x**. Respecting the first closing gave 751 and 575 hits
there. Ignoring it gave 97 and 105. This comparison excludes trivial immediate
repetitions.

## New interiors, new pairs and new distances

The [audit](traces.py) checks exact sequences in B after writing. These rows
overlap. Wins and losses count Firm alone and Local alone correct on changed
requests.

| Changed requests                | First N |  Wins | Losses | Repeat N |  Wins | Losses |
| ------------------------------- | ------: | ----: | -----: | -------: | ----: | -----: |
| U G z seen together             |   7,082 | 2,985 |  1,025 |    5,578 | 2,410 |    765 |
| U G seen, proposed U G z absent |   6,790 |   555 |    987 |    5,670 |   453 |    823 |
| U G absent                      |  18,402 | 5,499 |  2,218 |   15,881 | 4,798 |  1,836 |
| Proposed x z absent             |   2,090 |   504 |    243 |    1,720 |   497 |    197 |
| Proposed x z absent and d ≥ 3   |     628 |   112 |     87 |      492 |    96 |     63 |
| Any d ≥ 3                       |  10,988 | 2,751 |  1,413 |    9,451 | 2,370 |  1,143 |
| Any d ≥ 4                       |   2,552 |   464 |    339 |    2,310 |   414 |    289 |

A missing witness meant different things. An entirely unfamiliar U G gave the
interval room to help. When we had seen U G and it had **always continued
differently**, the proposed change cost hits in both panels.

- In pg38205, row 295, `enabled the students of economics and sociology` led to
  **to**, even though `sociology to` had no witness. From `enabled the` there
  were six closings among 17 opportunities at +6. Local favored a comma after
  `and sociology`, six of 19.
- In pg6943, row 726, `His high military talents enabled him , during` also led
  to **to**. Local correctly supplied `the`. The author actually continued
  `the memorable year 1715 , to`. Discovering a real association did not settle
  its timing.

Among all cases where the **actual** next word was known and alphabetic but x
followed by it was new, Firm recovered just 504 of 864,111 and 497 of 766,032.
Local could never be right in that slice. The simple +2 column recovered more,
3,551 and 3,147. It made 335,115 and 293,404 new proposals to do that, losing
67,418 and 57,081 Local hits. Requiring it to beat Local by fraction still cost
5,777 and 5,189 hits to gain 477 and 457.

Unfamiliar x is a separate test. Firm answered only 489 of 115,004 and 337 of
78,832 prompts, getting 242 and 190 right. The direct +2 column got 23,474 and
14,093 right there.

### What if the whole distance is new?

Firm itself always has witnesses at d. We hid d on both sides for discovery and
used raw counts at an exchanged neighboring distance. This avoids learning about
the hidden position from later first-arrival counts. The net change was −110 and
−6. Where the selected U and z had **literally never occurred at that
distance**, it gained 11 and lost 203, then gained 7 and lost 142. None of 111
and 60 proposals with both the distance and x z absent hit. Pooling other
distances under broad discovery also lost, 16 against 100 and 9 against 90 on
genuinely absent distances. The evidence supports changed interiors at witnessed
distances much better than arbitrary stretching.

### Keep the interior exactly fixed

For each changed proposal the [matcher](matches.py) sought the first eligible
position in another screened book with identical, fully known G and a different
word or pair in place of U. The choice used no following tokens. Compare the
same proposed spelling z at the two positions.

| Comparison                            | First N |  At U | Elsewhere | Repeat N |  At U | Elsewhere |
| ------------------------------------- | ------: | ----: | --------: | -------: | ----: | --------: |
| All matched                           |  29,059 | 8,249 |     1,101 |   24,185 | 6,928 |       668 |
| First use of each comparison position |  11,816 | 3,689 |       389 |   10,621 | 3,399 |       324 |
| d ≥ 4, identical input to Local       |     925 |   171 |        12 |      801 |   158 |        23 |

Changing which signed positions the writer uses changes its output directly.
These natural matches also differ in subject, book and potentially the entire
earlier paragraph. They cannot establish what the author would have written if
we had changed just U.

### Concentration and sensitivity

[By book](robust.py), Firm had a positive net in 215 and 209 books, negative in
13 and 16. Dropping the best single book leaves +4,695 and +4,132. Dropping the
best opening leaves +4,637 and +4,101. Keeping excluded books gives +5,169 and
+4,952. Counting just the first fully known U G z proposal per distinct triple
gives +4,584 and +4,142.

The closing **to** accounts for 1,520 and 1,307 net hits. Removing the three
largest contributors `and`, `of`, `to` leaves +1,295 and +1,277. On proposed new
x z alone, **nor** supplies 173 of 261 and 207 of 300 net hits. Removing the top
three there, `nor`, `and`, `to`, leaves **+3 and −1**. These are descriptive
removals after scoring. Some first pages included production credits. A further
check keeping only the middle 80% of each book by paragraph index gives +4,078
and +3,547 overall, +231 and +238 for new pairs.

## Can it keep writing?

Every emitted Mass becomes part of the next input. Firm may act again after each
generated word. After a mark we use Local. In pg47567, row 164,
`No matter whether he ate it` yielded `or not , and the other`. The reference
started `or not , no other bird`. At pg46284's `Imperial`, the continuation was
`shoulders , and the other ,`. The reference was `shoulders and called again :`
then End. The first choice can be quite specific even when the rest is
repetitive.

Exact matches from the very first new position through each horizon follow.
Matching an early End counts as a complete answer. Full rows require at least
six actual tokens ahead. Sample is every sixteenth request before excluding
unknown x.

| Panel and subset     |       N | Rule          |       1 |      2 |     3 |     6 |
| -------------------- | ------: | ------------- | ------: | -----: | ----: | ----: |
| First, changed       |  32,274 | Local         |   4,230 |    804 |   189 |    94 |
|                      |         | Firm once     |   9,039 |  1,815 |   154 |     8 |
|                      |         | Firm repeated |   9,039 |  1,816 |   154 |     8 |
| First, changed full  |  30,367 | Local         |   3,979 |    697 |    95 |     1 |
|                      |         | Firm repeated |   8,498 |  1,711 |   138 |     1 |
| Repeat, changed      |  27,129 | Local         |   3,424 |    693 |   159 |    58 |
|                      |         | Firm once     |   7,661 |  1,528 |   141 |     8 |
|                      |         | Firm repeated |   7,661 |  1,530 |   144 |     8 |
| Repeat, changed full |  25,551 | Local         |   3,255 |    621 |    99 |     0 |
|                      |         | Firm repeated |   7,198 |  1,444 |   133 |     2 |
| First, sample        | 974,487 | Local         | 209,946 | 41,201 | 8,786 | 2,468 |
|                      |         | Firm repeated | 210,257 | 41,273 | 8,785 | 2,459 |
| Repeat, sample       | 820,630 | Local         | 177,402 | 35,025 | 7,628 | 2,254 |
|                      |         | Firm repeated | 177,685 | 35,054 | 7,629 | 2,254 |

On proposed new x z, Firm reproduced the first two tokens 61 and 65 times, the
first three zero and four times. Reapplying Firm changed later output in only
120 and 136 of the first-step changes. Ordinary realignment retained very little
of the useful earlier structure.

## Reproduce

Use the [PG-19 preparation](../corpus/README.md) and
[B index](../bridges/prefix/index.py). From the repository root, with Python
3.12 or newer and g++ supporting C++20, run

```bash
sha256sum --check ai/training/interval_end/frozen.sha256
python3 -m unittest ai.training.interval_end.test_intervals
python3 -m ai.training.interval_end.collect
python3 -m ai.training.interval_end.discover
python3 -m ai.training.interval_end.profile
python3 -m ai.training.interval_end.roles
python3 -m ai.training.interval_end.write prompt he shrugged his Imperial
for panel in dev primary repeat; do
    python3 -m ai.training.interval_end.overlap "$panel"
    python3 -m ai.training.interval_end.write "$panel"
    python3 -m ai.training.interval_end.score "$panel"
    python3 -m ai.training.interval_end.traces "$panel"
    python3 -m ai.training.interval_end.matches "$panel"
    python3 -m ai.training.interval_end.robust "$panel"
    python3 -m ai.training.interval_end.robust "$panel" --direct
done
sha256sum --check ai/training/interval_end/results.sha256
```

The writer takes pretokenized words and marks. The local directory
`tmp/symbols/interval_end/` contains the training counts, predictions and
per-panel TSV files, including every changed Firm decision. Coordinates are
zero-based paragraph numbers and counts of visible tokens.
