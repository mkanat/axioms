# Two directions of the search

Read the [plan](plan.md) and [shared data conventions](../../files.md) first.
These are experiments with
[the paper's position sets and changes of origin](../../../../symbols.md). Each
occurrence has a position. Its case-folded spelling supplies Mass for this
study. We use no word classes learned elsewhere.

## From the second position to the first

Fix a One ballot, including the complete X and Y and the displacement h. Let A
and B be the immediate neighbors of the earlier X. If X starts the paragraph, A
is Start. Let U be the final three visible positions. The following is the
strongest match to the proposed writing through six positions.

```text
prompt      A X B   ...   U | D X E
One         A Y B   ...   U | D Y E
outside     A Z B   ...   U | D Z E
```

The rightmost six belong to the prompt after substitution. When widths differ,
look beyond the six in the other articles as necessary. E is the part after X
that still fits, possibly ending early. E can be empty, for example with a
return at the sixth position. In that case agreement through six amounts to
agreement on D and the proposed location. A separate check compares the Mass
_after the complete return_ in the two training paragraphs, including End.

[The search](look.cpp) groups requests by U. The position index gives every
occurrence of that triple in physical order. Extend each possible second use
back to every qualifying first use with
[the previous-occurrence index](../find.hpp). Compare full spellings and exclude
all articles containing the longer ending. Count articles in each cell of
[the record](shorter.hpp). A column for X or Y itself is a control. All other
columns require a Z different from both. Keep the actual positions for up to two
witnesses per condition. Mark variation if two articles show different Zs. This
can happen with just one spelling on the second article and several on the
first.

In the shifted comparison U is the last three of the visible text followed by D,
taken together. The return offset is now zero and D is empty. A qualifying
unshifted placement also qualifies here. The two searches can use the very same
occurrence and their agreement does not constitute independent support. The
shifted search can accept additional occurrences which need less of the original
opening. If U at the initial cut is already the whole One ending, no unshifted
occurrence outside the excluded articles exists.

## From the first position to the second

The original search counts demonstrations. It does not count how often the first
position could have supplied something and failed to do so. The
[reverse search](reverse.cpp) was added during development to ask that question.
On the original support rule's declined proposals, repeat each search that found
at least one outside article agreeing on A, B, h and D.

- Find **all** A Z B before U in the same paragraph for every training
  occurrence of U. Enforce exactly the same exclusions, spelling and width
  requirements as before. A paragraph ending immediately after U still counts as
  an opportunity.
- Count articles with a first Z, then the subset where D also agrees. Look for Z
  at the proposed offset, unchanged Y at that offset, Z displaced by one
  position, or Z elsewhere within six. Keep X as a separate check. Several
  outcomes may occur on the same article.
- Separately hold fixed the distance from the end of the earlier Z to the
  proposed position. In the recipient, this is the distance from the end of the
  earlier X to its proposed return.
- Require the two directions to agree exactly on the count of articles placing Z
  at the proposed location after D, both with and without the distance
  condition. One starts from repetitions, the other from possible positions.

These are counts of articles satisfying existential conditions. An article with
five qualifying earlier phrases and one correct return can supply one vote to
each of several cells. A ratio of article counts is not an estimate of how often
an individual word repeats.

## Finding a position independently

Let T be the longest ending witnessed by at least three training articles.
[Reopening the decision](reopen.cpp) requires T to be strictly shorter than the
One ending. Retain the same 256-site limit and best alignment at each T site.
Drop every article containing the One ending and keep only nominations to return
a different earlier Collection. Compare two orders.

1. Choose the pair of positions with the most articles. Hold the earlier start
   and entire width of X and its new displacement fixed. Within that group,
   choose the marked six with the most articles.
2. Choose the marked six and complete placement with the most articles directly.

Resolve article ties by earliest site. A single article can illustrate several
possibilities and counts at most once for each. Verify the complete earlier and
returned Zs even when a marked six truncates X. The strongest test requires two
articles placing different Zs. The routine also stores the weak proposals.
Publishing all of them as replacements would discard useful longer matches.

An additional [check](carry.cpp) takes only the choice of X and displacement h
from this shorter decision. If X fits entirely before the longer ending, search
the winning One donor again for an earlier Y with matching neighbors and another
Y at h. Compare any suitable other site of the same longer ending. Use the
original ordering by complete gap, then extension, site order and original
within-site ties. A weaker control asks whether the longer donor has a single
distinctive interval after the same D and immediately before the same following
Mass. It does not require that interval to occur earlier.

## How to read a score

For each experiment the proposal remains fixed during
[measurement](measure.cpp). The common
[whole-opening comparison](../../score.cpp) includes every unchanged question.
In comparisons on additions, the prior One support rule had already declined the
transfer and left One untouched.

- `n` and `n6` count all questions and those with six real positions remaining.
  `changed` and `changed6` count disagreements on those sets. `changed1` counts
  differences at the very next position. `gain1` and `loss1` cover all cuts.
  `gain_end` and `loss_end` require the whole six or exact earlier End on all
  cuts. `gain6` and `loss6` require six real positions. `right6` counts the
  proposed writer's hits including unchanged successes. `up` and `down` count
  articles with net improvement or deterioration at six.
- `X` and `Y` are full phrase matches at the proposed displacement, checked even
  past the six when needed. Both may hold when one begins the other. `nearX`
  checks one earlier or, for an immediate return, one later. `lead` counts
  correct D. The `room` group has room even for the longer Collection and one
  extra position. Its `inside` subgroup permits moving one earlier and one
  later. `also_right` selects hits one later.
- `vs_` groups hold questions fixed and vary just the comparison. The donor uses
  its original words. Prepend puts X before the complete donor reply. Insert
  puts X at h and keeps Y. The neighboring control moves X across one actual
  donor position. Shift starts the copy one position later in the prompt. First
  starts at the very beginning of the prompt.
- `clear` excludes a previously seen whole paragraph or a shared 32-position
  run. The author's six is checked by the shared
  [overlap search](../../overlap/). A separate [lookup](exposure.cpp) checks the
  proposed six even when the author ended earlier. Only six actual positions
  count as new in either test.
- Cluster counts use changed questions with six real positions. For a frame,
  hold fixed A, B, U, h, X width and the issued six with the positions of X
  masked. Group also by test article, predicted location, U itself, donor
  article or donor Y. Deleting the best ten removes up to ten positive net
  contributors for that grouping.
- [Matched comparisons](match.cpp) use unguarded changes with six positions
  left. Pair different test articles on One width and site count, votes for the
  marked reply, h, both phrase widths, X at Start, agreement to Start and
  through the gap, tie, fixed-Y screen and whether the chosen site supplied
  literal One. Repeat with identical U as well. Visit strata in lexicographic
  order, taking the first available question per side in article order and using
  an article at most once per comparison. These contrasts control some
  observable differences. They cannot establish causality.

## More than one step

[Continuation scoring](survive.cpp) asks how long exact matches persist through
repeated decisions, committing either one or six positions at a time. A writer
uses the next saved decision only if its committed text so far is exactly the
author's. This is exact by induction. At the first disagreement, no later
decision can make that entire continuation correct again. It makes no claim
about readability after an error.

Compare the prior writer, using the added decision only on the initial opening,
and using it whenever applicable. `again` and `against` compare the last two.
`two` counts successful continuations in which at least two turns changed the
committed text. For all-opening paired differences at up to 24 positions it
suffices to visit the union of starts from which a changed reply could be
reached within 24 positions at the given stride. Other openings add no gains or
losses. `denominator` includes all eligible openings, `checked` counts this
subset, and each writer's raw hits are restricted to that subset. `real`
requires the stated number of real positions. `end` accepts the correct earlier
End and counts all cuts. The changed, article and site groups restrict the
starting prompt to the first decision itself being different.
