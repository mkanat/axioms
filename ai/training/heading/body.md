# Moving from a section name into its text

Suppose we can propose the whole next short line. Does using that proposed line
as a new origin help us begin the paragraph after it?

## What moves?

Take the first token or the first three tokens of the long paragraph as the
answer. Learn the two widths separately. In training, record the opening
literally. Also make a second record. Where a token exactly matches one already
in the lead, keep its first position in the lead. Keep all other tokens literal.
Retain forms observed at least four times. Each alignment gets a column for each
of these choices. At writing time, substitute the token at that position in the
new page's lead. If a position is missing, record a miss.

For example, if the lead begins with the invented name Aule Veth, then the
opening `Veth was born` can be recorded as `@1 =was =born`. Positions count from
zero. The `=` sign marks a fixed token. The [training pass](encode.cpp) found
238,017 literal three-token openings and 277,459 forms with movement allowed.

Let X be the previous line or Start. Let H be the proposed next heading from the
[main experiment](README.md). At X, ask for the long opening in the next pair.
Alternatively, move to H as the origin and read the opening of H's own long
paragraph. Either way, consider all eligible lead cues afresh. No part of the
answer is supplied. In a separate diagnostic, let the author supply H, falling
back to X for unrecognized headings.

| How to begin               | First token | First three | Proposed H and first three |
| -------------------------- | ----------: | ----------: | -------------------------: |
| Copy the start of the lead |      21,739 |       4,326 |                          — |
| Literal from X             |      30,025 |       5,007 |                      3,288 |
| Literal from proposed H    |      26,090 |       4,155 |                      3,470 |
| Movement from X            |      30,721 |       7,062 |                      3,659 |
| Movement from proposed H   |      27,191 |       6,290 |                      4,002 |
| Movement with H supplied   |      34,755 |       9,132 |                          — |

Every count is out of 124,207 test pairs. The effect changes sign with the
question. After moving to H, fewer long openings alone are correct, but **more
pairs are right in both places**. With movement allowed, on the 24,477 cases
where H was right, changing origin repaired 695 triples and damaged 352, for 343
extra hits. On the 99,730 wrong Hs, triple hits fell from 3,403 to 2,288. Using
the predicted heading as an origin concentrates the successes where the first
decision was already right. Across articles the joint result improved on 647 and
worsened on 298. For the triple alone the change won 1,143 positions and lost
1,915, with 1,002 article wins and 1,647 losses.

## Which interval licenses movement?

Free substitution at any of the first 32 positions makes elementary mistakes.
Consider this invented lead.

> Aule Veth was an American actor, composer and writer.

The writer proposed **Early life**. For the lead cue `American actor` the most
frequent opening form at Early life was `@2 =was @4` (490 of 2,597). It yields
**was was American**. A lead with one fewer word in a name can put quite
different Masses in those positions.

We reused [the boundary study](../boundaries/README.md). Sample every sixteenth
training lead, giving 390,573. At the second, third and fourth tokens (indices
1–3), record the distinct Masses immediately to the left and right of each
pivot, ignoring case. Keep the eight pivots with the greatest excess of left
variety over right variety. They came out as `(`, `is`, `may`, a comma, `was`,
`are`, `railway` and `house`. Skip a leading occurrence of the most common
opening token, `the`, when there is more text. Take the interval before the
first such pivot after at least one token, with at most 16 tokens in the
interval. Without a pivot the interval is empty. No article title enters this
calculation. These are fallible indicators of an initial Collection, which can
contain more or less than a name.

Rebuild the training columns allowing movement only for a token inside that
interval, keeping other body tokens literal. At writing time require the
indicated position still to lie inside the corresponding interval. Compare
absolute offsets in the lead with signed offsets back from the right edge. Now
`@-1 =was =born` has 1,481 observations among those 2,597 and yields **Veth was
born**. This is a proposed string for a fictional subject. It establishes no
facts.

