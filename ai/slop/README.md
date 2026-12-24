# Artificial Intelligence

## Exact Inference of Similarity Between Collections from Ordinal Comparisons

[Read the paper](slop/collection_inference.md) ·
[Reproduce the results and check the Lean proofs](slop/checks.md)

Suppose we know how each of twelve individuals ranks all the others. Can we tell
which of two pairs a given individual favors?

In
[one vocabulary](slop/collection_inference.md#5-how-often-does-this-settle-a-question)
that leaves 3,300 of the 11,880 questions open. For every one of those questions
we can draw all three answers while keeping every recorded decision.

[How can we tell when we've missed a proof?](slop/collection_inference.md#3-what-does-the-graph-have-to-carry)
For a question that ties when all the individuals are equally far apart, two
network flows give an exact test. A failed flow tells us how to draw a
counterexample.
