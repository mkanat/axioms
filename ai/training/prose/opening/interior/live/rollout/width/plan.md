# Where does an agreed prefix leave the original observations?

The [literal path argument](../../../../../paths/argument.md) shows that a move
preserving the longest exact match cannot introduce words outside an original
training continuation. The [commitment](../plan.md) and
[single-intervention](../exit/plan.md) comparisons ask when to consult a writer
again. A more basic question concerns which observations are still available
when two collections of proposals stop agreeing.

We have seen the development comparisons, including their aggregate
unobserved-six counts and the conditional scores at the first unsupported
column. This is an exploratory audit of those fixed decisions before test. No
writer or commitment changes here.

## What is visible when the proposal is made?

On a double tie let G be the leading alignment proposals, A the literal leaders
at width W and D those A replies with at least one training occurrence outside
every retained alignment article. Pair selects one G reply by repeatedly
counting matching prefixes in G and D. At partial agreement the first k
positions, 1 through 5, also appear in D. For the chosen branch **there is no D
reply agreeing through k+1**. All its earlier prefixes would otherwise have
survived.

This does not mean there is no literal support after W. At the original request,
before giving any writer the next positions, distinguish:

1. A member of A supplies k+1 positions. Its literal supporters must be confined
   to the retained articles.
2. A does not, but One by column does. This is positive evidence from a
   lower-ranked literal continuation.
3. Neither does and every literal site contributes to A. Continuation of this
   branch for k+1 positions at the original W is impossible.
4. The remaining cases are unresolved by these counts.

Include End as a position in the preceding comparison. Check when a returned
position of X occurs at this disputed column. Repeat the same procedure for the
longest shared prefix instead of Pair.

## What actually happened in the author text?

Only for evaluation, W(j) denotes the width at the cut after j further authored
real positions, with W(0) = W. Then W(j) ≤ W(j−1)+1 and there are distinct ways
a reply can depart from training.

- The first W(j) < W+j loses every original literal site.
- While j < W(j) < W+j, some but fewer of the original preceding words remain
  with the reply.
- W(j) = j keeps the reply but no preceding word.
- The first W(j) < j makes the reply itself absent from all training paragraphs.
  No longer exact reply can recover that support.

These are descriptions of the reference trajectory, not prompts supplied to a
writer. At initial partial agreement and after k authored words match the chosen
prefix, check W(k)=W+k and compare W(k+1) in the four cases including full
retention. Require a real next position in this analysis. Measure how often
continuing G or D is correct at the next position. Compare asking again with
Pair, One, One by column and the original opening by column on these identical
reached cuts. Aggregate the changes on all reached positions including terminal
ones separately and reproduce the earlier conditional counts. Keep the visible
classifications separate from groups depending on the author's words.

For every double tie with six real positions left, separate the first loss of
the original W from the first absence of the reply alone. Compare these
positions to the initial shared depth, especially exact sixes from the original
G response. Verify absence at six against the independent exposure screen.
Include k=0 and complete agreement for calibration, the shared-text screen,
first partial agreement per article chosen before checking the reference, and
cases where X returns. These counts can be dependent and contain very few exact
novel replies.
