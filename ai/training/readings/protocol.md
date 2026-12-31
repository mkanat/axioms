# Same spelling, different readings

This is the decision record before the test run. The primary question comes from
[Symbols](../../symbols.md). Can we distinguish what two uses represent when
their visible Mass is identical? Do those inferred relationships then tell us
what can be placed around that Mass?

## What counts as evidence

Use all [3,559,279,376 training tokens](../corpus/articles/README.md) from
English Wikipedia, November 2023. Take a nonempty line as a paragraph, respect
its edges and keep each observed position, including repetitions. The article
check groups paragraphs at their original document breaks. Do not use training
links, titles as metadata, dictionaries, a learned scoring rule or external
language analysis. A title in ordinary prose counts like other prose. Preserve
the existing training index's case fold. Share one ID for each folded Mass
across the four shards. The [article index](../corpus/articles/index.sha256)
fixes these observations.

Take assessment windows from the separate
[May 2026 prose](../corpus/links/README.md). Use links only for drawing and
checking questions. An exact resolved destination means that the URL title maps
to one page ID. Section distinctions, redirects, related entities, editorial
choices and errors can all make destination agreement differ from agreement of
Meaning. No destination text, label, source page attribute or order enters an
inference.

Require one alphabetic linked token W, six tokens on each side in its paragraph,
an exact destination and a source distinct from it. Require the identical
original spelling **including case** in all four excerpts. Verify the split by
source page ID and explicitly check for overlap with 2023 training source IDs.

For each exact W take one random occurrence per page before comparing
destinations. Visit spellings in random order, omitting occupied source pages.
Uniformly choose two eligible destinations and two different sources for each.
Require four different pages, never reuse a source or folded W in that draw, and
shuffle presentation with a separate random stream. The four uses have one
correct pairing among three, with both swapped pairings as decoys. The draw is
independent of all candidate scores, overlap filters, word frequencies and
training coverage.

Use seed 0. Repeat the central comparisons with seeds 1 and 2 to expose
sensitivity to selected destinations and pages. Repeated draws can reuse the
same pages and W. Never pool them as extra observations.

## Two assessments

Split central spellings by the first byte of SHA-256 of the UTF-8 case-folded
spelling. Assign residues 1 and 2 modulo 3 to A, and 0 to B. Use only A as
central spellings in development. Evaluate A on new test pages, then report B
separately with both new pages and spellings withheld from the development task.
B spellings may be training Masses or neighbors. A and B share a training
corpus, but no test sources or central folded spellings. Also report the full
test draw. No decision depends on a test result from either group.

## Compare positions

A cue is an alphabetic folded Mass other than W in the visible columns, observed
1 through 1,000,000 times in training. This upper bound and the six-token width
are development choices. In the primary rule remove a cue wherever it occurs in
two or more supplied windows. Use all questions, with a primary **disjoint**
comparison on those with at least one cue in each use and no cue shared before
removal. On this subset, direct matching of cues ties in all three pairings.
Report the prevalence of this subset and of complete literal disjointness at the
innermost one and two columns on each side, including punctuation.

For each use, retain training **occurrences** of W with any of its cues at one
or more permitted offsets. The paper's positions relative to W are signed. Under
`exact`, require precisely the supplied offset. Under `side`, allow the observed
side. The primary `near` compares the set of visible positions anywhere within
six on either side. Count each occurrence once. Test `mirror` and `opposite`
instead on the other signed offset or side. Use both sides for these two
controls. Compare distinct cases of W with the same spelling across many
sentences, preserving which other Masses can witness the **same occurrence**. A
global set of offsets alone loses that information.

For uses i and j compute the size of the intersection of their retained sets
divided by the size of the union. Give zero to an empty union. Sum the scores of
the two pairs in each pairing. Split credit uniformly across the highest sums,
using exact rational comparisons. The null is one third. Separately, for each of
four anchors compare its mate against each of the other two uses, scoring a tie
as one half. Average the eight comparisons per spelling. This asks the paper's
relative Similarity question without relying on the other pair to settle the
decision.

Check these alternatives and controls.

- Compare raw shared Masses with and without case folding, equal Masses at
  signed offsets, neighboring forms, frequency bands by position, number and
  total frequency of cues, size-only similarity and unscaled intersection
  counts. Source page number, row, placement and length similarities are scoring
  diagnostics only.
- For `near` with marginals a and b and n earlier W sites, substitute the
  independent intersection ab/n. Separately rotate one set by one W site or by
  floor(n/2) sites in the original order, including wraparound. Combine counts
  for both directions. These keep the exact number of supports of every use.
