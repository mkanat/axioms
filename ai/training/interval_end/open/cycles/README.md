# When the next words have to repeat

> During the winter months he was satisfied to go to school

On this development prompt from pg37833, paragraph 18, the
[open writer](../README.md) started with `, and the other , and the other`. It
would continue those four tokens forever.

The [writer](proof.py) remembers at most 15 tokens. A repeated **whole input**
implies the same next decision, then the same subsequent input. Here one visit
follows the other by four positions. This proves the cycle. We can examine the
writer's own choices before presenting them. Could we realign on a slightly
different Collection when we see this coming?

Take the earliest point with a full turn C already visible and an endlessly
periodic future. On the example that is just after the first `, and the other`.
The [paper](../../../../symbols.md) lets us treat C as a single origin. Here are
the +1 columns of several possible origins in B.

| Origin                   | Most frequent next Mass | Hits | Observations |
| ------------------------ | ----------------------- | ---: | -----------: |
| `, and the other`        | `,`                     |   64 |        1,607 |
| `school , and the other` | —                       |    0 |            0 |
| `other , and the other`  | `the`                   |    1 |            1 |
| `and the other ,`        | `the`                   |   14 |          165 |
| `, and the other ,`      | `from`                  |    5 |           64 |

Require eight observations and a winner in two books. The first three alignments
keep us in the cycle. Moving one position forward allows a change. With four
Masses, the writer now gives `, and the other , the two men , and the other`.
With five, it gives
`, and the other , from the first , and then , as the case may be , and the other`.
**Both changes return to the same cycle.**

## Procedure

The [plan](plan.md) and [frozen files](frozen.sha256) preceded the two new
panels. All observations come from B, the original 100,039,482 tokens in 1,218
PG-19 books. The [screen](survey.py) kept 222 and 213 books from the next two
groups of 256 books in the original digest order. The
[earlier passage experiment](../../../passages/scale/steps/README.md) increased
the number of origins for all decisions. Here we change at most one decision per
prompt, after proving a cycle, and resume the original Joint writer. There is no
ban on repetition.

- **Cycle** takes C as an origin. Keep Joint without sufficient support.
- **Before** also matches the Mass just before C. **Inside** substitutes the
  last Mass of C as the predecessor, as on the next turn around. Both fall back
  to Cycle.
- When Cycle would continue repeating, **Shift** advances one position and tries
  the same width again. **After** keeps one extra Mass, matching the entire C
  followed by the next token. Fall back to Shift without support.
- **End** forces a paragraph boundary at the first decision point. **Refuse**
  leaves the rest unanswered. These two controls always stop. Every other method
  can still reach End, repeat the same cycle, get into a different one or reach
  the 64-token limit unresolved.

## How often would a writer repeat forever?

The seventh and eighth panels had 15,562,853 and 15,115,988 paragraph prefixes
of at least four tokens, including marks and unfamiliar spellings. Number these
from one in each book and use requests 1, 65, 129 and so on. This gave **243,275
and 236,291** prompts respectively.

| Writer          | Seventh cycles | Seventh Ends | Eighth cycles | Eighth Ends |
| --------------- | -------------: | -----------: | ------------: | ----------: |
| Local           |        192,701 |       49,908 |       187,598 |      48,197 |
| Pending and Now |        192,701 |       49,908 |       187,539 |      48,256 |
| Joint           |        192,442 |       50,167 |       187,273 |      48,522 |
| Combined        |        192,419 |       50,190 |       187,267 |      48,528 |

All four writers had 501 and 416 unresolved paths and 165 and 80 abstentions.
Joint proved a cycle on **79.1% and 79.3%** of prompts. Rotations of
`, and the other` alone accounted for 161,068 and 155,554 cycles. Keeping an
older closing reduced repetition slightly compared to Pending and Now. It left
the main problem intact.

For each intervention on Joint, count only paths that changed. The four outcomes
in the table partition them. A return to the same cycle can begin at any
rotation.

| Panel   | Rule   | Changed | Same cycle | Other cycle |   End | Unresolved |
| ------- | ------ | ------: | ---------: | ----------: | ----: | ---------: |
| Seventh | Cycle  |  13,762 |      1,661 |       4,275 | 7,826 |          0 |
|         | Before |  14,506 |      2,619 |       4,276 | 7,611 |          0 |
|         | Inside |  13,543 |      1,661 |       2,851 | 9,031 |          0 |
|         | Shift  | 173,403 |    161,048 |       4,499 | 7,836 |         20 |
|         | After  | 173,405 |    160,982 |       4,452 | 7,885 |         86 |
| Eighth  | Cycle  |  13,291 |      1,683 |       4,191 | 7,417 |          0 |
|         | Before |  14,315 |      2,904 |       4,184 | 7,227 |          0 |
|         | Inside |  13,075 |      1,683 |       2,678 | 8,714 |          0 |
|         | Shift  | 167,461 |    155,531 |       4,468 | 7,439 |         23 |
|         | After  | 167,462 |    155,483 |       4,388 | 7,520 |         71 |

Shift changed **every** instance of the main cycle, reaching End in none. So did
After. Before found an End in 16 and 14 cases.

The [origin audit](sources.py) uncovered a second concentration. Of the 7,611
and 7,227 new Ends from Before, **7,585 and 7,204** came from one cycle,
`the most important of all ,`. In all these cases Before lacked support for the
extra preceding token and fell back to Cycle. In pg54490, paragraph 102, the
prompt ended with `said Mildred with some`. Joint wrote
`of the most important of all ,` and would have repeated the last six tokens.
The +1 column of those six had ten observations, three of which gave `was`. The
writer finished `was the first to speak .` The author had continued
`grandiloquence` at the very first step.

