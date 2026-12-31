# Which later uses should change?

The [paper](../../../symbols.md) distinguishes a Mass from where it can occur.
When an editor changes X into Y in one place, should the same editor write Y in
place of X at a different position? A replacement can update one occurrence, fix
the form of every occurrence, or agree with a position shared by both words
despite a difference in Meaning.

This is a **revision** problem. We supply the original paragraph. We do not
supply any words from its proposed new version. The primary test uses earlier
observations from the same page. We also ask what an unrelated page, or several
earlier paragraphs, can teach us.

## What the writer sees

Use [two English Wikipedia releases](../../corpus/revisions/README.md), with the
corpus's tokenization and exact case. We use the page ID to group observations
and allocate articles. The writer sees the two versions of a first paragraph and
the old text to be revised. No titles, labels, links or dates enter a decision.
There is no requirement for the first paragraphs to match. For a shared page
with nonempty introductions, **write every later old row**. Write in the old
order and retain all text outside the proposed edits. No information about
whether a row survives, moves or has a counterpart is supplied. Headings, lists
and other extraction differences make this difficult. The old release has many
more rows than the new release.

Use development pages to set the comparisons. Keep the published test page split
untouched through the design. For a second blind check, reserve one fifth of the
training pages for this study, using unsigned big-endian SHA-256 of
`b"revision-reuse\0" + decimal_page_id_bytes` modulo five equal to zero.
Training means the repository's original split before this additional division.
Other experiments may have seen those pages. Only the complement contributes to
our separate [background comparison](background.py). No paragraph following a
training introduction teaches the writer anything about a different page.

## What counts as an observation?

1. Add Start twice on the left of a paragraph and End twice on the right. Align
   on exact two-position Collections occurring just once in **each** version.
   Keep intervals between consecutive shared anchors in the same order in both.
   Require at least two actual Masses among the four flanking positions. The
   positions in a changing interval can move as a unit.
2. Remove any common beginning and end of an interval. Record a change from X to
   Y only when each remaining interval has one to five tokens. A pure insertion
   or deletion supplies no such observation. An empty X would pose a different
   problem. These observations concern written usage. Many changes arose from
   different text extraction.
3. At each position in the old row, ask whether the longest changing X beginning
   there can reappear as Y. Check positions from the left. Reserve the entire X
   once found, even when a rule will later decline. When several Y have occupied
   the corresponding place, the most frequent one wins, with ties going to the
   earliest. Compare also choosing the earliest or latest Y directly.
4. Use each edge of the Collection as an origin. Read positions −1 to −6 and +1
   to +6, including each boundary once if reached. For a previous X → Y
   observation, keep the columns where **both versions** had the same Mass.
   Count agreements against the currently visible positions around X. With
   several observations use the greatest count from one of them.
5. Inspect the written form of X and Y as two shorter rows of symbols. Fold
   case, join the tokens and keep alphanumerics. Compare positions from Start
   until the first difference, then from End without using any position twice.
   Require at least three matches covering at least three quarters of the longer
   form. These settings are experimental decisions.

**Signed**, our primary rule, changes X only when the two forms agree as above,
four or more signed positions agree, and X disappeared while Y arrived. The last
condition means the earlier new paragraphs contained no X and the corresponding
old ones contained no Y. Make all these changes simultaneously, preserving
whatever length each selected Y occupies.

## Whole paragraphs

Count exact tokenized rows anywhere in the concealed remainder of the new
article. Each new row can earn credit only once. For each text count the smaller
of its output and reference multiplicities, then sum. An article that keeps
nothing in this form can contribute no exact hits to any method. Keep such
articles and all unmodified rows in the denominator. Count extra and lost
matches relative to copying every original. Report better and worse pages, the
largest gains, and the net after removing the one, five and ten most favorable
pages. Separately apply only the first eligible rewrite on each page. Retain the
descriptive tally of individual issued answers ignoring quotas. These latter
gains and losses can differ from the main result.

On the development and test splits also remove new references that repeat a
complete training paragraph in either snapshot, or development when testing,
using the [independent overlap ledger](../../corpus/links/README.md). Remove
complete copies of the revealed new text on the same page. Keep the same old
questions and frozen answers. This screens target exposure. It does not tell us
that every proposed passage was new or that its shorter pieces were new. The
extra reserve is part of the original training corpus, so this particular
comparison is unavailable there.

## More earlier text

Use two different questions to separate amount of evidence from selection of
recognizable targets.

- **Six paragraphs.** Require six paragraphs to exist on each side. Reveal
  exactly those six in each version. Keep all remaining old rows, including
  pages with no further new text. Compare the original lead only, the same
  paragraph numbers, and an alignment based entirely on the visible portion.
  Keep the first pair. For the rest, find exact three-position Collections
  unique on each side within the six. Require at least two disjoint shared
  triples in the same order. Among such row partners maximize the count of
  shared unique triples, allowing overlaps in the count. Require a strict winner
  in both directions. Visit old rows in order, keeping only matches later than
  the last retained new row. Compare on identical old and new suffixes. This
  test and the single-introduction test share many pages.
