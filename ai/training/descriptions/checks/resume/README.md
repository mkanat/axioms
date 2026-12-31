# Can a writer improve by using its own words?

A beginning supplied by a reader can change the available evidence. A beginning
written by the system may simply preserve its earlier preferred choice. The
[comparison](plan.md) asks the writer to move forward one or more positions and
decide again, including the decision to stop.

## Development

For all twelve original rules with both a whole-answer and a prefix interface,
asking after each word from Start gave the same exact decisions on 63,833 paired
pages as accepting the full response. The [fixed-choice argument](mechanism.md)
explains why whole-row support can make such repetition inevitable. Supplied
beginnings show another behavior. After one correct word, the original `reopen`
rule changes 4,932 of 219,395 remaining proposals, gaining 1,186 exact
remainders and losing 940. Iterating all the way to End on the 266,279
nonterminal supplied openings gains 1,261 and loses 1,277.

The [winner at Start](../../write/breadth/plan.md) and the winner after a
supplied beginning are different rules. Use `linked_positions` to begin, then
`tail` after each group of real words. On the same complete pairs, shortening
the interval changes both gains and losses relative to keeping the first
response.

| Interval       | Through End | Gains | Losses |
| -------------- | ----------: | ----: | -----: |
| No new request |      28,408 |     0 |      0 |
| Six            |      28,405 |     9 |     12 |
| Three          |      28,199 |    56 |    265 |
| Two            |      28,078 |   153 |    483 |
| One            |      27,913 |   240 |    735 |

Starting with supplied words, `tail` gets 148,889 exact nonterminal remainders
on the first request and 148,426 by asking after each word. There is an
exception worth checking. When at least two words remain and the remaining
sequence is absent from the training texts and both visible rows, recovery rises
from 1,502 to 1,538 of 25,374. The 36 gains span 31 pages and no previously
correct remainder is lost.

These counts use the first disagreement with the publisher's original, which is
sufficient for every exact comparison. The [live replay](live.py) also continues
after mistakes to test the calculation and inspect the ending of the actual
generated rows. See the [reproduction guide](../reproduce.md).
