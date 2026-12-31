# Does a new origin help without the other article?

The [paper](../../../../symbols.md#alignment-by-meaning) suggests treating
corresponding words as new origins. Our [partners](../plan.md) come from
intervals between two matched positions on the same subject. Can they help us
**continue a paragraph on a different subject** when the right edge is unknown?
Does it help to discover partners recursively?

These decisions precede reading the training data and any produced dictionary.
Use only the [training introductions](../../../corpus/simple/plan.md) in the
main cohort. Make one pass in each direction. For Simple prompts, a learned
partner of Y is an ordinary English X. For ordinary prompts exchange the roles.
Use all nonempty prefixes, even with End still hidden after the very last word.
A writer always receives just one prefix of the requested introduction. It gets
no text from any other version of the subject in the evaluation set. Retain
punctuation and fold case.

## Open writing

1. **Literal.** Search for the longest continuous ending of the opening found
   anywhere in training in either edition. Take all occurrences at this width W.
   Let them vote on the next position, keeping only those supporting the winning
   Mass before proceeding. Take up to six positions or an earlier End. Count
   each location once. Break ties by earliest position in the files, preferring
   the requested edition. Abstain on an unknown last word. Also run the two
   editions separately.
2. **Transfer.** Write the opening as `… L Y R`. Y is a whole learned
   Collection. R holds zero, one or two positions. In the **other** edition
   require `L X R` and extend L left as far as possible. L must be nonempty and
   L plus R must contain at least two positions and at least W. Thus L and R
   retain as many literally equal Masses as the original answer, and the
   exchange supplies another possible alignment. Take the proposal retaining the
   most literal positions. Break ties by the number of contributing sites, then
   the number of training pages that showed the exchange. Prefer a shorter R,
   then earlier dictionary order. Take the same column vote at these sites. For
   the primary writer, use the proposal if its first Mass has a strict majority
   from at least two articles. Otherwise keep Literal. Also measure taking the
   proposal whenever possible.
3. Compare Literal with the tables from one, two and three rounds on exactly the
   same openings. Check what happens if we admit all placements of the same
   width **regardless of the occupant** at a selected exchange. Also try other
   Xs of the same width and similar support by permuting the published pairings.
   Test excluding the pages on which the specific X to Y exchange was observed.
   That exclusion is a diagnostic using training witnesses only.

The primary question concerns the next position, including End, in Simple
English. Also measure the entire six when six real positions remain, or six
through any earlier End on all openings. Report changes and errors, article
concentration, intervention rates and new combinations separately from totals.
In particular a longer literal observation can usefully constrain the answer
even when accepting a change loses accuracy. Check positions that have no prior
observation in either training collection. Count paired gains and losses and
separate the results for each edition.

## Signed positions without open search

At a phrase Y we know which words lie at distances one to three before its left
edge or after its right edge. Can positions of X tell us which new occupant to
put in those positions around Y? This is secondary and gives the writer two
alternatives. It removes the task of finding the right words in a large corpus.

- Use the first occurrence of each distinct observed (Y, occupant, signed
  distance) in an evaluation file. Require a wholly alphabetic occupant with at
  least eight training observations across the editions. Keep distances with no
  observation of that occupant at this position around Y in **either** training
  edition.
- Pair examples within the same signed distance, Y width and power-of-two band
  of occupant count. Pairing order must be independent of the spellings and any
  procedure to be scored. Drop the entire pair if either exchanged position has
  already been observed in training, origins or occupants repeat, or an occupant
  is part of either origin.
- For each assignment count how many of its two placements have a witness at
  this distance from any admitted X in the other training edition. Prefer the
  larger count and award ties half credit. Use +1 as the main signed comparison.
  Compare each round to the previous one, displacement by one position, a
  reversed sign, other locations of Y itself, changed partners and observations
  away from the original discovery pages. Show ties and concentration. Keeping
  the occupants fixed tests a narrower claim than proposing an appropriate next
  word.

The comparison starts with this plan and the training files. Implementations,
extra checks and any variants prompted by `calibrate` and `dev` will be
specified before `reserve` and `test` are released. Keep those latter partitions
separate. The unit is a whole introductory paragraph. Search never crosses its
boundary. The choices of width, eligibility, ordering, and support thresholds
are our experiments with the paper's positions and Collections. The candidate
correspondences can include related but different Meanings and accidental
alignments.