## What happens to the author's continuation?

Of 191,227 and 185,741 sample cycles requiring **any writing** before the first
possible intervention, only 105 and 104 still agreed with the author there. This
helps explain how changing thousands of paths can have little effect on exact
matches. Here are counts on the **whole sample**, including a matched early End
as completion.

| Rule   | Seventh one |    Two |   Six | Eighth one |    Two |   Six |
| ------ | ----------: | -----: | ----: | ---------: | -----: | ----: |
| Joint  |      52,583 | 13,221 | 4,271 |     52,051 | 13,301 | 4,771 |
| Refuse |      52,016 | 12,788 | 4,048 |     51,302 | 12,838 | 4,637 |
| End    |      52,062 | 12,837 | 4,097 |     51,363 | 12,900 | 4,699 |
| Cycle  |      52,449 | 13,150 | 4,263 |     51,921 | 13,239 | 4,763 |
| Before |      52,582 | 13,219 | 4,271 |     52,050 | 13,299 | 4,771 |
| Inside |      52,578 | 13,211 | 4,274 |     52,047 | 13,297 | 4,774 |

Of all 192,442 and 187,273 cycles on which we could force End, only 2,900 and
3,227 had ever shown End immediately after C in B. Among sample prompts with at
least six more real tokens in the middle 80% of each book by paragraph index,
Joint, Before and Inside all had the same count of six-token matches, 196 of
186,727 and 95 of 174,649. Cycle got 179 and 85. Forcing End got 11 and five.

## When the reader supplies the whole turn

There is a way to ask directly about the proposed change. Look at every prefix
ending with a cycle from development in any rotation. There were 785,581 and
826,969 candidates. Keep only those where Joint would repeat the supplied C
forever, starting **at the very next token**. There are no prior writing
mistakes on these requests.

Of 62,084 and 68,818 such prefixes, 56,500 and 64,079 had **no alphabetic word**
in the repeated material. Real strings of marks do repeat. For example,
reconsidering a period as an origin on its own made Cycle write End instead of a
further period. On those prompts this gained 612 and 609 first-token matches but
lost 8,091 and 8,515.

The remaining **5,584 and 4,739** requests contained a word in C, including many
occurrences of `, etc .` The table gives exact first and two-token matches and
the number reaching End within 64 steps.

| Rule   | Seventh one | Two |  Ends | Eighth one | Two |  Ends |
| ------ | ----------: | --: | ----: | ---------: | --: | ----: |
| Joint  |       1,443 | 341 |     0 |      1,303 | 311 |     0 |
| End    |         149 | 149 | 5,584 |        158 | 158 | 4,739 |
| Cycle  |       1,379 | 346 |   176 |      1,297 | 315 |   111 |
| Before |       1,445 | 314 |   129 |      1,343 | 304 |    94 |
| Inside |       1,005 | 339 | 1,301 |        987 | 390 | 1,360 |
| Shift  |       1,379 | 318 |   176 |      1,297 | 304 |   111 |
| After  |       1,379 | 323 |   380 |      1,297 | 331 |   350 |

The extra position before C had the required support 2,965 and 2,596 times.
Before gained 105 and 114 first-token matches and lost 103 and 74 against Joint.
Of 201 books with at least one visible C containing a word in the seventh panel,
Before beat Joint in 36 and lost in 25. The eighth had 186 such books, with 38
wins and 13 losses. Before cost 27 and seven two-token matches overall. Moving
forward, After gained five and 27 two-token matches over Shift. Neither
comparison demonstrates a general solution.

> All day long she busied herself with this, that, and the other

In pg33209, paragraph 903, the earlier Mass `that` gave an exception to the main
cycle. The origin `that , and the other` had `thing` at +1 in six of 16
observations. Before wrote **thing**, correctly, then a period, a quotation mark
and End. The author used a comma and continued.

For `" My dear lady , " he said , " I` in pg39813, paragraph 524, Joint would
write `said , " i` indefinitely. Cycle proposed `am` from 148 of 1,326
observations. Before, using `he`, chose `have` from 60 of 529 and continued
`been a very different thing` before entering another cycle. The first two words
matched `have been thinking`. Inside, substituting `i` for `he`, chose `don't`
from 12 of 119 and wrote `know what to do .` followed by End. A changed origin
can license a useful Mass. Reaching End and recovering the author's next words
are separate outcomes.

## Reproduce

Use the [original observation tables](../../README.md). The
[demonstration](demo.py) accepts a prompt or reads one per line. The development
run reconstructs the list of 27 periods in the frozen manifest.

```bash
python3 -m ai.training.interval_end.open.cycles.demo "During the winter months he was satisfied to go to school"
python3 -m unittest ai.training.interval_end.open.cycles.test_cycles
python3 -m ai.training.interval_end.open.cycles.survey dev
sha256sum --check ai/training/interval_end/open/cycles/frozen.sha256
python3 -m ai.training.interval_end.open.cycles.survey screen
for panel in seventh eighth; do
    python3 -m ai.training.interval_end.open.cycles.survey "$panel"
done
for panel in dev seventh eighth; do
    python3 -m ai.training.interval_end.open.cycles.score "$panel"
    python3 -m ai.training.interval_end.open.cycles.audit "$panel"
    python3 -m ai.training.interval_end.open.cycles.sources "$panel"
done
sha256sum --check ai/training/interval_end/open/cycles/results.sha256
```

The [ledger reader](ledger.py) checks every repeated state, including the first
one after an intervention. The [scorer](score.py) joins sealed paths to the
reference paragraphs. The [audit](audit.py) checks paired counts and book totals
and hashes the raw paths under `tmp/symbols/interval_end/open/cycles`.
