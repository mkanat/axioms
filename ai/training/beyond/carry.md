# What happens when a word passes between sentences?

In the [first experiment](README.md), Move and Repeat both took a word $y$ from
the last part of the first addition as the new origin. Both then searched for
pieces within reach of $y$ in other books. Move kept $y$ out of the next
sentence. Repeat required it.

Repeat also changed how the writer chose pieces. To separate those changes we
returned to the same 135 original openings, kept exactly the same first
additions and ran a [crossed comparison](carry.py). This is a follow-up after
seeing the main results. It uses the same openings and new readers.

## What stays fixed

The additions have the form `A , and B . C , and D .` The second sentence uses
the same $y$ from B under every rule. Pieces C and D come from comma positions
after $y$ in training paragraphs. They must each have separate uses between
periods. All four pieces have different source books. The only permitted
distinctive repeat is the experimental use of $y$ in C.

| Rule   | $y$ in C | Ranking and limit for C                             | How C and D are compared                                        |
| ------ | -------- | --------------------------------------------------- | --------------------------------------------------------------- |
| Move   | Excluded | Connection, occurrences, alignment with B. Keep 60. | Shared columns, standalone books, both links, alignment with B. |
| Echo   | Required | Same as Move                                        | Same as Move                                                    |
| Align  | Excluded | Alignment with B, occurrences. Keep 32.             | Shared columns, alignment with B, standalone books, D's link.   |
| Repeat | Required | Same as Align                                       | Same as Align                                                   |

The [earlier ranking definitions](README.md#how-one-proposal-wins) apply
throughout. D keeps its original ranking and limit of 60. The two published
rules are regenerated and checked against their original attempts, including
source positions. To test what matching columns in B adds, run each rule once
more with zero credit for every alignment with B. The choice of $y$, word
exclusions, source restrictions and the comparison of C with D stay in force.
This changes how available pieces are ordered, including the choice of the first
32 or 60.

## A different reading question

The [local readers](reading.md#local-continuity) saw just the two additions. The
opening and every method label were hidden. No reader saw two versions of a
given first sentence. They checked each sentence for grammaticality and
intelligibility, then asked if the second plausibly advances the first. They
were instructed to reject mere lexical overlap, incompatible meanings,
inconsistent references and unsupported jumps. Both readers had to pass both
sentences and give a reason for a positive connection. This measures continuity
between the additions alone. A reader can pass a pair that has nothing to do
with its original opening.

## Reading results

Twelve fresh agents in six pairs agreed on all three readings for 413 of 449
distinct displays. The same display had the same scores wherever it recurred.
Six of the original 135 openings produced no first sentence. Requiring $y$ in C
lost five more. The table counts readable second sentences and accepted
connections out of all 135 openings. The final column takes the first attempt
for each distinct S1 in ledger order, leaving 105.

| Rule                     | Both written | S2 readable | Both readable | Connected | Connected in panels of 40 / 40 / 55 | Connected / 105 |
| ------------------------ | -----------: | ----------: | ------------: | --------: | ----------------------------------- | --------------: |
| Move                     |          129 |         109 |            78 |        17 | 5 / 4 / 8                           |              14 |
| Echo                     |          124 |         115 |            90 |        24 | 9 / 6 / 9                           |              19 |
| Align                    |          129 |         102 |            77 |        30 | 11 / 7 / 12                         |              24 |
| Repeat                   |          124 |         102 |            82 |        30 | 11 / 7 / 12                         |              24 |
| Move without B columns   |          129 |         109 |            78 |        17 | 5 / 4 / 8                           |              14 |
| Echo without B columns   |          124 |         115 |            90 |        24 | 9 / 6 / 9                           |              19 |
| Align without B columns  |          129 |         100 |            73 |        18 | 4 / 5 / 9                           |              14 |
| Repeat without B columns |          124 |         104 |            83 |        24 | 8 / 6 / 10                          |              19 |

The counts in the first study were different. The reader saw the original
opening and was also judging that larger passage. Here the two additions are all
the reader knows.

### Repeating a word

On the 124 openings with results under all four main rules, changing Move to
Echo gained 13 connections and lost six. Under the other ranking, changing Align
to Repeat gained 14 and lost 14. Although Align and Repeat have the same totals,
only 16 connections passed under both.

Without comparisons to the columns in B, requiring $y$ still gained 13 and lost
six under the first ranking, and gained 14 and lost eight under the second. The
original contrast of Repeat with Move combined two changes, so it overstated the
case for crediting repetition alone.

### Keeping the positions of the previous Collection

Reinstating B's columns changed **none** of the 129 Move or 124 Echo outputs.
Column matches enter late in those decisions. Under Align and Repeat, B's
columns enter early both in selecting candidates and in comparing them.

| Rule   | Shared attempts | Different S2 | Connections gained | Connections lost |
| ------ | --------------: | -----------: | -----------------: | ---------------: |
| Align  |             129 |          104 |                 18 |                6 |
| Repeat |             124 |           49 |                  7 |                1 |

Repeat put the carried word in the same column relative to the starts of B and C
in 84 cases, against 60 when B's columns were hidden. Align made the larger gain
while actually excluding that word. Two selected examples illustrate what
agreements on other words can do.

- With “The wedding was over, and **the** church **was** crowded,” Align used
  `crowded` as the next origin. It produced “**The** atmosphere **was**
  stifling, and the confusion was indescribable.” With the same origin and B's
  columns hidden it produced “There was no wind, and there is no help for it.”
- After “It was all very strange, and **his** face **was** very pale,” Align
  gave “**His** forehead **was** broad, and his head was bent a little forward.”
  The comparison gave “She lifted her head, and she clapped her hands.” Only the
  continuation about the forehead passed both local readers. The original
  opening had only mentioned a strange light drawing the speaker to the attic.
  The identity of “his” remains unexplained.

Equal columns can also make a bad choice. After “The trail was bad, and **the**
night **was** pitch dark,” Align wrote “**The** game **was** up, and the moon
was rising.” Without B's columns it wrote “It was now October, and it was very
cold.” Only the latter received both approvals.

## Reuse

The [punctuation audit](audit.py) found 524 distinct sentence bodies.
Twenty-four had both pieces somewhere in order in one training paragraph. Six
exceeded 75% lexical reuse after removing punctuation. One appeared in full
under that test. “Give me your hand, and tell me all about it” in Align without
B's columns occurs with a dash in place of the comma in pg44522, with `and` at
position 1040746427. It had failed the connection test. Dropping that opening
leaves 18 gains and six losses in 128 shared attempts under Align and seven
gains and one loss in 123 under Repeat.

## Reproduction

After the [original study](README.md#how-to-reproduce-the-experiment), run the
following from the repository root. The first command checks the two original
rules against their ledgers. The last command checks the exact text IDs against
the [saved readings](carry.tsv).

```sh
python3 -m ai.training.beyond.carry write
python3 -m ai.training.beyond.carry audit
python3 -m ai.training.beyond.carry blind
python3 -m ai.training.beyond.carry score
```
