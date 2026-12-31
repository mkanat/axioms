# Can an earlier exchange provide a second one?

The [interior comparison](../README.md) at two anchored ends sometimes selects a
better continuation. Yet most errors are shared by **every** proposal in the
tie. The [paper](../../../../symbols.md#combining-the-matrices) lets us align
symbols using their positions relative to other symbols. A training word at a
known position can recur in the answer. Can a Collection occupying homologous
positions in the visible interval recur in its place?

This is a separate extension after the earlier 2023 study, using its same
Wikipedia pages. We have seen its test results. We used development to choose
this extension and record it here before evaluating these new combinations on
test. A related [paragraph experiment](../../../prose/returns/plan.md) uses all
witnesses to a common suffix. Here the source of the proposed recurrence must
lie strictly inside the two-ended alignment, with additional agreement in that
interior. We retain the **single training site** from the previous choice
throughout.

## Constructing positions

Use each nonempty prefix as before. Fix the [earlier rules](../plan.md)
including when to take One. Use the selected Tie site wherever the two-ended
decision was active. This includes single-site votes. When several sites support
the winning continuation, use the representative saved by the earlier Tie
ranking. The words at this stage are exactly the same as before.

```text
opening     aligned left    interior      aligned right    proposed reply
X             ... B ...     I U K           ... C ...    |    D U E
Y             ... B ...     H V T           ... C ...    |    D V E
```

Here `I U K` is J in the earlier comparison, `H V T` is J′. The matched
positions at the two ends are excluded, as is the entire matched suffix of width
W. The same widths are removed from the training example. The diagram shows one
possible placement of an exchange **inside** those remainders.

- Enumerate V of length 1 through 5 wholly inside J′ which also appears in the
  selected answer beginning at a position h from 0 through 5. Confirm its full
  repetition even beyond the six-position horizon. The earlier proposal already
  represents any repeated opening Y by positions of X. These markers are
  distinct from all words and cannot be part of V. Keep up to ten positions
  after that first exchange to permit a subsequent shrink. Retain a single End,
  never crossing paragraph boundaries.
- Enumerate every U of length 1 through 5 wholly inside J. Require U and V each
  to begin and end with an all-letter Mass and contain an all-letter Mass
  occurring fewer than 100,000 times in training introductions. Count an unseen
  spelling as zero. These are the opening constraints applied again, now at
  internal positions. An identical U and V is an admissible proposal to keep the
  original reply.
- Starting immediately before U and V, superimpose I and H from right to left.
  After U and V superimpose K and T from left to right. On each side record the
  number of agreeing positions and the length of the uninterrupted match from
  the new origin. Require at least one matching position from inside J, in
  addition to whatever agreement occurs at U and V themselves. Also count how
  many of the two older displacements apply. On the left this means `|I| = |H|`,
  on the right `|K| = |T|`. These equalities place U and V at like signed
  distances from the matched B and C respectively.
- Choose the greatest sum of the two uninterrupted lengths, adding the width of
  U if U and V are identical. Then prefer the largest total count of agreeing
  positions outside U and V, then more preserved displacements. Resolve
  remaining ties by earlier return h, shorter combined width, shorter U, later
  position of U, later position of V.
- **Primary decision.** Only use that winner if **each** side either agrees
  immediately inside J and J′ or preserves the old displacement on that side. If
  it passes, replace V with U, moving later words by the difference in widths.
  Keep through six or an earlier End. Otherwise leave the earlier answer
  unchanged. No second choice. Choosing before checking both sides allows the
  evidence for an unsuitable winner to prevent a weaker transfer.

## Comparisons

Measure the change in exact six real tokens across all 2,774,261 test
opportunities. The paired counts on the subset with at least one admissible
placement are sufficient since the other choices are unchanged. Compare counts
and pages with gains or losses, the first change per page and the first change
per proposed return position (row and cut plus h), selecting before checking
remaining length. Report the earlier overlap and withheld-answer exposure
checks. Also count exact first positions including End, two and three real
tokens and whole responses through any earlier End.

- Remove the final two-sided requirement. Separately use only single words,
  require two immediate agreements, require a preserved displacement, or require
  an additional agreement beyond the uninterrupted matches. Prefer total signed
  agreements, with immediate matches second, with and without the final
  requirement. Try preferring preserved displacements first.
- Restrict to the placements with two-sided evidence **before** deciding.
  Compare this with dropping the scattered agreements from the ranking, or
  counting agreement on each side without regard to positions using the multiset
  intersection there. The same initial requirement of one interior match and the
  same eligible placements apply. These controls isolate the ranking after the
  restriction.
- Hold the selected widths and return place fixed. Instead take the Collection
  one position later in J (one earlier if necessary), reflect its starting
  interval within J, or use the next eligible start for this width, wrapping and
  retaining the prior response if there is none. These controls apply only to
  admitted exchanges with different U and V.
- Keep descriptive panels by the two widths, whether a whole U fits, whether
  earlier words were generated correctly through h, differing original suffix,
  actual immediate neighbors in the full prefixes, position of U, uniqueness of
  U and V in their respective earlier texts, ambiguity before positional tie
  decisions, and whether the first choice used X. Several opportunities can
  represent the same return. Count how many additional exact recoveries **any**
  permitted placement on these witnesses could make before ranking.

## Why require evidence on each side?

Of the development cuts where our restriction to two nonempty interiors left a
previous choice, 22,073 had at least one admissible placement, 20,066 with six
positions left. Choosing only by immediate, scattered and preserved evidence in
that order, without the final check, gained 78 and lost 151 exact sixes.
Choosing by total matches first gained 76 and lost 214. We explored these
rankings, favoring the earlier origins or adjacent flanks, several restrictions
on which of the winning placements to trust, and one-word versions. Keeping the
first ranking and requiring evidence on each side **after** ranking gave 74
gains and 27 losses, including 43 gains and one loss where the author's six had
never occurred in training articles. Restricting before ranking gave 74 gains
and 72 losses. The choice reflects this development inspection. On that split
only 117 misses had any admissible placement giving the exact reply, of which 80
had the required evidence on both sides.
