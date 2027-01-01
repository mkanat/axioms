# Can we distinguish Meanings after matching Mobility?

Exploratory. We know the [earlier results](../../similarity.md) on these texts.
This plan precedes scoring. A training inventory check for sample 0, EVA and
full Brown in s0 gave about 221,000, 105,000 and 6,320,000 directed pairs with
two or more shared immediate positions including a designated common column. How
many give informative questions, especially in both halves, remains open.

## Comparison

Follow
[the matrix proposal](../../../../../symbols.md#4-combining-the-matrices). Use
the shared corpus splits. Use all five folds for each small Brown sample and
each Voynich reading. Use s0 alone for full Brown as a size check. This reuses
the source documents of the small samples. Keep words with at least three
occurrences in training, 32 for full Brown to restrict cost and test stronger
evidence. Split training documents into halves in hash order for a separate
agreement check.

1. Align each occurrence on its supplied word at zero, within its sentence or
   line. For X designate its immediate signed position shared with the most
   eligible words (lexical tie break on the position). Y and Z must both have
   occupied that position and each must share at least one more immediate
   position with X. For full Brown keep the best 256 alternatives per X by
   intersection over union of immediate signed positions, including cutoff ties.
2. Require Y and Z in the same power-of-two training count band, matching the
   same number of first and last signs of X and in the same five percentage
   point band of immediate overlap with X. On held tests also match their held
   count bands. Examine exact counts within bands separately.
3. Compare intersection over union of distinct sets. Use immediate positions,
   literal positions at offsets −2, −1, +1 and +2, all pairs of the latter at
   different offsets even if witnessed separately (Cartesian), and pairs
   actually seen in one occurrence (joint). Retain the common column in all.
   Shuffle each column independently across occurrences of its central word
   including gaps, then recompute joint comparisons as a further control. Higher
   overlap wins. Keep ties, including no common evidence.
4. Grade the frozen scores. WordNet checks whether noun entries share a sense or
   immediate parent (primary), then only first senses. Check held document
   sharing and shared new immediate positions absent from both training rows as
   indirect tests on all texts, requiring all three words seen in held
   documents. Compare only triples with one related alternative and one
   unrelated by that test. Grade each triple once per fold and test. No
   dictionary, tags or held text in computing training scores.

## Denominator and decisions

For each X average all eligible Y versus Z comparisons, crediting ties half.
Average equally across X within a fold, then folds within a sample and samples
within small English. Report variation across the five disjoint samples. Also
count decisions directly, including ties, gains and losses against literal and
the other controls. Check where joint breaks literal ties. Require joint to beat
all controls on the primary score pooled across small samples and in at least
four of five samples, with improvement over literal also on first senses and
full Brown before claiming a consistent gain.

High confidence requires a strict joint choice agreeing with the same procedure
run on each of the two halves using only that half's observations. Keep the
original questions. Compare all controls on this subset and report coverage and
the number of distinct targets. As a check on repeated words, also take a greedy
disjoint set of high confidence triples in deterministic hash order without
consulting which answer won. Use each word once per test across folds of a
sample. Even these questions still share training documents. Treat fewer than
100 disjoint decisions as thin evidence. No test here establishes the Meaning of
an individual occurrence or a Voynich translation.

## Follow-up after seeing the high confidence reversal

On small English, check whether unequal numbers of related and unrelated rivals
can explain why counting each comparison and counting each X give such different
answers. For each X preserve all eligible noun spellings and the number related
in each matched group. Randomly reassign the related labels within that group 39
times, holding all scores fixed. Reapply the agreement and word-disjoint
filters. Repeat for first senses. Also count each distinct winning alternative
once per X and fold. This describes how selection affects these scores. The
artificial labels need not be consistent across groups, so this diagnostic
cannot supply independent tests of Meaning.

## Second follow-up after the reassignment check

To separate the choice of disjoint examples from the distribution of the
answers, reserve the first word-disjoint high confidence triples in the same
order using only the existence of noun entries for eligibility. Reserve all
three words even when the triple will prove ungradable. Only after reservation
check whether exactly one alternative is related to X and compare every method
on those cases. Apply to small and full Brown. The two tests use the same
reserved words. This reexamines data already used above.

## Extension after the full Brown s0 result

Repeat the full Brown noun checks on s1 through s4 with identical thresholds,
scoring and target averaging. Keep s0 separate. Look for a joint advantage over
all controls on any senses and over literal on first senses. These training sets
overlap, so agreement checks sensitivity to withholding different files. Keep
the disjoint and reservation checks on the original s0.
