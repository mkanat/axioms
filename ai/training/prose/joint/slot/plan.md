# Can one differing position identify another?

In [the single-position experiment](../exchange/plan.md), a different Mass in an
aligned opening, X in the prompt and Y in training, can indicate that a later Y
should become X. What if the training word Z **is a different Mass** from both X
and Y? Can the earlier alignment identify an F to use instead? This test uses
the paper's
[reciprocal process](../../../../symbols.md#a-recursive-process-for-learning).
The suggested common role of X and Y is a hypothesis. How well does using it as
a new origin work?

Here is a constructed example. Suppose `P` is a shared prefix.

| Source                   | First Mass | Between | Next     |
| ------------------------ | ---------- | ------- | -------- |
| Opening after P          | Lisbon     | ,       | ?        |
| Training after P         | Madrid     | ,       | Spain    |
| Another training article | Madrid     | in      | Spain    |
| A third training article | Lisbon     | in      | Portugal |

A one-difference writer can offer `Spain`. If it uses the position of Spain
relative to Madrid again with **different** intervening words, it may propose
`Portugal`. No list of cities, countries or grammatical categories enters the
test. This example was invented for explanation and is not a result.

## The first alignment

Take [all the same openings](../../files.md). Use the donor selected by
[Main with successive columns](../gap/plan.md), preserving the final Mass. This
uses the site which survives all six columns, through earlier End, regardless of
the number of unseen words left in the author's paragraph. Compare its maximal
alignment `P Y Q Z` with `P X Q` in the visible prefix. The distance from Y to Z
is d. Require 2 ≤ d ≤ 5 and nonzero, pairwise distinct X, Y and Z. Require X and
Y to occur **one to 2,048 times each** in training. These are the same range of
signed constraints as in [the five-position study](../shapes/plan.md) and the
same bound on visits to one Mass as in
[the first earlier-origin study](../plan.md).

## The next alignment

Find `X B F` and `Y B Z` on two training articles. Require both to differ from
the donor article and each other. In the main question the length of B is d−1. B
must differ from Q. All of B, F and Z must be ordinary Masses in the same
paragraph as their respective X and Y. Exclude X, Y and Z from F. Keep
punctuation. No spelling distinction besides case folding is used.

For each possible F count one vote for each qualifying occurrence of X,
regardless of how many Y witnesses it has. The most votes wins, resolving ties
by earliest supporting X occurrence. On silence retain the specified baseline.
The primary question concerns the **next Mass** against the donor's Z. Also
count gains and losses against One and the stronger selected literal and joint
writers. On the same questions inspect the following alternative ballots.

- Every `X B F` outside the donor article. Then require the shared B with a Y
  followed by any real endpoint, or specifically one other than Z.
- The first m of these shared-B occurrences in training order, where m is the
  number of X occurrences meeting the main comparison. Compare the most common
  spelling across all of training and the closest in total count to Z among the
  shared-B candidates too.
- Move the Z one position later, keeping the same B and inserting an arbitrary
  Mass before Z. Separately look for `Z B Y` in place of `Y B Z`. These can
  abstain. Report them on their actual overlap with the original ballot.
- Allow F to equal Z. Also ask whether the principal winning F received support
  from different X articles and from different B spellings.
- In a separate question try a distance j **different from d** in both of the
  extra training rows. Use j = 3 when d = 2, and j = 2 otherwise. The original Q
  and original d remain fixed. Does the new F already occur at displacement d
  after X anywhere in training? Test the first position here even where the main
  comparison abstains.

These controls follow earlier tests of
[alternative partners](../../partners/plan.md) and
[direct positional evidence](../../../bridges/plan.md). They separate the force
of the shared inner positions from the count of endpoints after X and the
specific alignment of Z with Y.

## Outcomes

Use the [existing scoring design](../follow.md). Keep all cuts in the literal
comparisons, paired gains and losses where the rule makes a decision, article
signs and the first decision on each article. Check clear paragraphs, alphabetic
choices and placements after `X Q` absent from training. Also retain the
stricter case where even `X Q` has no training support. The last distinction is
fixed by whether d exceeds W.

For a secondary six-position comparison, take the **same** donor continuation
and change only Z to F. Compare it with taking the entire continuation from the
winning occurrence `X B F`. Include only real author sixes in this comparison
and test for novelty of the proposed sixes independently. The author does not
supply an endpoint, an alternative, or the number of real positions remaining.

This plan follows the development review of the one-difference study. A small
rehearsal and a cost survey concern separate observations. No result here
changes the [selected live rule](../selection.md).
