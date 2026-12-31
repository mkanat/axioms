# Testing parallel paragraph continuations

This plan fixes the study before opening the article test split for these
experiments. Other investigations share this corpus and its test articles. The
development work informed both the selection of openings and the procedures.
Report every primary comparison even if it fails.

## Question and source

Can the beginning of a paragraph and earlier complete paragraphs from its own
article tell us what to write next? Can independent articles clarify a changed
position, even when the new word appears nowhere in the prompt?

Follow [Similarity from Symbols](../../../symbols.md), especially alignment by
Mass, alignment of Collections, signed positions, the multi-sentence matrix and
the recursive process. Here a Collection can be a multiword interval or a full
paragraph ending. Repeated placements give evidence for Mobility. Moving one
observed participant into the corresponding position may make it an origin for a
fresh alignment. An inferred connection between participants in a particular use
is evidence to examine when asking about Meaning. It does not establish that the
symbols have the same Meaning.

Use all four shards of the
[complete English Wikipedia articles](../../corpus/articles/README.md) for
outside observations. Use development pages to design procedures and separate
held-out pages for the study. The source, paragraph boundaries, page
assignments, case folding and training indices are shared across methods. No
vocabulary classes, grammar labels or fitted parameters are supplied. Candidate
rules and limits below are particular ways of testing the paper.

## Which openings count

1. Examine every cut after positions 4 through 64 inclusive, including a cut
   just before the real paragraph boundary. The next word and even the existence
   of another word are hidden. Prior paragraphs must belong to the same article.
   Use the 16 immediately preceding paragraphs at most.
2. Require an earlier cut in the same range with an identical final three
   Masses. Some alphabetic token from before those three must recur in the next
   six positions of the **earlier** paragraph and be absent from the new prefix.
   This deliberately selects situations in which carrying a component forward
   looks possible.
3. Hold the three final positions fixed. Find a longest noncrossing alignment of
   identical Masses in the remainder, with the deterministic ties in
   [the existing alignment procedure](../align.py). The total match must include
   at least five positions and at least half the longer opening. Order
   candidates by fraction matched relative to the longer prefix, number matched,
   number of identical positions at equal signed offsets from the cut, recency
   and then shorter prior opening. The best is the original donor. Include every
   opening that passes. Save only the cut, the old row and the visible prefix in
   the request file.
4. Use exact written forms inside prompts. Use the case-folded index for
   external witnesses. Score after case folding, keeping punctuation and
   numbers. Count End once, including at the very next position. The main
   comparison is exact agreement through six positions or End, whichever comes
   first. Also check the next one, three and six positions when available, six
   actual tokens with no End, all lexical words in the horizon, and separate
   predictions all the way through End.

## Within the article

The [earlier-row study](history/PLAN.md) fixes the complete ranking and
controls. For the original donor, take each pair of nonempty intervals between
consecutive matches, including the opening edge. If the old interval recurs
later, substitute the corresponding new one. Prefer the longest occurrence,
leaving conflicting replacements alone. Compare copying the unmodified tail,
substitution by absolute columns, whole-interval reuse and position-wise
substitution inside equally long intervals. Additional controls transfer partial
repeats by distance from either edge or take the whole changed span.

A different earlier paragraph may be a better source. Let each earlier paragraph
with the final three Masses propose its best visible alignment, even where that
donor lacks the selection cue. The single strongest prioritizes the longest
contiguous identical suffix and then the preceding rank. For the main
multiple-row comparison, each paragraph may propose whole-interval reuse,
copying or a projection from either edge. Give one vote to each distinct
proposal from that paragraph. Prefer longest suffix, more distinct supporting
paragraphs, more distinct original clipped endings among supporters, then
alignment rank. Prefer reuse on residual ties.

For a separate length test in [endings.py](endings.py), treat each **entire**
remaining paragraph through End as a Collection. Repeat the comparison using
complete copies, complete whole-interval transfers and a vote allowing both.
Select the ending independently of the six-position trial. No maximum is imposed
on the new ending. Include the subset with at least 12 actual positions
remaining before End.

## External evidence without the prompt suffix

Exclude all training paragraphs containing the last three visible Masses in that
order consecutively, anywhere in the paragraph. This prevents an occurrence of
the entire local cue from serving as the evidence. Preserve direction in every
test, with the exception of the explicit reversal control.

