# Can we write a new ending by moving the opening phrase?

[Similarity from Symbols](../../symbols.md) distinguishes a position of one
occurrence from evidence about where a symbol can go. Aligning Collections also
admits different distances between the endpoints. We test whether the wording
between two origins tells us when, where and in what surrounding words a
**particular** Collection should occur again.

This records the primary comparison and secondary checks after inspecting
training and development. We have seen results from other experiments using the
same 2023 article splits, including examples of introductions. No writer in this
study has been evaluated on its test partition at this point. This is a new test
of a procedure on a reused corpus. Related studies on
[longer alignments](structure/), [alternative controls](suffix/) and readers
have their own plans. The numerical cutoffs, aggregation, tie decisions and
replacement procedure below are experiments built on the paper.

## What counts as an opening

Use the [2023 lead corpus](../corpus/README.md) with page IDs assigned to train,
development and test in advance. Row and token numbers start at zero. Apply
Unicode case folding to the tokens, retaining the existing punctuation. Training
removes exact whole-row duplicates according to the corpus recipe. The writing
unit is one complete introductory paragraph, even across periods. The writer has
neither a title nor an article body. Article boundaries prevent any alignment
across two introductions.

Every nonempty prefix is a writing request, including the full row where the
first answer is End. The cut q is the number of visible tokens. The writer has a
budget of six new positions including any earlier End. It sees neither the
number of remaining words nor an answer list.

## The two visible origins

Start at the first Mass of the row. Let X consist of the first w tokens, 1
through 5. Require all-letter Masses at its edges and at least one all-letter
Mass in X observed fewer than 100,000 times in training. A spelling absent from
training is eligible and counts zero.

Use two Collections B and C with positions held fixed relative to the end of X
and the cut respectively. Initially B consists of the two tokens immediately
after X and C of the last three tokens before q. Require X, B and C disjoint and
in that order. The intervening Collection G may have any length including zero.
Training and writing can have different X and G lengths.

```text
visible                          continuation
X B G C                    |     D X E
```

A training return means the full spelling of X occurs again beginning at q+h for
h from 0 to 5. Count the earliest such start. D stands for the h positions in
between. A training X may end beyond q+5. At a fixed frame (B,C), count a vote
per (training row, q, w), retaining even the rows and cuts without returns.
Admit a frame only if at least three different pages and at least three
different Xs show a return. These are separate conditions.

For a new prefix, try all qualifying w. Extend B to the right and C to the left
up to 12 positions each. Require the same three-page and three-X conditions in
each extended frame. Require disjoint Collections on both sides throughout.
Choose the frame matching the most B and C positions in total, then the longest
C, then the largest number of returning training positions, then the shortest X.
This decision always precedes any comparison with a hidden answer.

## Six-position writers

- **Literal** takes the six positions after q in each training witness, stopping
  after End. Choose the most common whole answer.
- **Move** treats the first return as a sequence of positions in the opening
  Collection. Give this sequence the **new** width w. Keep the earlier words D,
  then repeat X, then keep the original words E following the donor's return.
  Truncate this result to the same six-position budget. When counting votes,
  each position of X has its own symbol, distinct from all literal
  continuations. Nonreturning rows contribute their unmodified answers. Only
  after choosing the most frequent proposal do we fill the positions of X from
  the visible opening. Even a partial X can appear at the right edge.
- **Suffix** (`end_whole`) uses the longest final Collection of the opening
  observed in at least three training pages. It counts the next six positions in
  those occurrences literally. All lengths are allowed. This was the strongest
  of our [three suffix controls](suffix/plan.md) on six real positions in
  development. Abstain when even one token fails the condition.
- **Prefer** uses Move only when a winning Move proposal includes part or all of
  X and at least two training positions vote for that whole proposal. Use Suffix
  elsewhere, including every opening with no qualifying frame.

Each tie is decided by the earliest contributing training site, in order of
page, cut and width. Multiple occurrences on one training page can contribute.
No votes reflect agreement with the answer.

## Endpoints

The **primary endpoint** is the change in the number of exact six-token
continuations, Prefer against Suffix, over **all** cuts with at least six
further real tokens. A sentence mark is real. End is a separate symbol. Report
gains and losses and how many pages have a positive or negative net change.
Include abstentions as misses. Also count every opening's first position
including End, the first two and three when that many real tokens remain, and
the whole requested reply through six including any earlier End.

Pair both writers on the subset eligible for a frame, the subset where Prefer
invokes Move, and on a check excluding leads with a complete or 32-token match
in [any training paragraph](../corpus/articles/README.md). This last check can
use the unseen remainder and is for reporting only. Also report the first
invocation per page and the earliest invocation per predicted (page, return
start, w), before conditioning on the remaining length. Overlapping cuts,
repeated subjects and groups of similar pages are dependent observations.

### Mechanism checks

- Compare Literal with Move on the same frames. **After** performs the
  substitution only in the first witness of the winning literal answer.
  **Shift** replaces X with the same number of tokens starting one position
  later in the visible text. **Base** keeps the chosen width of X but shortens
  the origins to the initial two and three.
- **Column** and **Step** use Literal and Move proposals respectively. Decide
  one position at a time and retain just the proposals that agree so far. They
  do not look again in the reference. Also compare this procedure (and full
  realignment) on the ordinary suffix. On all cuts, switch from suffix columns
  to Move or Step at the same Prefer decisions, and from suffix columns to Step
  where Step itself meets the two-vote return rule.
- Vary the decision to switch. Try any returning proposal, an untied one with
  two votes, an outright majority, and **Share**. Share adds to Prefer the
  requirement that Move had a strictly larger share of its available votes than
  Suffix did of its own. These checks include a stronger development result than
  Prefer. Prefer is the simpler decision chosen for the primary comparison.
- Among complete proposed returns, measure the correct **placement** separately
  from getting all surrounding words right. Compare with copying immediately,
  shifting the start one position cyclically, and using the start predicted for
  a different page at the same w. For the last comparison average over every
  such eligible proposal. Count each complete occurrence of the chosen X as a
  possible right answer. Report multiword returns separately.
- Search the entire 310-million-token training introductions and then all 3.56
  billion training tokens for the six-token answers, proposed six-token
  sequences and X itself. Require exact case-folded identity within a paragraph.
  Separately remove replies present in the visible opening. A new reply need not
  be a new underlying construction.

## What was visible during design

In development, the 274,823 eligible openings included 234,165 with six
remaining real tokens. On these, Literal got 13,359, Move 15,569 and Suffix
22,592. Returning proposals had a different pattern. On 17,807 cases with two
votes and at least six remaining tokens, Move got 2,576 against 502 for Suffix.
Prefer gained 2,074 over Suffix on the whole population. Share gained 2,180. In
a separate comparison under development, preferring training rows with the
smallest intervening change also improved on Prefer. We are keeping that
comparison separate.

An early analysis of X checked one- and two-word Collections only at paragraph
starts. We corrected that before testing. Rechecking all locations also
recovered 959 one-word and 1,794 two-word Collections inside paragraphs. All
332,013 six-token lookup results were unchanged. The writing decisions never
used this diagnostic.
