# Are the particular words corresponding?

An editorial number identifies a passage. It cannot tell us which words to
align. Check the positions chosen by Gap in the primary BBE → YLT test using the
[two unabridged sources](../../corpus/editions/README.md). Readers receive the
actual passages, with token spacing and one pair of highlighted positions. They
see no method, scores, addresses or other alternatives from that passage.

## Selection fixed before test

Use the final ordering of Gap and its original best path. Require a uniquely
correct passage and no flagged overlap with training or development in any
edition. Select a word x in the question and a different word y chosen for it in
the offered row. Consider an alternative word z at a different position in that
same offered row, differing from y. Exclude x if it occurs in the other row and
either y or z if it occurs in the first row. Neither y nor z can share the first
or last two letters with x or contain x or be contained by it. They have to give
x **equal individual weight** under the comparison.

1. **Competing** requires that the writer had learned both (x, y) and (x, z) in
   other passages. Force it to use the particular occurrence of z and optimize
   the alignment of the words before and after it. Require the resulting total
   to fall strictly below the score of the selected path. Report separately the
   cases where the original support fraction for x with y was no higher than for
   x with z.
2. **Recovered** requires a uniquely correct answer where the literal comparison
   gave the reference no share of first place. Require z to be aligned with
   another word in the first passage that also does not occur in the second
   passage. Exclude z if x and z are a learned pair.

Within each panel choose up to 64 passages in fixed hash order, allowing at most
eight uses of x and at most two of the triple (x, y, z), counting a reversal of
y and z as the same triple. Select eligible examples within each row in
independent hash order. An address can be used only once. Fill Competing first.
Applying this screen on development gave 59 and 64 passages. These are
deliberately selected tests of alignment inside a correct answer.

## Reading

Use the fixed [rubric](rubric.md). Generate two separate sets of shuffled
packets, each with at most 32 examples per packet. Never send the same reader
more than one packet or two displays of a passage. Each of the two versions, x
with y and x with z, goes to two different readers. All readers are AI agents
from the same model family, with new sessions and only the rubric and the
assigned packet. Keep the response letters and packet digest. No adjudication.

The main comparison counts examples where both readings independently say **M**
for a direct correspondence. Also count both saying either M or P. Print all
judgment combinations, including disagreement and uncertain readings. Compare
the alternatives in pairs, preserving both successes and both failures. These
judgments concern the highlighted uses. They leave open the theological accuracy
of the wording or a general definition of either word.
