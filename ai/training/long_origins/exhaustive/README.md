# What changes when we inspect every position?

In the [original study](../README.md), a writer could replace its local choice
when a longer Collection of words had no witness for that choice. We sampled at
most 1,024 positions per alignment. Does the advantage disappear when we check
the rest?

**The advantage over the local rule survives in books.** On the same 48,351
PG-19 openings it grows from 158 to 180 exact next tokens. On 25,727 interior
prompts it grows from 105 to 144. In WikiText-103, excluding prompts with
matching passages leaves **one** extra hit out of 8,614. The rule for keeping
the local choice also proves sensitive to the sample.

## Two ways more evidence can change a completion

Consider the ending “, as though he had at” from book `pg860`. Both counts favor
**first** after “he had at”. The sample can extend back through “though” and
still favors **first**. Checking all 6,009 occurrences allows two more
positions. Six paragraphs supply “as though he had at **last**”, four with the
preceding comma too. None supply **first** at that length. The writer now
chooses **last**, the author's word.

In book `pg55339`, a period has the most support after “what i mean”. Extend one
position to “-- what i mean”. Of 1,024 sampled occurrences of the shorter
phrase, three paragraphs supply “-- what i mean **is**” and none supply a period
there. The writer chooses **is**, as the author did. Checking all 10,618
occurrences finds **40** such paragraphs for **is** and **five** for a period.
With even one witness the rule keeps the period. Learning that an ending is
possible can cost a correct guess.

