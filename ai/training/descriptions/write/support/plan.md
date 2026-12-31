# Was a correct description available?

This is a diagnostic on **sealed decisions**. Its inputs include the true short
row. It tells us about possible construction and where the writers failed. No
writer uses these results on its current split. The question arose after the
first development results. We will run the same diagnostic after sealing test
decisions.

Take the [retained pages](../decisions.md) in each of two ways, maximum length
or all retained lengths. In each, take the short row unchanged, with the
standard transfers or with the two-flank transfers. This gives six sets of
candidate descriptions for the same supplied paragraph. For each set, check the
following separately against the **actual published wording**.

1. Are all target Masses found anywhere among these candidates? Allow reuse. No
   ordering or length is required.
2. Can each position be filled from an observed column relative to Start?
   Include End, which means there must also be a candidate of the right length.
   Try the same question in reverse from End, including Start.
3. Can we satisfy both origins at once? Each target Mass has to occur in a
   candidate of the right length at exactly the required position. Different
   positions can still have different supporters. This tests a stricter
   condition than answering yes to both questions in step 2.
4. Can we also require agreement with one previous column or with the previous
   two, retaining the position from Start? Include the final transition to End.
   Try the one-previous requirement with both origins as well.
5. Can one and the same candidate supply the whole answer? If so how many
   candidates agree, and does voting get it? How much more can the different
   column choices in steps 3 and 4 supply?

Check the actual vote, [sequential reopening](../decisions.md) and
[two-origin election](../breadth/plan.md) separately. Record where a
construction produces a sequence outside its very own candidate set. This
**local** definition is deliberately weak. Also count where the correct
description is absent even as a contiguous substring of all training prose, all
training short descriptions and the prompt using the
[independent inventory](../../checks/inventory.py). Include proposals with a
chance of being correct under each of these conditions and how many actually
are. A correct whole candidate can still be unavailable by the ordinary
election. The candidate test counts only the aligned pool, so the literal
fallback when there are no pages is recorded separately.

All trials include exact End. The possibility tests account for a target length,
known only here in the scorer. The actual writers estimate or vote on their own
End. Do not read the number of reachable answers as a writing score.
