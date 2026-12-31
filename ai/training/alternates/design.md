# Can two different Masses name the same thing?

Recorded before reading any of the 2026 link labels for this study. The
[paper](../../symbols.md) suggests aligning sentences on words that have already
shown similar Mobility. Here we ask how often two different spellings with
similar positions might identify **the same thing**. A shared reference is one
testable relationship between Meanings. It is neither necessary nor sufficient
for every kind of Similarity in the paper.

## Evidence

The training evidence is just the
[2023 English paragraphs](../corpus/articles/README.md) and their page
boundaries. Keep case throughout. Retain every alphabetic word of at least two
characters and every Collection of two or three alphabetic words beginning and
ending with a capitalized word, if the whole form occurred on at least 128
pages. The capital test inspects the first letter alone. A fragment of a longer
name can qualify. These choices define a search over observable Masses. They
give the system no list of names or instructions about which languages, places
or persons the Masses describe.

From each spelling retain the first use on each of 64 different training pages
sampled by reservoir. The reservoir for a spelling of frequency exactly 128
pages has the same size as that for the most common word. Treat the observed
spelling as one position. Read the two preceding and two following positions,
stopping at each paragraph edge. Do the same with positions −8, −7, +7 and +8 in
the subset with real tokens at all eight positions. A control on that same
subset reads the nearer four.

## Which two spellings fit in the same places?

For each occurrence, take every pair of different alphabetic Masses visible in
the four positions, excluding any Mass in the spelling itself. Record the
unordered pair and the ordered positions where its members occurred. For
instance, if two different spellings have each occurred immediately after `went`
and two places before `with`, they share one observed pair with matching
positions. A record of `went` and `with` in the opposite order would count for
the unordered comparison alone.

Group together every spelling that had such a pair. The primary comparisons use
pairs with two through sixteen different spellings in these observations.

- **Aligned** counts pairs that have at least one observed assignment of the two
  positions in common.
- **Loose** counts shared pairs, ignoring position but preserving both
  neighbours in the same occurrence.
- Further checks ask what happens with one origin on each side, just the nearest
  neighbours, two origins on the same side, order alone, a mirror reversal and
  different limits on the number of occupants.

Each kind of pair counts once regardless of repetitions or the number of
positions the words share. For a given spelling, search all the others. Exclude
any pair of spellings sharing a sampled page or a case-folded word. In a
stricter search require both forms to have at least four letters and no common
run of three letters even after removing spaces and folding case. Choose the
sole highest positive count. Keep ties and zeros as abstentions.

The main prediction tables will be produced before consulting link data. All
counts, tie handling, controls and thresholds above are our test of the paper's
ideas.

## Independent checks

Use editorial links in a separate [English source](../corpus/links/README.md)
only to assess predictions and construct contrasts. The primary check of
discovery asks whether a proposed spelling points to the same destination on a
**different** source page. Report missing evidence separately. The editorial
choice to make a link can favour unusual, informative or well-known expressions.
A name change, abbreviation, description or even a reference to a related event
can send readers to the same page.

A harder choice gives two rivals occurring in the **same paragraph** on a
held-out page, with different destinations. Which has the same destination as a
third spelling on another page? Score Aligned against Loose, controls for letter
similarity and exposure, and direct co-occurrence on training pages. Include an
assessment restricted to words never appearing together on any training page.
Try using a proposed partner to supply previously unseen followers for the
original spelling. This also tests whether a placement can transfer between
different referents.

Use the development partition to work out the exact evaluation procedures. Fix
those procedures before opening the test partition. Do not treat the large
number of repeated, overlapping comparisons as independent trials.
