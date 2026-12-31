# Can a visible word settle a specific disagreement?

In
[the Bjerringbro case](../../after/checks/README.md#a-clue-left-outside-the-alignment)
a repeated name is followed by two competing proposals which both start
`competes in the`. One offers `men's` and the other `women's`. The prior
[interior alignment](../README.md) gets all six right while ignoring the actual
earlier occurrence of `women's`. Can the visible Mass itself select its later
position? This differs from [transferring a return](../returns/plan.md), where
we required a corresponding spelling repeated in the training witness. Here we
keep the candidate words fixed.

This follow-up reuses the 2023 Wikipedia introductions after seeing numerous
test results, including those above. We choose the questions and checks here
after development, before running the new test decisions. We use the
[paper's observations of positions by column](../../../../symbols.md#1-similarity-by-column)
and [Mass](../../../../symbols.md#alignment-by-mass). The restrictions,
priorities and controls below are our experimental choices.

## Which positions are visible?

Keep every active tie from the [earlier experiment](../plan.md) and the same
trimmed interior J. Keep each proposed return represented by distinct symbols
for the positions of X until the vote is complete. Post-return requests start
after X as before. For these, the interior was derived at the cut **before**
that X, with any previous generated intervening words included.

Find the first position h where the leading whole replies differ. Retain a
literal contest only when **all** co-leaders offer an ordinary spelling there.
An End or a position of X at h keeps the previous decision. Earlier or later
markers are still allowed. If a candidate word at h also occurs in J, prefer the
proposals with that property. Settle remaining ties by the previous positional
procedure. If all or none qualify this keeps the same choice. Call this **Cue**.
Matching punctuation is allowed. We never infer that there is only one
acceptable word.

To see that the procedure gives the previous writer when there is no cue,
consider each leading proposal in turn. Among its supporters, keep those with
the highest previous rank comparing J and J′. Rank the proposal by that rank,
number of supporters attaining it, then earliest such supporter. The winner is
exactly the previous **Tie**. This calculation works also after restricting by
the presence of a word at h. We check the earlier Tie address, and the
corresponding address after the column comparison below, on every recorded
contest.

## Comparisons

- The main comparison is Cue against Tie on both the next position including End
  and **six real positions**. Report changes, gains, losses and page signs. Also
  check two and three real positions and agreement through six or earlier End.
  Count correct disputed words at h when six positions remain and **every**
  earlier position in the reply was correct. All methods have the same earlier
  positions up to h. Keep any earlier generation fixed. As before, a mistake up
  through the returned X prevents credit after it.
- Compare a cue only for spellings used fewer than 100,000 times in training, a
  cue in J and absent from the rest of the opening, in the rest alone as a
  source of evidence, or anywhere in the opening. Try using the next candidate
  position h + 1 for the cue. These change only the criterion of preference. For
  a longer recurrence, align the word at h with each occurrence in J and count
  agreeing positions, or just the contiguous run through that occurrence.
  Compare against reversing J and against counting the multiset of common Masses
  when the disputed word occurs.
- Try favoring the proposals with the most support for the first one, two,
  three, four and five positions, in order. Support uses all earlier retained
  witnesses, including nonleaders. Try Cue before or after this comparison.
  Always retain Tie for residual choices.
- A common word is also more likely to occur earlier. Prefer the most frequent
  Mass in training if offered, or rank all candidates at h by total observed
  positions in training. Try these rankings also after the earlier column
  comparison. Report the opportunities where the most frequent Mass was never
  offered at h, and for first-position changes list the ten spellings chosen
  most often, before inspecting gains and losses.
- Include the overlap and earlier exposure screens, first Cue change per page
  and per disputed position, singleton and repeated proposals, cues absent in
  the donor's own J′ for the new choice, and positions with a unique disputed
  spelling present in J. First changes are selected before inspecting the
  available length or earlier generation. For the known example change the
  earlier `women's` to `men's` in the same contest, reevaluate the earlier
  ranking too, and see whether the answer follows.

## Development motivating the controls

Among 61,939 literal contests, 20,713 contained a cue and 11,317 changed the
reply. Cue gained 635 first positions against Tie (18,702 vs 18,067). In
contrast Cue **lost** 23 exact sixes (557 vs 580 of 56,304). The column
comparison alone gave 20,040 first positions and 561 exact sixes. Adding Cue
after that comparison gave 20,395 and 555. Cue after observed returns gained two
exact sixes and after generated returns broke even.

One spelling, `the`, accounted for 492 of the 635 net first-position gain. We
added the frequency controls in response to that finding. On development,
prioritizing `the`, the most frequent Mass, gave 18,769 first positions and 579
exact sixes. Ranking by all occurrence counts gave 18,682 and 491. There is
little reason here to equate the gain against Tie with use of a specific earlier
clue.
