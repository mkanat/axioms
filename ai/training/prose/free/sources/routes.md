# Must the passage go back to an earlier source?

We added this check after the small pilot and before full development counts.
One [minimum partition](plan.md) can jump back and forth between a training
paragraph and a supplied paragraph. Could an equally short partition have stayed
in training, or made just one jump?

Use **T** for all training paragraphs and **A** for the originally supplied
article, including the paragraph prefix. A piece must fit within one paragraph.
It can start anywhere. Two adjacent pieces can use different sites of T without
a change of source in this question. Several pieces in A may likewise come from
different paragraphs. This is a test of necessity under an explicit set of
sources. It uses no origin choices, hidden words, labels or votes. Even a writer
given less text undergoes the same retrospective check.

For a passage of k positions, count the minimum pieces needed from either
source, K. Next restrict the permitted source orders to T, A, TA, AT, TAT and
ATA in turn. Each letter permits **any number of pieces**, including zero, from
that source. With TA the passage can stay in T, stay in A, or visit T and then A
once each. If a spelling is absent altogether, the passage cannot be assembled.

These restricted minima can also be computed by looking at the longest observed
ending. For example, a TA partition either uses T alone, or can end in the
longest observed A piece. Extending that piece to the left can only shorten or
remove earlier pieces. The remaining prefix still has a permitted order. Take
the cheaper of T alone and one plus the best TA cost for that prefix. Use the
same reasoning to permit a return to T or A.

1. If neither T nor A achieves K, every shortest partition must use both
   sources. If neither TA nor AT achieves K, every shortest partition must also
   **return to one of the sources**. Distinguish obligatory orders, alternatives
   and cases needing more than two changes.
2. Repeat the necessity checks **at any number of pieces**, by asking which
   orders are impossible even when a single word is allowed as a piece. A word
   available only in training on either side of a spelling available only in
   this article would force T then A then T. This check prevents a preference
   for longer pieces from creating the appearance of necessary exchanges.

Show the counts on all nonempty drafts and through the first twelve real
positions. Report each panel separately, including the original text and
unassemblable passages. Compare combined6 against history6 on the same random
openings reaching twelve. The move panel is especially useful for inspecting
what happens after a confirmed exchange. Even a forced order proves only a
constraint on reconstruction from these sources. It cannot identify a writer's
actual chain of decisions.