- Apply the same cues at every training origin except W. In paragraphs where W
  occurs exactly once and room permits both windows, compare a full W window
  with a full disjoint window centered 13 places away. Prefer the side indicated
  by position parity in the read block if both fit. Exclude both centers from
  their own cue tests.
- Count intersecting **paragraphs**, then **documents**, in place of sites. A
  use keeps a whole component if any cue occurs anywhere in it. Compare
  requiring W somewhere in the same component with no such requirement.
- Keep the first W per page. Separately discard any training site that
  reproduces at least half the visible columns of any of the four windows. The
  strict disjoint subset omits panels with any centered seven-token copy in
  training, any source pair matching at least six of twelve surrounding
  positions or any flagged whole-row repeat in the
  [corpus check](../corpus/links/README.md). Check a further subset with no
  repeated source or destination ID among retained panels.
- Include the broad `shared` rule, which keeps even overlapping cues. Its
  comparison between two uses requires only their own contexts. Measure
  availability with all columns, with all right columns hidden and with only +1
  hidden. Recompute cue eligibility in each view.

## Use the comparison to write

Hide +1 in **all four uses**. For a continuation hide all remaining right-hand
text too. For a gap give positions +2 through +6. Save predictions for every
possible partner before opening the ledger. Rank every Mass observed immediately
after W within a training paragraph, including punctuation. Score the author's
folded +1 among the first one and the first ten. Include empty lists as
failures. Ties in the final candidate order use earlier shared training
vocabulary ID. No held successor can become an offered choice.

For a candidate count all its W sites, the sites matching any own cue (including
shared cues), and the subset with longest exact uninterrupted surroundings of
+1. Length sums consecutive matches from −1 leftward and in the gap from +2
rightward. Let L be that maximum per candidate, R the count at L, F those among
R matching an own cue, S all matching an own cue and P the total. Use these
priorities in decreasing lexicographic order.

| Rule      | Evidence from the use alone |
| --------- | --------------------------- |
| `pool`    | P                           |
| `solo`    | S, P                        |
| `run`     | L, R, P                     |
| `focused` | L, F, R, S, P               |

For `joint` prefix the solo rule by the number of W sites with at least one
distinct, unshared cue of each partner. For `reciprocal` prefix solo by the
smaller of the partners' S counts, allowing evidence on different rows. For
`combined` insert the joint count restricted to L after L in the focused rule.
For `tied` insert the companion's S just before P in that rule. A tied partner
choice averages the outcomes, without selecting by the answer.

Use the masked `near` assignment, also the shared or literal assignment, and the
single closest companion under `shared` without enforcing any pairing. Compare
uniformly selected companions, actual mates and both wrong mates **at scoring
time only**. Report agreement of hidden successors separately as a diagnostic.
All paired methods are conditional on the supplied examples. For a second
writing test draw four arbitrary occurrences of each original W on four other
pages, one occurrence per page, subject to the same widths and source nonreuse.
Do not inspect links or require that the uses form two pairs.

## Decision criteria and limitations

1. The main prediction is that `near` beats one third on disjoint assignments in
   both A and B, with both descriptive lower bounds above chance. Check the
   direction on relative comparisons against one half.
2. Look for position information beyond literal matching, marginal exposure, the
   distant rotation and origins other than W. Compare signed against reflected
   positions, side against opposite side, and W-centered against disjoint
   shifted windows. Report differences for all these contrasts, including
   reversals. Development suggests the W-bearing paragraph can outperform a
   six-token window.
3. For writing, compare `reciprocal` with `solo` and `combined` with `focused`
   under the inferred near pairing. Evaluate one-sided and two-sided predictions
   separately. Development suggests a loss from requiring shared support. Check
   true against swapped companions even if both lose against using one's own
   evidence.

Use one spelling per observation, paired differences on the same spellings and
descriptive bounds of 1.96 standard errors across spellings. For alphabetic-only
writing, average first over applicable uses within a spelling. The additional
comparisons are diagnostics. Report whether directions hold in A and B. Topics
and reference pages can recur, and there are many related comparisons. The
bounds do not establish independent replication across genres or family-wide
error rates.

As an external label audit, take the first 192 test panels by SHA-256 of
`audit-2026/` followed by the exact W. Have two blinded agent readers consider
each panel in independent random presentations, 48 panels per reader. Supply
only the [common prompt](audit.py) and the four original excerpts. Allow clear,
tentative and insufficient-evidence responses. Keep abstentions. Report reader
agreement and agreement with editors, including the subset where both
independently agree with high confidence. These are model judgments with shared
limitations, never training evidence. No inference method has access to these
responses.