### Resolve an ambiguous correspondence

For the original donor, locate nonoverlapping longest repetitions of all or part
of changed intervals in the first six positions. Each occurrence must begin and
end in an alphabetic token and include an alphabetic token missing from the
current prefix. Start with the whole-interval transfer, leaving partial
repetitions alone. Require that reconstruction to agree with the ordinary reuse
baseline at the horizon. Consider the initial value, equal-width transfer,
positions from either edge, the complete corresponding interval and all its
consecutive runs of one to four alphabetic tokens. Keep that order on ties,
taking lengths closest to the old width first within the runs.

For a possible occupant Y with neighbors A B on the left and C D on the right,
count distinct training pages up to two per placement. Rank by the sum for A B
Y, B Y C and Y C D, then for B Y and Y C. Omit unavailable positions. Observe
each occurrence against the same initially projected neighbors and assemble the
decisions once. Compare with keeping all other neighbors at the old values and
with reversing the order of neighbors while keeping each candidate intact. Use
exactly the same candidate spellings. A gain relative to reversal alone cannot
show an improvement over ordinary reuse.

### Supply a second changed interval

Start from the strongest multiple-row proposal. Require the same horizon to
follow from its donor's complete repeated intervals alone. For any such change X
to Y within the horizon, consider a second stretch Z of one to three alphabetic
tokens on either side, separated by zero to three intact symbols. The stretch
and all intervening symbols must be in an unmodified piece within the horizon. A
candidate W can have one to three alphabetic tokens and be entirely absent from
the visible text. Use the same procedure separately on the original donor.

For illustration, in the rightward case collect training placements of X G Z L
and Y G W L, where G is the intervening sequence and L is the single next symbol
beyond the variable interval, possibly End. Compare the four frames obtained by
also requiring neither, either or both of the position just before X or Y and
the second position beyond Z or W. Reverse the direction for the other side.
Count one observation per distinct training page and candidate spelling at each
frame. A page that supplies two different candidates contributes to both. Keep a
witness for each nonzero count.

The index uses a fixed contiguous projection of the origin and intervening
Masses, at most three positions, to find candidates. If its posting list in any
shard exceeds 5,000 positions, censor the entire question. This resource limit
applies **before** checking the rest of the frame or excluding the three-Mass
cue. Skip the proposed change if either origin is censored. A censored question
supplies no evidence about absence.

- The direct control takes a uniquely most supported W with at least two pages
  at Y. A second control also requires W to have more support than all its
  alternatives combined at that frame.
- The reciprocal procedure requires that majority and the corresponding majority
  for Z at X. Require both crossed placements, W at X and Z at Y, to be absent
  even in the least constrained frame. The principal version requires at least
  two pages for Z as well. Compare relaxing this last requirement and,
  separately, requiring that neither origin have any rivals at the qualifying
  frame.
- If several changes qualify, prefer more fixed positions, then more of the
  extra boundary positions, then the support for W and, for reciprocal rules,
  the support for Z. Resolve remaining ties in enumeration order. Apply at most
  one change. Keep the original answer when nothing qualifies. Spell the new
  term as in the earliest qualifying witness.

## Direct use of the prompt suffix

The [direct comparison](literal/PLAN.md) independently uses the same full
training set with just the visible prefix. It supplies greedy realignment and
whole observed continuations with local or extended origins. An unseen last
token counts as a miss. These comparisons and the following combinations permit
the prompt suffix itself in training.

- For the earlier paragraphs tied on longest suffix, ask which distinct proposed
  endings are observed directly after that suffix in training. If the selected
  ending has no support and exactly one candidate occurs on at least two pages,
  use it. Compare a one-page threshold.
- Prefer the extended whole training answer whenever its aligned suffix is
  strictly longer than the best earlier paragraph's. Compare this to requiring
  that greedy and whole extended answers agree, the entire resulting path occurs
  on at least two pages at that longer suffix, and the earlier-row proposal has
  no such occurrence.
- In the combined procedure apply the latter confirmed switch first. Otherwise
  use the two-page reciprocal procedure. Its advantage over earlier-row
  agreement and over the stronger of the four direct controls is a separate
  question from the effect of an isolated transfer.

## Independence, novelty and interpretation