We chose these illustrations after examining the results. Both pass the
[passage screen](../README.md#how-much-depends-on-repeated-passages). The
commands below print the evidence for each.

## Hold the rules fixed

In [Similarity from Symbols](../../../symbols.md), positions are relative to an
origin. Here the missing next Mass is at zero. The last three visible Masses
occupy −3 through −1. We use their observed positions together and ask which
additional positions to their left hold in the same training paragraphs.

- **Local** (`nearest`) uses the
  [original rule](../README.md#a-test-of-mobility). Retrieve occurrences of the
  last three Masses together. If there are fewer than eight, add matches of the
  last two. If those also number fewer than eight, add matches of the final
  Mass. Remove duplicate positions. A common last Mass can require inspecting as
  many as 131,306,009 occurrences. Favor the next Mass whose second best
  supporting paragraph agrees at the most positions among the three.
- **Extend** (`run`) starts from exact matches of all three. Include one more
  position to the left while at least two training documents agree on a next
  Mass after the entire Collection. Choose the most widely attested qualifying
  continuation by distinct paragraph count on the longest successful extension.
  If none succeeds, keep the local choice.
- **Keep** (`veto`) keeps the local choice whenever even one witness at that
  longest extension permits it. Otherwise it takes the extended choice.
  **Reverse** and **Rotate** apply the same rule after reordering only the
  earlier words. They preserve the last three positions and the local evidence.

At each limit, every method draws from the same training occurrences. A hit
requires the actual case-folded next token, including punctuation or row End.
Unknown final Masses cause abstention and count as misses. We reused the
[original prompt lists](../README.md#how-we-chose-the-rule) and their training
indexes. This is a sensitivity check on known data. The [plan](plan.md) records
an exploratory count before we removed the cap at the shorter widths.

| Sample   | Limit |  Local | Extend |   Keep | Reverse | Rotate |
| -------- | ----: | -----: | -----: | -----: | ------: | -----: |
| Starts   | 1,024 | 12,746 | 12,775 | 12,904 |  12,642 | 12,670 |
| Starts   |   All | 12,796 | 12,835 | 12,976 |  12,618 | 12,688 |
| Interior | 1,024 |  6,235 |  6,295 |  6,340 |   6,205 |  6,195 |
| Interior |   All |  6,236 |  6,385 |  6,380 |   6,188 |  6,191 |
| Wiki     | 1,024 |  2,158 |  2,168 |  2,175 |   2,151 |  2,157 |
| Wiki     |   All |  2,168 |  2,193 |  2,192 |   2,161 |  2,165 |

With all positions, Keep beats Extend by 141 hits on Starts. In 5,894
disagreements, the local answer was right 962 times and the extended answer 821
times. Interior goes the other way by five hits (432 against 437 in 3,156
disagreements), as does Wiki by one (45 against 46 in 335). These narrow
reversals weaken the case for a general preference between the rules.

The following comparisons use **all** positions. A win corrects a local error. A
loss spoils a correct local answer. Prompts share books and articles, so we also
count the documents where Keep recovered more, the same or fewer targets.

| Sample   | Prompts | Changes | Wins | Losses | Alphabetic hits, Local → Keep | Documents better / tied / worse |
| -------- | ------: | ------: | ---: | -----: | ----------------------------- | ------------------------------- |
| Starts   |  48,351 |   3,595 |  518 |    338 | 8,587 → 8,769 of 38,321       | 36 / 13 / 9                     |
| Interior |  25,727 |   2,110 |  293 |    149 | 4,683 → 4,814 of 21,492       | 42 / 9 / 8                      |
| Wiki     |   8,960 |     277 |   48 |     24 | 1,700 → 1,720 of 7,496        | 20 / 28 / 11                    |

### What did the sample miss?

Removing the cap changes **both** the local answer and the evidence for its
replacement. On Starts, 23,922 prompts hit the cap. The local answer changes on
1,977. Of these, 898 used a shorter fallback. The fallback matters for absolute
accuracy. It accounts for 44 of Local's 50 extra hits. But 175 of Keep's 180
hits over the recomputed Local come from prompts that had enough matches at
width three.

After inspecting the first results we separated the 3,970 changes in Keep's
answer on Starts into four cases, taking the first applicable one.

| Difference when counting every position             | Changed answers | Sample hits → all hits on the **whole** group |
| --------------------------------------------------- | --------------: | --------------------------------------------: |
| A new local choice                                  |           1,881 |                            186 → 242 of 1,977 |
| Same local choice, longer accepted Collection       |           1,570 |                        1,512 → 1,528 of 6,081 |
| Same local choice and length, local choice restored |             420 |                                53 → 53 of 420 |
| Same local choice and length, different replacement |              99 |                                   7 → 7 of 99 |

Simply finding a previously missed witness for the local choice at fixed length
made no net difference here. It fixed 53 errors and created 53 others. The
[earlier audit](../README.md#why-keep-the-local-answer) found 765 missed
witnesses by holding the _sampled_ local choice and length fixed. Some of those
choices or lengths themselves change in a full count.

## Repeated passages

The [screen](../README.md#how-much-depends-on-repeated-passages) flags a
training paragraph when at least eight tokens surrounding the answer match,
including four immediately before and one immediately after. The answer itself
is masked. First we exclude flagged prompts. Separately we keep all prompts and
remove the implicated training paragraphs from the original alignments. Both
diagnostics use hidden right context. The primary comparisons above use only the
visible prefix.

| Sample   | Prompts kept when excluding matches |    Local → Keep | Gain | All prompts, matching sources withdrawn, Local → Keep | Gain |
| -------- | ----------------------------------: | --------------: | ---: | ----------------------------------------------------: | ---: |
| Starts   |                              46,353 | 12,057 → 12,162 | +105 |                                       12,766 → 12,888 | +122 |
| Interior |                              25,063 |   6,012 → 6,111 |  +99 |                                         6,229 → 6,350 | +121 |
| Wiki     |                               8,614 |   2,006 → 2,007 |   +1 |                                         2,131 → 2,135 |   +4 |

On Wiki, 23 of 24 net extra hits come from the 346 flagged prompts. On the
remaining prompts we see 25 wins and 24 losses. Leaving out any one article
gives a range of −2 to +2 net hits in this subset. The screen can flag a common
expression. Tightening the matching requirement to sixteen surrounding tokens
leaves 12 of the 24 extra hits outside the matches.

Requiring four available tokens on the right as well as passing the eight-token
screen leaves gains of 68, 76 and 1. For withdrawal we used the original lists
of 39,577 PG-19 and 1,752 Wiki training paragraphs. We held the choice of
alignment width fixed before deleting these sources. The original comparison
also shifted the deletions to other paragraphs with comparable evidence. Here we
report just the direct sensitivity to withdrawal.

The book results support using earlier positions to narrow the observed Mobility
of a Mass. A change that recovers the author's next token can still reuse a
common phrase. These tests leave open what the writer knows about Meaning and
whether it can sustain a longer continuation.

## Reproduce

First run the [original study and passage check](../README.md#reproduce). From
the repository root with Python 3.12 or newer, a POSIX system and `g++` with
C++20 support, run

```sh
python3 -m unittest ai.training.long_origins.exhaustive.test_count
python3 -m ai.training.long_origins.exhaustive.measure wiki pg19
python3 -m ai.training.long_origins.exhaustive.report
python3 -m ai.training.long_origins.exhaustive.trace
python3 -m ai.training.long_origins.exhaustive.trace starts 517
python3 -m ai.training.long_origins.exhaustive.trace interior 7629
```

The [counter](count.cpp) memory maps the
[training index](../../completion/index.py) and groups prompts by the shortest
alignment visited. That alignment contains every longer match. A tree shares the
count of earlier positions among prompts with the same ending. No target words
enter the counter. It makes a separate pass with the excluded paragraph numbers
for the withdrawal check. On this machine `measure` took about 11 minutes and
peaked at 16.1 GiB of resident memory including mapped files.

The [report](report.py) checks the sampled word or abstention on all five rules
against the original ledgers, then checks the screened totals and compares the
output with [results.tsv](results.tsv). All 415,190 sampled choices matched. Use
`--save` to replace the table.

In the table `width1` to `width3` identify the shortest alignment visited.
`triple_only` removes the limit only for prompts in `width3`. `capped` counts
prompts with more than 1,024 occurrences at the shortest width before removing
any rows. The change columns compare each rule with its own sampled result.
`deeper` counts longer accepted Collections. `wins` and `losses` compare Keep
with Local. `retain_wins` and `retain_losses` compare Keep with Extend.
`omit_min` and `omit_max` give the range of Keep's net gain over Local after
leaving out any one document.

The [trace](trace.py) uses the original Python procedure with both limits,
before and after withdrawal. With no arguments it checks the first 16 prompts at
each width in each sample with 1,025 through 16,384 available positions. The
optional argument is a zero-based prompt number. The direct Python trace is
limited to 100,000 positions per prompt to bound memory use.