On the test article for
[Paul Mellars](https://en.wikipedia.org/?curid=19429779), the prior **Research**
alone gave Awards and honors. The lead alone gave Career. Together with
`archaeologist and`, Research gave the correct **Honours**, on only 3 of 20
observations. The lead began `Sir Paul Anthony Mellars (`. Moving from position
2 gave `Anthony was elected`. Measuring from the right boundary gave
`Mellars was elected` on the form `@-1 =was =elected` (6 of 27 with the cue
`of Cambridge`). The latter matched the source. The three words together had no
case-folded witness anywhere in a training paragraph.
[Trace these choices.](trace.py)

### Same proposed H in every row

| Positions for repeated words                  | First token | First three | H and first three | Empty triple |
| --------------------------------------------- | ----------: | ----------: | ----------------: | -----------: |
| Entire lead, absolute                         |      27,191 |       6,290 |             4,002 |          310 |
| Inferred interval, absolute                   |      28,603 |       6,797 |             4,984 |       17,883 |
| Inferred interval, from end                   |      30,933 |       6,919 |             4,973 |        7,632 |
| Fixed two tokens, from end                    |      28,041 |       6,155 |             4,647 |           32 |
| Continue through capitalized tokens, from end |      30,461 |       6,382 |             4,673 |        7,848 |
| Inferred in training, fixed two at writing    |      26,469 |       5,242 |             3,994 |        8,836 |

All failed substitutions and unavailable answers count against the same 124,207
opportunities. The last row keeps the same proposed form and moves only the
endpoint at writing time. The two fixed and capitalization controls use the same
starting convention. Capitalization keeps the first token and extends through
tokens beginning with uppercase letters.

Restricting movement helped the joint result. Using a negative offset had little
further effect there. Its benefit for triples alone depended on position. For
the first section the inferred end got 3,380 versus 3,051 absolute. For later
sections it got 3,539 versus 3,746. Even the gain in total triples depended on
interval width. At two tokens it was 2,562 versus 2,343. At all other nonempty
widths it was 4,184 versus 4,282. Moving the origin to the right edge is useful
in some arrangements, and rebinding the right edge at writing time can break the
correspondence.

## What if the pair is one Collection?

Instead of independently choosing an opening form, look for H and that form
**together** in one training column. One comparison holds H and the cue that
proposed it fixed and takes the modal form there for that H. Another searches
for the highest share of any observed pair in the eligible columns. In this
second comparison even H can change.

The first column below uses the original full lead. In a follow-up we
[repeated each comparison](holding.py) inside the same inferred interval. All
cells count exact H **and** exact opening triples on 124,207 cases.

| How both positions are selected | Whole lead | Interval, absolute | Interval, from end |
| ------------------------------- | ---------: | -----------------: | -----------------: |
| Stay at X, choose separately    |      3,659 |              4,646 |              4,553 |
| Move to proposed H              |      4,002 |              4,984 |              4,973 |
| Hold H and its original cue     |      3,829 |              4,864 |              4,879 |
| Choose H and form together      |      4,095 |              5,251 |          **5,348** |

The rightmost simultaneous choice got 4.31% of pairs completely right. Its
headings alone fell from 24,477 to 18,449. At that same boundary, staying at X
got 7,887 triples alone versus 6,919 from H. On the 112,726 positions passing
the lead and long-paragraph overlap check, the joint counts in the rightmost
column were 3,120, 3,478, 3,383 and 3,637. No single choice maximizes all three
objectives.

## Which successful expressions were new?

Of the 4,002 original exact pairs after changing origin, 1,573 had never
appeared together as a qualifying short line and three-word opening in training.
For 1,322, even the three-word opening alone was missing from the training set
of such openings, ignoring case.

We then [looked anywhere](novelty.py) inside every training paragraph for the
three words in order, ignoring case. This makes a stricter test. A new
expression can still come straight from the lead of the test article. In the
final column require at least one word missing from the visible lead as well as
the no-repeat check for both lead and long follower.

| Choice from proposed H | Exact pairs | Triple absent anywhere | Of those, triple copied from lead | Absent, new word relative to lead, no repeats |
| ---------------------- | ----------: | ---------------------: | --------------------------------: | --------------------------------------------: |
| Literal                |       3,470 |                      0 |                                 0 |                                             0 |
| Whole lead movement    |       4,002 |                    735 |                               245 |                                           371 |
| Interval, absolute     |       4,984 |                    869 |                               153 |                                           475 |
| Interval, from end     |       4,973 |                    902 |                               128 |                                           536 |

Of the 902 in the last row, another 179 used only lead words in other
arrangements. Of the 536 in the strictest column, 463 started with a letter in H
and had three alphabetic words in the opening. These are exact continuations of
three tokens, usually fragments. Novelty of the combination does not demonstrate
the ability to supply the rest of the paragraph or the truth of a generated
statement.

The [simultaneous choice](assemblies.py) at the right boundary raised exact
pairs to 5,348, winning 1,151 pages and losing 836 versus first proposing H. But
884 of those exact triples were absent from training, and 530 met the strictest
test above. Selecting both parts together improved exact agreement without
increasing the count of strict new combinations.
