# Does a third identity change the relationship?

Exploratory design recorded before scoring. Prior work on neighboring signs and
on triple coverage is known. Use every panel in the shared corpus, including all
five larger Brown folds. Keep sentence or transcription line boundaries. Start
with every consecutive triple, including overlaps. Compare two views.

- **Words** keeps three supplied identities.
- **Facing** keeps the middle word and reads the final sign on the left and
  initial sign on the right, keeping extended signs intact. Prior experiments
  motivate this coarser view when exact repeats are scarce.

Within each view use the 12 most frequent training values on each flank and 16
in the middle, by triple occurrence count then lexical order. This limits the
search to 522,720 comparisons per fit per view. Rare words may still supply a
sign. Never use tags, dictionaries or held counts to learn the relationships.

## Comparison

Take every pair of alternatives in each column. Number each pair 0 and 1.
Compare training witness counts multiplied across 000, 011, 101, 110 against the
product across 001, 010, 100, 111. Larger chooses the corresponding assignment.
Zero against zero ties. Each assignment uses every possible pair in each
projection once, so any additive score on single values and pairs or product of
pair weights ties exactly. This includes position, identity, frequency and
spelling of each pair at the resolution tested. We are asking whether the
preferred pairing of the flanks changes with the middle.

## Examination

Count held sets of four occurrences witnessing either assignment, one from each
of four different document groups. Sort held document IDs by SHA-256 digest and
deal round-robin. Sum over all 24 assignments to groups to remove ordering
effects. This samples cross-document comparisons without allowing one row to
supply several corners. Credit a tie half, count wins and losses separately, and
report both the number of qualifying cubes and the number of sets. Also report
the subset with all eight training cells positive.

Compare to replacing the middle word in the learner by its first and last signs
as a pair, pooling training counts over all words before any vocabulary limit.
Report paired changes in credit. Also examine the subset with identical middle
edge pairs, for which this control necessarily ties. Save five largest absolute
product differences by training alone per fit and view, ties by lexical order,
to inspect actual dependencies without choosing by test scores.

We will call a view useful for distinguishing observed from crossed sets if it
beats half overall and in a majority of the five disjoint English samples or
five panels within one other reading, with at least 100 distinct decided cubes
summed over folds per comparison corpus. For evidence beyond the spelling
control require the same consistency against that control. Report spread and
coverage. Treat low coverage as inconclusive and check domination by common
choices. Overlapping training, repeated occurrences across comparisons and
overlapping corpora preclude treating these as independent trials. Neither the
validity of other arrangements nor the Meaning of a word is being graded.

## Exploratory follow-up after the first results

No literal quartet qualified on either manuscript reading. The larger Brown word
result also showed heavy concentration. Repeat the full Brown literal summary
omitting its most prominent example, he/it × is/was × a/the, as a sensitivity
check.

Relax the held test to **two** different triples at a common center, from
different held groups, with distinct left and right words. Swap the right words.
Require training witnesses for all adjacent pairs. The adjacent pairs are
identical across assignments. For the remaining distance-two relationship
require equality of the unordered pair of training counts before and after
crossing. Also check a subset where these counts are all positive. This
preserves strengths but changes identities, so compare with a second control
where the center's first and last signs stand in for it in the training triples.
Unlike the quartet case expect many partially witnessed alternatives. Use the
sum of the two training counts to allow single witnesses for each procedure.

Use all words on the smaller texts. For full Brown limit each center to 500
distinct eligible held flank pairs by SHA-256 order before crossing, for
runtime. Weight by all cross-group occurrence pairs. Report ties, paired gains
and losses and variation as before, with decisions now counted per distinct pair
of triples per fold. This search is exploratory even where the earlier numerical
thresholds are met.

## Grouping audit after scoring

The outer split already kept f85, f86 and fRos together. The initial hash deal
within the held panel allowed f86 to supply a witness alongside another part of
the same foldout. After dealing, give all three the slot of f85. Leave every
other slot unchanged. Rerun both tests and report the corrected counts. Only s0
and j0 contain this foldout.
