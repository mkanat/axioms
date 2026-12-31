# Commitments for the paired-lead test

Read the [design](design.md) first. This plan follows the development-only
rehearsal. It precedes the shared full training-lead run for this experiment.
The source digests recorded before opening test questions take precedence over
an illustrative example or directory name. Our test partition is shared with
other Wikipedia studies. This is a new conditional comparison on those pages.

## Main question

Use **all** unconditionally paired first paragraphs. Count every nonempty
current prefix. The primary contrast is the number of exact **six** replies from
`marked` minus `base`, divided by the number of cuts with six real tokens ahead.
Paired votes can replace the baseline only if all three conditions hold.

1. The most recent current Mass has no occurrence in the old paragraph.
2. Between one and six current positions have appeared since the last match in
   the ordered alignment.
3. At least one paired training donor matches the visible state, the last
   current Mass and the next old Mass or its End.

`base` uses the nearest old ending, then a whole current training reply if
necessary, then holds the old origin if neither lookup answers. `marked` uses
the longest paired agreement among the donors and counts whole proposals before
spelling out their positions. Both use `base` on every other cut. A secondary
contrast is `marked_col` versus `base_col` on **next** including End. Both
instead choose the next column on the corresponding ballots.

For interpretation, compare with direct copying, the larger independent prose
ledger if available, literal votes from the same donors, transferring after the
literal choice, a one-position error in transfer and rotating the donors' old
tails. Require identical literal replies under rotation by construction. Compare
with the unpaired join and with support from three distinct articles. Report how
many new openings are affected, how often an answer is proposed, how often a
change helps and hurts, and how many pages have a positive or negative balance.
Keep all wrong answers in the denominators.

## Separate tests

- At a tie for the longest old ending of width W, take the ordered alignment
  just **before** W. It supplies an extra origin only if it ended in two
  adjacent matched Masses or more with at most six new positions since.
  `pair_hold` chooses the tied old end nearest that old origin plus W.
  `pair_width` also advances by the unaligned width. `pair_mirror` reflects the
  first displacement about the unshifted cut. Also check transferring
  displacement without requiring a prior pair, all remaining signed positions
  together, and unsigned distances. These variants resolve ties only.
- `restored` also tries a paired vote when the last Mass matches and the nearest
  old ending stops at the ordered origin. Require donors from three articles and
  a strict majority of occurrences supporting the same whole positional reply.
  `isolated` tests changing the column vote at a single old matching Mass the
  ordered alignment did not retain.
- `combined` uses `marked` where eligible and tries the unpaired join at other
  openings lacking the last Mass. Where an old ending matches it uses
  `pair_hold`. It takes the extra `restored` reply only if this still agrees on
  the origin. `combined_col` omits the join, permits `isolated`, and uses column
  votes instead. Each combination is a secondary comparison.
- `repeat` tries an earlier replacement in the same paragraph. Take an interval
  between consecutive agreements, of widths up to six on either side. A repeated
  old occupant in an upcoming reply can be rewritten with the new occupant. For
  an empty old interval require both flanks to repeat. Prefer more agreeing
  neighbors, then a longer repeated occupant, then an earlier return and most
  recent earlier source. Measure the effects of requiring one or both matching
  neighbors, and of displacing the placement or the chosen words by one.
- For **indirect** proposals use the separate one-to-three-position procedure in
  the design. Always report cases lacking a direct observation at any width
  separately. For each proposed old width, count distinct intermediary spellings
  or Collections witnessed in both relations on different training pages. Choose
  the largest count, then the width nearest the observed new width, then the
  shortest. Measure the value of proposing this use of the old position and
  compare to the same cases using one old position or equal widths. Check two
  disjoint pages per relation. Compare requiring a matching edge in the
  corresponding signed position on both relations to reflecting the positions or
  allowing matches anywhere. Use independent support without an intermediary as
  a control. Treat sparse results as such.
- For **free writing**, generate through End, abstention or 36 positions.
  Compare realigning after each Mass or each whole reply, never supplying the
  author’s words after the cut. The main long comparison is exact twelve real
  positions at the first visible change per page, `marked6` versus `base6`.
  Other opportunities are the fifth visible token, the first eligible proposal
  and the first eligible proposal different from `base`. Compare keeping the
  initial old source, the current training text alone, and a wrong old lead
  rotated among other pages with **the same old length**. Only compare this last
  control on pages with such an alternative. Count repeated adjacent blocks of
  length 3 through 12 including a block crossing the cut, with the author's own
  continuation as a reference.

## Exposure and concentration

Report each side of novelty separately. An answer missing from training can be
verbatim in the supplied old text. Exclude such matches and matches in the
already supplied current prefix as a second check. Perform the test on
**authors' answers** and on **issued replies**, with distinct denominators. Also
compare after excluding full-paragraph or 32-position duplicates across both
training streams, and by date of the revision in the newer export. Dates and any
choices involving hidden answers are for scoring only.

Formatting changes can manufacture apparent novelty. For the strongest spelling
screen, drop every nonletter, including spaces, strip punctuation inside words,
require at least ten remaining letters and search for that substring _even
within other words_ in both training streams and the supplied input. No match
spans paragraphs. Separate first proposals per page, first proposal at each
predicted handoff position, and concentration in repeated changes. Also alter a
single old position to a new Mass outside the observed alignments, before both
relevant and irrelevant proposals, and verify the actual dependence of the reply
on that old position.

Where reported, a page-clustered uncertainty interval for the paired change uses
page opportunity counts `nᵢ` and page differences `dᵢ` in exact hits. Let `N` be
total opportunities, `G` the number of participating pages and `D = Σdᵢ/N`. The
approximate standard error is

```text
sqrt((G / (G - 1)) × Σ(dᵢ - D nᵢ)²) / N
```

Use `D ± 1.96` standard errors only as a descriptive interval, without an
assumption that every cut is independent. Even different pages can share
material. Multiple secondary controls probe mechanisms. Their differences cannot
establish independent confirmatory findings.
