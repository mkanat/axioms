# Should two changes travel together?

This supplement came from inspecting an error on a development page after the
[main design](plan.md) was fixed. It uses the same recorded changes. The larger
check uses only the extra reserve. No decision in the original experiment
changes. [Program](joint.py) · [Tests](test_joint.py)

## The reason to try

On
[White House social aide](https://en.wikipedia.org/w/index.php?oldid=1327280143)
the introduction changes a year from 2014 to 2024. Four steps to its right the
count changes from 45 to 80. In a later account, both the old year and the old
count occur again, at precisely that distance, with the same three intervening
words. Signed changes just the year. The new paragraph keeps both old values.
Applying both would also miss this answer.

On the
[Lars Vilks Muhammad drawings controversy](https://en.wikipedia.org/w/index.php?oldid=1339121333)
page, a change in the spacing of Örebro-based accompanies a change from
published to featured. Both recur in a later passage about the same newspaper.
Signed transfers only the spacing. Transferring both recovers the local wording.
Withholding partial changes misses it.

Both examples are paraphrases of the [2023](../../corpus/articles/README.md) and
[2026](../../corpus/links/README.md) English Wikipedia releases by the
contributors to the linked articles,
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Comparison

In the original single-introduction ledger consider two consecutive candidates
with **different** old Collections. The first starts to the left. At most five
tokens intervene, so the nearest position of the second is within six places of
the first. Consider the earlier witnesses actually used by Signed.

- `distance` requires the same number of intervening tokens and the same order
  between these two intervals in both versions of the introduction and in the
  old paragraph being revised. It permits either interval's width to change.
- `bridge` also requires the same intervening Masses across the three passages.
  `different` contains the remaining distance matches.
- `moved` takes nearby candidates that fail the distance test. This comparison
  naturally includes different kinds of changes and does not isolate one cause.

Use the first eligible pair per page in each group. `all` admits every pair.
`partial` takes cases where Signed would change just one of the two.
`partial_positions` repeats the selection without the character requirement.
Select separately before reading outcomes. Groups can overlap.

With all surrounding text held fixed, issue four versions changing neither
interval, just the left, just the right, or both. `signed` and `positions_only`
choose among these by applying each rule independently to the two sites.
`complete` changes both if Signed would change at least one. `hold` changes both
only if Signed would change both. All other sites remain old.

Use two exterior positions at each end, including a boundary when reached.
Preserve the interior. Require the unchanged version to occur once in the old
remainder, with no other option present. Require exactly one option once in the
new remainder. Count everything else unresolved. `joint.tsv` gives all five
counts. `joint_rows.tsv` gives these local hits and, separately, capped
whole-paragraph gains and losses versus copying.

On development the distance comparison has 30 pages. Twenty keep both, three
change both and seven are unresolved. The partial group has only five pages. Two
keep both, one changes both and two are unresolved. These numbers prompted the
additional reserve comparison. Whether both changes are appropriate is separate
from whether that particular editor adopted them.
