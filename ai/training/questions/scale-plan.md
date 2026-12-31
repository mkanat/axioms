# How much does the position evidence depend on its source?

After the new blind position test, hold its 224 agreed questions fixed. Keep the
previously discovered movers and the tie rule from Tatoeba. Replace the position
counts alone with counts from PG-19, first one million raw tokens, then ten
million, a hundred million, a billion, then the whole training set. Finish the
book crossing each threshold. Count every eligible occurrence in PG-19. Use the
original deduplicated Tatoeba table as a reference.

Add an independent placement test in PG-19's 59 held-out books remaining after
the [shared passage screen](../corpus/overlap.md). Split paragraphs at
standalone periods, question marks and exclamation marks. Take the period-ended
stretches with 3 to 20 words under the same filter. Keep the first occurrence
after case folding. Require exactly one of the known movers, somewhere inside
the row, excluding the usual simple addition and the two movers associated with
spelling changes. Move it to the front and see whether each rule puts it back in
its exact former position. Some such rearrangements are poor questions. This
second test asks only about Position.

After scanning both training sources, remove test items if **any** candidate
placement occurs as an eligible complete statement, even if the candidate
differs from the reference. Keep this set fixed across all sizes. Also give the
unfiltered result for the previous Tatoeba questions. In books use both raw
totals and equal weight per book. Check cases where the mover went past one word
separately from those with longer openings.

## Additional check after the first curve

How much depends on the mover's own Mass? Before running a second scan, fix
three more comparisons. Keep the original loss term, cases and thresholds.

1. Pool the position counts for the two gained pairs across the 30 Masses that
   could have been displaced. Treat them as one Collection identified by shared
   Mobility. Keep the two neighbors at their original spellings.
2. Consult that pooled column only on a side with no observations at any
   positive distance for the particular ordered pair.
3. Keep the original `peak` comparison but break ties immediately at the
   earliest position, removing the support criterion from the first corpus.

Compare on the same rows at each size, weighing books equally as well. The
earlier score columns must reproduce exactly.
