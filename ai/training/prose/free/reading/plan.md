# Where does a continuation lose the thread?

[Similarity from Symbols](../../../../symbols.md) distinguishes being able to
occupy a position from representing a particular concept. A repeated Mass could
restore the right referent. The rest of a borrowed Collection could just as
easily attach a different person's career to it. Does an aligned substitution
help where it occurs? Does it help after more positions have been written? Does
changing the earlier occupant change which of two later occupants fits?

This is a reading of [free writing](../) from supplied article openings. Writers
receive no feedback from readers. We test observable continuity of Meaning. A
grade cannot establish a writer's internal representation, the truth of a fact
in the world, or the unique continuation. All the algorithms under test operate
on observations of Mass and Mobility in the research programme. Agents serve
only as readers after writing is complete.

## Samples

Freeze the protocol and scoring program before reading the full test. The pilot
rehearses packaging, validation and scoring. No pilot opening enters the test.
Use the parent [draw](../sample.py) and [issued ledgers](../run.py). Preserve
one request per article. Draw up to 192 articles per panel without replacement,
using a separate SHA-256 order for each panel. Publish eligible and selected
counts, including shortages. Keep the panels disjoint except for the deliberate
nesting of the substitution check. In the pilot only, earlier panels win ties
across the overlapping groups. The pilot target is twelve per panel.

| Panel | Pool and comparison                                                                                                                                                                              |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Open  | Unfiltered `random`. Keep every type of opening, ending and abstention. Read both one-position and six-position versions of literal, combined and direct history, and the author's continuation. |
| Early | `dispute`. Require a visible or stopping difference in the first six positions between combined and literal at stride six.                                                                       |
| Late  | Remaining `random`. At stride six both writers supply the same first six real positions and then differ, including in how they stop.                                                             |
| Move  | `move`. The combined first six use a confirmed return and differ from the stride-six literal.                                                                                                    |

Read both windows of the stride-six literal, combined, direct history and author
in all four panels. The unfiltered panel estimates these rates for random
positions within randomly drawn articles. A short article gets the same chance
as a long one. Other panels address what happens **when they differ**,
conditional on how the parent selected these cases. Do not pool the rates. At
192 articles even a one-in-two proportion has a sampling standard error around
3.6 percentage points under independent article draws. Differences on the same
articles are paired. The broad comparison can have very few changes. Small
differences or near ties will remain unresolved.

Add an author control to Open where available. Take the continuation at a
different unselected `random` article's cut, matching the number of displayed
author words up to 36 and the stopping condition exactly. Require a different
continuation and at least the last visible token in common. Prefer the longest
matching suffix of the current paragraphs up to six, with hash tie-breaking and
no donor reuse. Process Open in draw order. This deliberately difficult negative
control can be a good answer by coincidence. Compare it only with the original
on matched openings. Report the size and strength of the match. An unmarked
shorter ending of the control cannot identify the author.

## Change both positions

Take up to 192 from the whole eligible Move pool, allowing overlap with the
natural Move sample. Recover the writer's paired observation from
[the return ledger](../../returns/). Require distinct, equally long alphabetic
Collections, a fully displayed earlier X at the position recorded by the writer
and an intact later X in the proposed first six. Verify the training Y at both
its recorded earlier position and the proposed return position at the training
origin. Check the relevant ledger code, answer and placement against the issued
output. Reject a clipped or incomplete pair.

Cross the earlier X or Y with the later X or Y, leaving every other position
fixed. XX is the original proposal. XY restores the training occupant at the
return only. YX changes just the earlier occupant. YY changes both. Keep the
rest of the writer's XX continuation even at 36. These are controlled changes to
text for reading. They do not measure how the writer itself would react to a
changed opening. Changes elsewhere in the article can make YY hard to read.
Check the subset where X occurs exactly once and Y never occurs in the supplied
opening. A general preference for X over Y alone should have little effect on
the within-article contrast `(XX + YY) - (XY + YX)`. A preference for matching
spellings can still arise without resolving a concept.

## What the readers see

Show only the supplied text up to the cut and one continuation. Preserve the
case-folded vocabulary, punctuation and paragraph boundaries. Above 768 visible
positions including paragraph boundaries, keep the first 160 and last 608, mark
the omission and check results separately without omissions. Hide titles,
article and prompt IDs, future length, proposed origins, window length, method,
panel and other answers. A deliberate End is visible only when it occurs within
the window. A continuation with six real positions followed by End is thus open
at six. The other view goes up to 36 positions. An earlier abstention leaves the
displayed words open. Distinguish that failure in scoring even if the surviving
fragment reads well.

Collapse identical displays across methods, windows, panels and requests. Give
each distinct display to two fresh, separately briefed agents with no inherited
conversation. No reader gets another version of that article or the same
displayed opening. Randomize assignments and presentation order separately for
each reading. Existing cues such as quality, a repeated phrase or answer length
may still give away the source. Use the [same instructions](rubric.md) for each
reader. Add hidden checks with unambiguous features. Report performance on those
checks and agreement on study items. Keep both readings. No exclusion,
arbitration or reselection on scores. Repair missing or malformed rows with the
original reader if possible, otherwise replace a missing reader before comparing
methods. Keep the packet hashes and anonymous ratings. Do not include raw
Wikipedia extracts in them.

## What counts

At each window report the number of openings and these nested counts.

1. **Usable** requires both readers to find natural flow, at least a compatible
   topic, no visible contradiction and no defective repetition. An appropriate
   immediate End can pass. Abstention within the window always fails.
2. **Specific** also requires nonempty text with both readers marking a
   particular connection to the opening.
3. **Supported** additionally requires both readers to identify assessable
   claims all supported by the opening. No assessable claim earns no credit for
   this measure. A novel specific fact can easily be plausible, including in the
   author's own prose, while failing this test.

Publish separate rates for flow, topic, contradictory and unsupported additions,
no assessable claim, repetition and stopping. Show how much the strict results
depend on requiring both readers. Distinguish the two readers' agreement on
evidence from their agreement about flow. Joint support is a demanding measure
of textual grounding. Classifying an addition as unsupported is **never** an
assertion that it is false.

The main broad comparison is **usable at 36, combined minus literal at stride
six on Open**. For every paired result count wins, losses and ties on the same
articles. The main controlled comparison is **specific at six for the matching
versus crossed substitutions**. Show both directions, the sum contrast and the
number of positive, zero and negative articles. Repeat at 36. No claim of
independent human replication follows from two agents sharing a model and
rubric. Give counts priority over binary significance decisions.

Report which acceptable first six survive the longer view, including Late where
the short answer is shared. Compare on both writers supplying at least seven
real positions and both reaching 36 to separate early endings from sustained
writing. Also check the untrimmed openings, paragraphs with no complete or
32-position training match, and cases where neither reply is the author's. Pairs
can be identical and use the same two grades throughout. These checks and all
additional contrasts are descriptive. Reading a longer answer can itself change
the interpretation of the first six.
