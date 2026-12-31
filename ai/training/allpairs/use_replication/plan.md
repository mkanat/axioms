# Replicating the use comparison

The test in [uses](../uses/README.md) covers just 11 spellings under the strict
controls. Here use the [Wiktionary archive](../../corpus/entries/README.md)
exclusively for evaluation. Its availability counts are known. Keep all training
as before, the same 596,602,881 tokens in case-folded Structured Wikipedia
training abstracts. No entry definitions, labels, sources or parts of speech
enter the matrices. No resampling or adjustments based on scores.

Construct two disjoint panels. Give priority to usage examples, then use cited
quotations for other spellings. Exclude the earlier 24 spellings. Require a
complete alphabetic identical-case highlighted token, one occurrence in the
text, nonempty gloss lists, two different uses from each of two different senses
with distinct gloss lists in one entry. Take at most one quadruple per folded
spelling. Check for text duplicates, repeated citations and training overlap.
Exclude training matches on any eight consecutive tokens of a visible window or
the entire window if shorter. Report exact checks and limits. Select
independently of training support. Reserve spellings by hash, 10% dev and 90%
test.

For each quadruple make all eight comparisons between one use, its same-sense
partner and one of the two other uses. Fold case and redact all shared cue words
within each triple as in the primary comparison. Count ties as half, average per
spelling and equally across spellings. Primary comparison in each panel is the
previous normalized witness score versus the normalized global pair-count score.
Include pooled, literal, signed offsets, distinct global positions, sizes and
shuffled controls. Check scores on the same opportunities, coverage by amount of
training evidence, paired changes and uncertainty across spelling types. No
tuning of comparisons on the new evaluation. The scope is whether the earlier
advantage survives broader and different usage contexts.

## Final controls before scoring

Keep the first feasible examples in archive order. Exclude every repeated
visible window across selected quadruples and require all nonempty normalized
reference strings to differ within a quadruple. Separately exclude spellings
sharing references across quadruples. Report all strict scores, plus scores when
both global and witness comparisons have nonzero support for both pairs. For
these selected comparisons, average over the available questions per spelling,
and separately show only spellings qualifying on all eight. Show 0, 1–99,
100–999, 1,000–9,999 and 10,000+ observed focus origins. Give a normal
approximation using paired differences per spelling, with dependence and
selection caveats. Use a deterministic signed-column shuffle, whose generator
differs from the previous Python shuffle. The selection step has been run and
counts are known. No comparison has been scored.
