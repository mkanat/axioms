# Has this width been observed with a different inside?

[The first-opportunity check](returns.md) found a striking division. Among first
eligible proposals in calibration, the author's next two real positions agreed
with movement in 99 of 362 cases where the width had positive support, compared
with 25 for keeping the original words and 69 for moving by the usual width. At
unseen widths the counts were 10, 46 and 3 of 343. On development they were 23,
12 and 18 of 94 at supported widths and 4, 8 and 0 of 72 at unseen widths. These
counts prompted this final check, specified before making these additional
comparisons.

[Alignment of Collections](../../../../symbols.md#alignment-of-collections)
suggests comparing two observations of the same ends at previously occupied
positions. There are at least three ways a proposed continuation might agree.

- The same omitted text might have been seen with the same words following it.
- The ends and width might have occurred with different words inside.
- The same two ends might have appeared with another width, leaving this
  particular distance unwitnessed.

For an invented example, suppose we observed a writer resume after
`( born in France )`, and another after `( born abroad )`. If the first pattern
was more common, a fixed distance from `(` would regularly skip five tokens. On
`( lives abroad )` the ends are four tokens apart when counting both
parentheses. That width has support, and the inside is new among those
observations. Can observed positions help tell us where to continue in cases
like this?

## Decisions kept

Use only the sealed proposals from [the competition](competition.md). The
primary group here is `rival2` at the **first eligible exposure** of its two
edges on the page. Show the same breakdown for `all2`. A key that lost a
previous competition cannot re-enter the first-exposure group. No additional
decisions are made about where to move.

The main contrast here is the exact pair after a **supported, nonmodal** width
versus the usual fixed positive width on those same proposals. Require a second
breakdown with both positions able to supply two tokens. Also compare with
leaving the source alone, count six alphanumeric tokens as before, and measure
signed effects by page. A proposal at the usual width and one at an unseen width
remain separate controls.

The most demanding test of generality asks for a supported, nonmodal width with
an **unseen omitted sequence** and **unseen first word after it** among the
key's positive training observations. Report this even if it has very few or no
opportunities. This is a more specific question than counting all successful
placements at nonmodal widths.

## What could have been reused?

Reconstruct each positive first exposure in training for accepted keys,
including every token inside the omitted interval, both boundary tokens and the
next two source positions through an earlier End. Require exactly the recorded
first-exposure counts, widths in order and landing spellings. Confirm that the
original stricter keys have the same evidence in the broader table.

Partition supported widths by support from one or several articles, by exact
repetition of the omitted sequence among these positives, and by whether the
first following spelling appeared in any positive example for this key. Count
exact repeats of the omitted text **together** with the two following positions.
No sequence of width two has room for a new interior.

Check each of the supported and supported-nonmodal groups again for these
effects. The same proposal can contribute to several groups.

- Distinguish pairs of alphabetic ends, ends entirely made of punctuation or
  symbols, pairs including a numeric character and remaining mixed pairs, as
  [before](report.py). Also count questions where both the chosen and literal
  continuations could begin with two entirely alphabetic tokens.
- Limit attention to
  [clean introductions](../../../corpus/simple/plan.md#overlap-and-rivals).
- Remove each single contributing training key in turn. Record the smallest and
  largest remaining net effect relative to copying and to the usual width, the
  number of contributing keys and how many give each sign. Repeat the removal by
  right-edge spelling. These are checks for reliance on a single template.
  Different spellings can still belong to one larger pattern.
- After placement, mark whether both real _author_ tokens are entirely
  alphabetic. Check if the author's exact next pair appears anywhere in
  **either** training introduction collection. Repeat with the author's next six
  tokens containing letters or numbers and training introductions stripped in
  the same way. Never cross a paragraph boundary. Relate both positions to the
  same author-based screen. These groups describe the answers after placement
  and cannot tell a writer when to move.

Every correct span measured here is supplied by the ordinary article. Even a
sequence absent from the training introductions can be copied directly from that
input. No interpretation about unseen text generation or equivalence of Meaning
follows from these measures.
