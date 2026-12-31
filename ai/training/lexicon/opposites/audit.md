# How concentrated is the result on actual positions?

After seeing the primary results we noticed that the higher average hit rate
came with **more distinct openings losing than winning**. A few openings could
explain the difference. Also, a writer can choose a word without knowing whether
it is an opposite.

Use the completed forecasts without making any new ones. Keep the same matched X
M sample, first use per document and weighting as in the [first plan](plan.md).
Perform these descriptive checks on the training articles and turns used to
score those forecasts. The primary outcomes, direct dictionary results, reading
judgments and follow-up writing results are known. These additional summaries
have not yet been run.

1. Drop the first 1%, 10% and 50% of distinct X M prompts in order of likelihood
   of prior exposure. Count occurrences in the books, rounding down the number
   of prompts dropped and breaking ties by interval ID then word ID. Recompute
   both rates for each writer.
2. Among the dictionary comparisons with both kinds of links, count how often
   the actual next position contains any of X's listed opposites. Do the same
   for synonyms. Keep both the full denominator and a separate, conditional
   comparison restricted to listed links. The latter asks how often a link was
   opposed, **given** that the author wrote one of the listed words. Keep X M
   combinations with both conditions represented under the relevant denominator.
   Also check the subset with at least ten full observations on each side.
3. In turn, restrict to the original comparisons from the same definition, in
   the same utterance frame, with the two words' frequency and co-occurrence
   within a factor of two, and with no spelling used for discovery of the first
   letter change. Finally use the 235 matched triples, counting the proposed
   alternative against its control irrespective of their labels.

In all cases a dictionary label describes the spelling. It cannot show whether
the meaning in a specific passage is the stated one. Every answer that qualified
before these diagnostics remains in the main writing results.
