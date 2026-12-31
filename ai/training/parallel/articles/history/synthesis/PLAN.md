# Can two indispensable words come from separate paragraphs?

## Scope and development decisions

This is a separate test from [agreement among earlier rows](../PLAN.md). We
broaden the openings because the preceding three Masses need not all remain
fixed. In particular, the last visible one can change. Development comparisons
included switching donors after a partial completion, looking for repeated
endings among different earlier rows, matching separate extensions at fixed
offsets, finding their endpoints from repeated Collections, and using 16 or 64
paragraphs. Taking pieces from two rows indiscriminately did far worse than
direct copying. The following rule did better on a small selected subset. We fix
it and its scoring before using the test articles here.

## Visible evidence

Consider every cut from 4 through 64 positions in a paragraph including a cut at
its end. Keep case and punctuation. Within each article, inspect at most the
preceding 64 paragraphs. No training outcomes are used to choose a proposal. The
letters below describe observed tokens or intervals.

```text
A        ... P X U T ...
R        ...   X U b ...
S        ...   Y V b ...
opening  ... P Y |
proposal          V T ...
```

- A comes from the preceding 16 paragraphs. It has a cut just after X at
  positions 4 through 64. The two Masses immediately before X and Y agree. For
  the main test extend this agreement to at least three positions, counting
  Start once.
- X and Y are alphabetic and differ even after case folding. X does not occur in
  the opening and Y has no earlier occurrence there. The last three positions of
  the opening never occur together in the 64 previous paragraphs.
- The contiguous extensions U and V have one to five tokens with alphabetic
  endpoints. Every prior occurrence of X continues with U. Every prior
  occurrence of Y continues with V. There must be a second paragraph R
  exhibiting X U and at least one paragraph S exhibiting Y V. R and S may
  coincide. A and S must differ.
- R continues with a Mass different from the first token of T. For the main test
  this same Mass b must immediately follow Y V in S. End counts as a Mass. The
  switch to V can thus change the width of the interval.
- Keep six positions from the joined output or through End if earlier. The first
  word of V must be absent from A and the opening. Within this output, some word
  in T must be absent from the visible opening **and every preceding paragraph
  containing that first word of V**. Compare case-folded alphabetic tokens for
  this check. Thus no one preceding paragraph together with the prefix can
  supply both words, even with arbitrary rearrangement. Record the position of
  the earliest such word in T as the proof length.

Rank eligible proposals by the length matched before X and Y in A and the
opening, then by the sum of consecutive agreements immediately before and after
the two Collections in R and S, up to four positions each. Next prefer closer
interval widths, more recent A, R and S in that order, earlier positions in
each, then shorter U and V. The wider diagnostic panel allows two earlier
agreements and removes the requirement of a common right boundary. It uses the
main answer where possible and otherwise the comparison without the boundary
below.

## Comparisons on identical openings

Report unchanged endings after X in A and after Y in S. For a separate
**direct** control use the occurrence of Y with the longest exact preceding
match, breaking ties by count of that continuation among the Y occurrences,
total equal signed positions, recency and earliest token position. Also try
transferring whole changed intervals from its opening to its tail, using the
last 64 positions through Y for that alignment.

Compare against three simpler combinations. **One** transfers one position from
S and skips one in A. **Equal** takes up to the width of U from S before
resuming A. **Without** drops the shared right boundary requirement and score,
retaining the left agreements. It ranks the broader candidates using the same
other preferences.

## Outcomes

The primary set includes only the main eligibility rule, with the target and
source paragraphs free of whole-paragraph repetition or overlap of at least 32
consecutive case-folded positions with training. Count the sources of every
proposed combination and the prior rows supplying the corresponding X or Y
observations. Apply exclusions only during scoring.

The primary outcome is exact case-sensitive recovery through six positions or
the paragraph End, whichever comes first. The principal comparisons are direct
and one-position transfer. Also report exact recovery through the proof length,
chosen without author text and held fixed for all methods. This can find a
successful combination followed by an error. Compare three positions when
available and six text positions with no End. For each report paired gains, how
many articles improve or worsen and the mean percentage point change giving each
article the same weight. Inspect the effect of removing the article with the
largest gain.

Show counts before exclusions, on the wider panel and on its remainder. Inspect
the first main cut per paragraph after exclusions, unequal intervals, four or
more matches before X and Y, an additional left agreement in R and S, and
whether R and S are the same paragraph. These are diagnostics. Recreate each
selected prediction before reading its target paragraph in a separate streaming
replay. Look for both the whole proposal and its proof prefix in the entire
training set after case folding and ignoring nonalphabetic tokens, within
paragraph boundaries. Report availability of the author answer among eligible
proposals separately from the selected hits. This study shares held-out articles
with other investigations. The few qualifying rows can establish examples of
construction more readily than a reliable advantage over the controls.
