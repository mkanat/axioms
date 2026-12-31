# Scoring the two possible counterparts

In addition to the [original comparison](rivals.md) keep the following
diagnostics. This records the detailed scoring before inspecting the prose of
the rival pages or the rival outcomes. The development results of the main
search are already available.

Each question comes with two introductions from the same other edition. Present
candidates in two different orders across cases, determined by a checksum of an
ordinal. An introduction used as frequency evidence is the complete raw row of
tokenized words including case. Count identical rows once within an edition.
Compute frequencies over the pooled introductions from training and this split
including training and current rivals in each edition. Restrict the count to
singletons and adjacent pairs present in the questions, since only those can
supply evidence. The direct score uses the same four quantities as
[before](direct.md) and still compares placement and common spellings if neither
candidate shares a qualifying origin.

- Record the observations for the first shared spelling at position zero, the
  number of common distinct lexical spellings in the first four positions, the
  length of the shared visible lexical prefix, and the longest stretch of
  consecutive visible shared lexical spellings. Each omission breaks a stretch.
  Include counts of common digits and capitals as in the direct study. The first
  position and first four are two separate diagnostic controls. Report both
  disagreements and their union using the original visible evidence, even in the
  hidden experiment.
- Each position triple uses two lexical words in order at a positive distance of
  one to four original positions. Count each distinct shared triple once. For
  the reflected comparison interchange the endpoints on one side. For two other
  controls forget the distance, then also forget the order. Keep adjacency
  alone, first occurrences at one displacement, and their reflections as
  separate controls.
- Exclude six-position passages when checking whether continuous copying could
  explain success. For consistency with the main diagnostic retain punctuation
  and fold case on all 96 positions for this check, regardless of the
  projection. Apply the exclusion to question and true answer. Check the rival
  and true answers separately. Also flag the complete earlier introduction
  overlaps supplied in the overlap table for the true pair.
- The source supplies a disambiguation flag for the Simple side. Use it and any
  available disambiguation metadata for evaluating either possible answer. As a
  supplement for all three paragraphs, flag explicit phrases `may refer to`,
  `may also refer to`, `can refer to`, `can also refer to`, `may mean`,
  `can mean`, `may stand for`, `can stand for`. These manual checks have no
  influence on choices. Their absence cannot prove a page has a single sense.
- For each question, save each rule's direction of preference and keep ties as a
  third outcome. Separately count wins, losses and ties. Credit a tie with half.
  Compare the main vote to the alternatives on the same questions. All cases
  stay in the score for their own direction. Show the sparse reverse direction
  separately. No fitted constants or statistical independence assumption are
  needed for these descriptive counts.
