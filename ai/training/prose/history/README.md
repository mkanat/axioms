# Writing with the preceding paragraphs

When an article repeats a name or a phrase, can positions observed earlier in
the article help complete a new paragraph? When none of the supplied paragraphs
contains the right continuation, can we construct it from more than one
observation?

We use [Similarity from Symbols](../../../symbols.md) to ask both questions.
Here a **Mass** is a case-folded spelling, punctuation mark or other visible
token. A **Collection** can be a string ending at the last visible Mass, the
proposed continuation or a longer paragraph. Multiple witnesses reveal which
Masses have occupied a particular position. This is evidence about **Mobility**.
A recurring spelling could help distinguish uses of an expression, but exact
reference agreement cannot establish **Meaning**.

## Which text is available?

We use the [shared English prose](../files.md) and issue one reply at every
nonempty paragraph prefix, even the complete paragraph with End still hidden.
The maximum reply is six real positions, or the text through End if sooner. We
never supply the number left. Each new opening receives the actual visible
prose, including the earlier paragraphs in the article. This measures
continuation with supplied history. It gives no direct measure of long unaided
writing.

| Source | Visible evidence                                                               |
| ------ | ------------------------------------------------------------------------------ |
| T      | All training paragraphs                                                        |
| E      | All earlier paragraphs of this article                                         |
| P      | Only the opening of this paragraph, with six positions visible after a witness |
| J      | E and P pooled before counting                                                 |
| S      | E with the alphabetic Masses shuffled within each paragraph                    |
| U      | The same number of real positions as E from an unrelated training article      |

Align the last visible Mass at every occurrence in the source. Keep the widest
exact suffix match and all its ties. Vote either on the whole continuation or by
column, retaining the positions that support each successive winning Mass.
Earliest occurrence decides a tie. Without evidence the writer abstains, which
counts as a miss. Each reply from this first pass has a complete witness.

## Decisions made on development

The [plan](plan.md) specifies the selection among two literal ballots and six
width rules for each horizon. Both selected the
[one-occurrence training ballot](../literal/) as the fallback. The first writer
votes by column and uses J when its positive alignment width reaches or exceeds
T's. The second votes by whole reply and uses J at a greater width, or when it
matches at least a pair and trails by at most one. These are different writers.
Each comparison below keeps its own fallback.

| Development measure        |   Openings |     T hits |     With J | Net change |
| -------------------------- | ---------: | ---------: | ---------: | ---------: |
| Column, next including End | 34,488,176 | 10,950,083 | 11,224,326 |   +274,243 |
| Column, two real           | 33,503,871 |  4,822,494 |  5,041,276 |   +218,782 |
| Column, three real         | 33,017,790 |  3,155,947 |  3,311,363 |   +155,416 |
| Column, six real           | 31,573,483 |  1,872,702 |  1,946,943 |    +74,241 |
| Column, six or through End | 34,488,176 |  2,546,052 |  2,619,697 |    +73,645 |
| Whole, next including End  | 34,488,176 |  9,354,190 |  9,761,439 |   +407,249 |
| Whole, six real            | 31,573,483 |  1,889,376 |  1,964,019 |    +74,643 |
| Whole, six or through End  | 34,488,176 |  2,657,132 |  2,713,343 |    +56,211 |

Of these direct choices the whole-reply ballot gave the best six-real count. The
column writer recovered more first positions. Development also exposes a
tradeoff in the second choice. Using the near match in the whole ballot lost
18,432 short remainders while improving six-real accuracy. See the
[development comparisons](results/dev/scores.tsv).

## What can we try beyond copying?

The [development findings](development.md) separate earlier paragraphs from the
current opening, check overlap and quantify repeated answers. They also test
three further uses of the same observations.

- [Resolve a disputed column](ballots.md). A Collection in the article can favor
  one of two tied proposals. Once that position is decided, all supporting
  occurrences can vote on the next one. Compare this with just choosing the more
  common Mass in training.
- [Move one position](follow.md). If two training rows differ only in this
  position, another recurring word in the article might fit too. Use both
  neighbors of the position, including the **proposed** right neighbor. An
  actual continuation can then be recovered even if no one supplied it whole.
- [Use a later clue](clues.md). Both possible first words are absent from the
  visible article. Look for a later proposed word in earlier paragraphs and test
  whether it helps decide the first one. This gives a limited way to ask if the
  context of a word's use transfers.

## Checks and replication

The [replication guide](reproduce.md) defines each score, the binary records,
the audit and the [Python callable](live.py). It includes an invented example of
changing the origin and a second route to the same new continuation.
[Worked examples](examples.md) show actual openings, both sources of a
constructed reply and cases where a plausible alignment spoiled a sentence.
