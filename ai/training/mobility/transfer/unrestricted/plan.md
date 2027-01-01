# Ordinary three-word changes

What happens if we remove the filters designed to force novelty? We know the
earlier estimates on [selected triples](../compose/books/README.md). This plan
precedes the new judgments. Keep the same frozen 606 reciprocal pairs, exact
spelling and case, and the same 2,000 PG-19 titles, in the
[original order](../compose/books/plan.md). No further training, grammar rules
or ranking by the eventual answers.

## Denominators

Count all 2,743,963 supplied paragraphs, then compare directly on the 526,570
short paragraphs used for the earlier eligibility calculation. Show the
intermediate filters. For each record the count of paragraphs and titles
supporting one, two or three edits. For the main question choose three different
**positions**. Repeated source words are fine. Every combination of three mapped
positions yields one different text from that paragraph. Count the combinations
by source occurrence. Also count distinct source words, adjacency and the old
novelty requirement separately. No novelty, proximity, frequency or contextual
check enters the main choice. The word map itself retains its original
thresholds.

## Which output is judged?

1. Primary. Take 2,000 uniform draws with replacement from the short paragraphs
   with at least three mapped positions. In each, choose three positions
   uniformly without replacement among mapped positions. This measures one
   ordinary try per answerable paragraph. Multiply by exact coverage to estimate
   a grammatical first try per input. Include the 2,000 originals as hidden
   controls. Also judge all three single edits separately in the first 1,000
   draws for comparison with the earlier conditional result. The program cannot
   use these judgments.
2. Candidates. Draw 2,000 times uniformly with replacement among **all**
   three-position choices in the short population. A paragraph with m choices of
   position contributes m choose 3 candidates. This answers the question about
   the whole inventory of candidates.
3. Raw input. Use 1,500 independent draws as in (1) on all supplied paragraphs
   supporting three edits, with no capitalization, length, punctuation or
   duplicate filter, and include their originals as controls. Preserve whole
   paragraphs including any fragments.
4. To isolate the original novelty restriction, remove that condition alone from
   [the book experiment](../compose/books/plan.md). Keep three distinct source
   words and at least one adjacent pair of edits. Among qualifying triples in
   each book, take the closest pair, then shortest span, then original digest
   tie break. Grade every selected title. Compare on the same 600 original
   titles using their prior votes. A change of paragraph is allowed in this
   comparison. This is a different question from a random three-position change.

Use separate fixed pseudorandom streams in file order, seeds 20270111, 20270112
and 20270113 for (1)–(3). Retain repeated draws with their weight, share a
decision on identical displays and keep variants from the same source in
separate packets. Present anonymous unmarked text with the
[earlier grammar criterion](../compose/plan.md#reader-instructions) to two
independent readers. Send every split and joint uncertainty to a separate reader
without votes. Originals are quality controls graded blindly, excluded from
generated results. Use no grades to modify proposals.

## Decision and precision

For (1)–(3) show exact binomial intervals for accepted draws, conditional on a
fixed population of labels and independent draws with replacement. Use equal
tails and 5% family error across the three populations for intervals and
comparison to the prior 95% practical target. Require the lower bound for passes
to reach 95% to support it, or the lower bound for definite failures to exceed
5% to refute it. Otherwise the result is unresolved. Calculate sensitivity at
10% definite failures or 1% nonpasses, requiring at least 90% power. Report the
diagnostic single results, control counts, agreement, coverage,
leave-one-book-out range and the fixed book comparison descriptively. Preserve
failures and uncertainties even for bad source text. No claim of independent
books, infallible readers, identical Meanings, or a rate for other text.
