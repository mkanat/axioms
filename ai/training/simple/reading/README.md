# Which words preserve a claim?

Consider two invented accounts.

> The hall opened in 1868 and was repaired in 1900.
>
> The hall opened in 1900 and was repaired in 1868.

They have exactly the same Masses. Both years can occupy either position in
ordinary English. But `the hall opened in 1868` agrees with only one of them.
Can a writer use positions to keep that distinction when it chooses its next
words?

The [paper](../../../symbols.md) distinguishes **Mass**, **Mobility** and
**Meaning**. Here an entire
[English introduction](../../corpus/simple/README.md) can supply one row of
positions. A Simple English account of the same subject supplies another. The
two authors can put the same detail in a different place, omit it or disagree.
We need several kinds of evidence to understand a successful continuation.

## Try a construction

```bash
python3 -m ai.training.simple.reading.complete --toy
```

In [four invented observations](demo.md), the writer has seen June 7 and July 9.
It can supply July 7 by moving one word, keeping another in place and adding a
comma. The instruction specifies that the fourth symbol is a four-digit value
from the source. The [free writer](../write/procedure.md) gets no such help.

## Experiments

| Question                                                                                             | What changes                                                                                        | What counts as evidence                                                                                                        |
| ---------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| [Did the descriptions refer to related things?](plan.md#a-different-description-of-the-same-subject) | Compare two different wrong answers to the same [identification problem](../align/plan.md)          | Readers judge identity and the kind of subject independently, with two levels of visible evidence.                             |
| [Can a new reply continue the account?](plan.md#a-continuation-with-different-wording)               | Supply either no opening or eight Simple positions, then let the writer produce up to 36 new tokens | Separate readers judge natural flow, plausible sense, support from the ordinary account and ease of the wording.               |
| [Does the intended value move with the source?](plan.md#same-numbers-different-positions)            | Exchange the two numbers or withhold both                                                           | Keep the Simple claim fixed. Check both values under each intervention and test ordinary completion at two distances.          |
| [Can one alignment teach another?](positions.md)                                                     | Hide which of two values plays each role in the second half of training                             | Ask whether four origins independently prefer the same assignment and whether adding it helps on new pages.                    |
| [What survives without shared words?](unshared.md)                                                   | Hide all overlapping alphabetic spellings in four windows                                           | Check how well [just the remaining gaps](gaps.md) recover the order and how much evidence identifies a particular article.     |
| [Can the writer produce a changed sequence?](collections.md)                                         | Learn three positions together and vary which words may move                                        | Count actual completions and [check which answers were possible](competition.md) before deciding among competing alternatives. |

The reader agents supply judgments only. They never place words or vote on
candidate selection for the writers. Readers receive separate anonymous packets.
Neither the rubric nor a packet can prevent recognition from prior knowledge. A
supported claim means that it follows from the supplied wording. Even unanimous
agreement cannot establish its truth in the world.

[Development findings](development.md) ·
[Controls and article counts](methods.md) · [Reader allocation](allocation.md) ·
[Reproduction guide](guide.md)
