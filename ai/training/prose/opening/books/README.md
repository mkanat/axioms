# How often could the opening return in a book?

In the [Wikipedia study](../README.md) the largest gains came from the first
retained paragraph of an article. A book has many paragraph openings, and the
first few words of one can be dialogue, an ordinary phrase or a name. Can the
same rule still write a continuation? If it rarely succeeds, is that because
there are few opportunities, because there are too few matching training frames,
or because it chooses the wrong words after finding a frame?

We keep the [decision and both thresholds](plan.md) fixed. Each corpus supplies
all its own training text. In the books, three distinct training articles become
three distinct books. As before, the comparison is between the opening rule that
switches on a greater length or return of X, and [One](../../literal/plan.md),
which takes the most frequent whole reply after the longest literal suffix
observed at least once. The primary outcome is the change in exact agreement on
six ordinary positions. Punctuation counts.

## Count the opportunities too

For each eligible length of X in the prompt, check whether **all of X** actually
appears within the next six positions. The check uses the author's text only
after a writer has committed its forecast. If a cut offers several possible
widths or positions, count it once. A repeated X at a given physical position
can offer several cuts leading to it. Also count distinct target starts and
widths within each paragraph.

The writer needs the two positions after X and the last three visible positions
to recur together in training under the [support requirements](../plan.md). A
return can be possible in the text in front of us even if training never offered
such a frame. If several widths work, a selected frame can also have the wrong
width.

In a [small Wikipedia pilot](results/pilot.opportunities) used solely to check
the programs, the 66,068 cuts with six positions available include 11,976 with a
possible X, corresponding to 2,552 distinct target positions and widths. Only
one of those cuts qualifies for the opening rule. It places X correctly and gets
the six right. Independent [artificial book tests](test_books.py) check
overlapping placements, punctuation at the beginning of a paragraph and changes
of width.

## Development coverage in Wikipedia

There are 31,573,483 cuts with six ordinary positions available. At 29,237,202
the visible prefix is long enough for at least a one-position opening and the
required flanks. Of these, 28,098,280 begin with an all-letter Mass and
18,012,727 also have a valid choice of X. The author actually supplies some
permitted X within the next six at **415,708 cuts**. This is 1.32% of the
original population, including 111,143 cuts permitting a multi-position return.

Each successive row asks for an additional condition on these **true
opportunities**. For example, a qualifying frame may select the wrong width of
X, and a selected frame with the right width can prefer a literal continuation.

| Requirement                             |     All | First paragraph | Later paragraphs |
| --------------------------------------- | ------: | --------------: | ---------------: |
| Some permitted X occurs in the next six | 415,708 |          81,544 |          334,164 |
| Some frame has training support         |  48,300 |          20,352 |           27,948 |
| The chosen width would work             |  36,754 |          14,064 |           22,690 |
| The writer proposes this entire X       |  12,560 |           7,328 |            5,232 |
| The start is right                      |   9,222 |           6,054 |            3,168 |
| All six are right                       |   3,987 |           3,021 |              966 |

The biggest reduction comes from requiring an observed frame. Only **11.62%** of
opportunities pass even before checking the proposed width. This coverage is
24.96% in first paragraphs and 8.36% later. The writer also makes many proposals
where X will never fit the actual six. Among 41,278 complete proposals on _all_
cuts with six available, only 12,560 have a correct start somewhere in the six.

Counting each physical position and width once gives 94,355 opportunities. The
writer places **3,634** correctly among 27,818 proposed. That is 3.85% of the
available returns, comprising 1,970 of 21,184 in first paragraphs and 1,664 of
73,171 later. The
[earlier placement controls](../README.md#does-it-know-where-to-put-x) ask the
complementary question of how often a **proposed** offset is right. The
[full census](results/wiki.dev.opportunities) includes the exposure screen.

## Repeat the comparison

The [reproduction instructions](reproduce.md) describe the original training and
voting programs, the separate audit and the result fields.
[The design manifest](design.sha256) covers the procedure before either full
coverage check.