- **As we go.** Use high-confidence
  [paired rows](../../corpus/revisions/plan.md) in old order, accepting each if
  its new row follows all accepted so far. Reveal the first accepted pair, then
  issue a proposed new paragraph for each next old one. Reveal its counterpart
  only after writing. Score against that **assigned** row, even if a similar row
  occurs elsewhere. Compare with decisions supplied by just the first pair on
  the same task. This question is conditional on advance pairing using both full
  articles. It cannot estimate the unconditional rate of finding later text.

**Repeated** changes X whenever at least two earlier anchored X → Y observations
account for every earlier old X and every earlier new Y, with no old Y and no
new X. Several demonstrations may occur in one paragraph. **Extend** accepts
either Signed or Repeated. This is the main comparison for the two additional
history problems.

## Can we tell two uses apart?

Score local outcomes independently of complete-row success. Take two positions
immediately to each side of a candidate X, stopping after a boundary. Require
that the exact surrounding positions with X occur once and with Y never in the
unrevealed old remainder. Count a change if the corresponding new text has that
arrangement with Y exactly once and X never. Count retention for the converse.
Mark all others unresolved and report them. Repeat with one and three positions.
For the matched history task, use just the assigned old and new row when looking
for a unique occurrence.

In old order, take the first X → Y on each page for which we find one change and
one retention. Use the earliest example of each kind, taking the first completed
pair. The relation and the page are thus held constant. This is a separate
two-choice assessment on already scored positions. It conditions on two
contrasting answers. For the primary version no later occurrence was revealed
before the predictions. In the cumulative history variant evidence can have
changed between the two questions, even through revelation of one of the
answers.

For each use, count how many of its twelve signed positions have been occupied
around Y **anywhere in the revealed new paragraphs**, using the appropriate edge
of Y each time. Do the same for X and subtract. This is the
[paper's combination of matrices](../../../symbols.md#4-combining-the-matrices)
applied to whole Collections. Prefer the use with the greater difference. Give
half credit to ties and retain the three raw counts. Also test Y alone, negative
X alone, adjacent columns, only two on either side, farther columns, left and
right separately, reversed signs, a single offset rotation within each side,
unsigned distances and the presence of each neighbor anywhere in those twelve
positions. Distinguish these observed sets from matching the columns of one
earlier change in step four. The most direct controls for that single witness
use its own columns. Earlier row and earlier position in the row are separate
controls.

## Additional comparisons

- Replace every applicable occurrence, only the first one per row, or only when
  X is absent, the two uses are exclusive or every earlier X was Y in the new
  text. Test each condition, retaining all other text unchanged.
- Remove either the letter match or the four-position requirement. Try immediate
  bilateral agreement, exact alphanumeric equality in the presence of four
  positions, five positions without the disappearance condition, reversal of
  signs, rotation, unsigned distances and any order. These rules can issue
  different numbers of proposed changes.
- Use all the positions of Y accumulated in the revealed new text instead of
  just the columns shared by the old and new versions at one change. Use this
  union once, then use it again after inserting the proposed words. Leave
  accepted uses in place. Add previously unlicensed sites only if the
  reconstructed neighborhood now supplies the needed positions. The second pass
  can use the changed widths of the prior proposals.
- Hold X fixed and take the most frequent Y observed in changes to X in the
  unrelated background introductions, once per distinct relation per page,
  breaking ties by earliest occurrence. Use that answer on every proposed X or
  only on the positions Signed changed. A missing answer preserves X. Separately
  test repeating an exclusive change supported on at least three other pages
  that received over half the observed change votes for X. At positions where
  the unrelated winner Z differs from the present page's Y, also hold both
  flanks fixed. Require exactly one X and no Y or Z between those flanks in old
  text. Count X, Y, Z or unresolved in new text under the same uniqueness rule.
  Include the first conflict per article and cases where X → Y never occurred on
  the comparison pages.
- Separate exact spacing changes, case, nonalphanumeric marks, alphabetic,
  numeric and other substitutions. Count earlier revision dates before October
  2023 separately as a check for apparent changes caused by extraction. January
  2024 and later revisions can still contain extraction differences.

## Masked reading

On test draw up to 64 pages with one verified change and one retention and up to
16 each with both changed or both retained. Use two positions on each side as
above, one example per page and at most two pages for any X → Y in each group.
Choose by fixed page hashes. Give two fresh agent readers different page orders
and opposite side orders. Show the one earlier change and both old uses with up
to twelve words on each side. Hide later choices, program answers and
frequencies. Preserve independent judgments on the
[reading questions](rubric.md), including uncertainty. Compare judgments with
each other, with the authors and with the positional decision. Readers are
artificial, can share prior knowledge, and cannot establish what an editor
intended.

## Design history

This is a development-guided exploration. We tried combinations of frequency
cutoffs, initial positions, letter agreement, capitalization, disappearance, and
counts of matching neighbors on development pages. The three-quarter and
four-position requirements are among those choices. With unfiltered development
leads, replacing every recurring X gave 479 extra and 7,249 lost whole-row
matches. Signed gave 63 extra and 32 lost. Of the 63 gains, 29 were spacing and
21 were case. In the six-row test one page supplied 35 of the 56 net gains. On
222 two-use comparisons the primary difference gave 70.95% and using just two
positions per side gave 72.52%. None of those are new test results. Freeze this
design and the programs before opening test or the additional reserved pages for
analysis.