Use the [article overlap records](../../corpus/articles/README.md) for the main
screen. Drop a request if **any** of the target or competing donor paragraphs is
an exact whole-paragraph repeat or has a case-folded contiguous match of at
least 32 positions with training. This exclusion requires the author text and
happens after constructing the answers. Also report unrestricted results, a
restriction to screening the target and original donor, and a stricter check of
whole short paragraphs embedded inside longer training paragraphs.

For novelty, retain only tokens whose entire case-folded spelling is alphabetic.
Require at least two such tokens in the author's continuation and check whether
that entire run occurs within any earlier paragraph of the same article or the
visible prefix. Also search every training paragraph for it after
[removing nonalphabetic tokens](words/README.md). Require absence from both
sources for the main novelty subset. Test the same condition on complete
remainders. Separately check the join between up to three earlier words and the
continuation in training, retaining the visible-text exclusion on the payload.
Copying cannot win the main novelty subset by construction.

Count two changed origins only when reversing either substitution changes the
visible alphabetic answer after case folding and two different old intervals
contribute different new words absent from the old opening. Also count second
transfers that introduce a word absent from the original proposal, current
prefix and every prior paragraph in the article. These subsets describe the
predictions.

Show raw exact matches, paired gains and losses, distinct pages with net gains
and losses, mean change with equal page weights, and net gains after omitting
the ten largest pages or one page contributing the greatest gain. Report the
first selected cut per target paragraph if it survives screening. Check visibly
lowercase-rich openings separately, with at least 12 lowercase alphabetic tokens
and two thirds alphabetic tokens. An additional broader subset uses five and one
half respectively. Both can include lists. Never treat overlapping cuts as
independent repetitions.

Primary contrasts on screened pages are whole-interval reuse against raw
copying, agreement against the best single donor, projected neighbors against
reuse and both neighbor controls, and the two-page reciprocal revision against
agreement. For full endings compare votes allowing copying and transfer against
the best single transferred ending and against copy votes. Treat a positive
difference as distributed across articles only if more pages improve than worsen
and the gain remains positive under both page removals. A handful of changed
pages warrants a case report regardless of the net. Report losses on the novelty
subset explicitly. Exact recovery measures one author's choice and leaves other
plausible continuations uncredited.

## Independent reading

After generating all answers, draw up to 64 distinct screened pages with a
disagreement between the single donor and agreement after case folding. Require
the broader five-word visible screen and a nonempty extended whole training
answer. Shuffle once with the fixed seed in [blind.py](blind.py) and retain the
first occurrence per page until the limit. The sample ignores both the hidden
target and correctness.

Give independent fresh agent readers a prior paragraph truncated twelve
positions after its aligned cut, the visible prefix and **one** possible ending.
Include the single donor, agreement, the direct whole extended answer and the
author. Display all with identical case folding, spacing and explicit End.
Deduplicate identical suggestions. Assign each distinct suggestion to two
randomly ordered readers among eight, without replacement within an article.
Give readers only their own shuffled packet and the [rubric](RUBRIC.md). Keep
independent ratings even when they disagree. Report all ratings, exact agreement
between readers, and paired comparisons on summed ratings per page. This
measures local acceptability to agent readers. It supplies neither a human
judgment nor a check of external facts. No ratings are used during construction.

## Development record

The selection rule found 29,652 openings out of 22,594,494 trial cuts in
development. The screen retained 25,049. With case folding, earlier-row
agreement recovered 5,081 endings through six or End against 4,629 with the best
single source and 3,722 with the original transfer. The original transfer did
slightly better on novel payloads, 533 against 522. Re-ranking internal pieces
by projected neighbors reduced 3,722 to 3,568. Repeatedly replacing a second
interval with the most frequent candidate reduced 5,081 to 4,612. The two-page
reciprocal version changed just 77 answers with 12 wins and one loss.
Whole-remainder agreement recovered 3,441 complete endings, with 379 of 11,717
when at least 12 positions remained.

Development explored multiple rankings of signed neighbors, combinations of old
and new placement support, width, capitalization and strength of corroboration.
We also tried training evidence to break ties among raw donor votes. Most broad
changes were harmful. This motivated checking the old and new placements
together with a simple page majority. No procedure is chosen or adjusted on the
article test answers. Keep the results of this screen conditional on its unusual
prompts.
