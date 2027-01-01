# How many open candidates are grammatical?

This is an exploratory English study. Pilot inventories of set sizes are known.
Freeze the questions, evidence bands and sampling rule before reading outputs.
Use the Brown test gaps with two supplied tokens on either side. Preserve
punctuation as origins, fold case, allow any alphabetic training token. Keep the
hidden center out of the lookup. Do not rank, truncate or add the original.

1. Intersect all four signed columns from the paper. Any two surviving words
   share these four Mobility observations. Report every candidate in this pool.
2. Among survivors take those seen between both immediate neighbors together as
   direct examples. Count supporting documents, once per document.
3. For every other survivor, compare its two-sided placements with those of
   every direct example. Admit it by Similarity if they share any other
   immediate frame. Count distinct such frames across all examples, once per
   frame. Separate no examples, no shared frame, 1–4 shared frames and 5 or
   more. Compare with the entire pool and direct examples alone.
4. Test direct support from at least 1, 2, 5 and 10 documents. Also check an
   entire five-token window observed together. Check both precision and how many
   gaps still have any candidate.

Use nested Brown training prefixes of about 35k, 175k and all alphabetic words
and a separate pair of PG-19 prefixes of about one and five million. End on a
row boundary. Keep the test fixed. Remove matching whole rows. Changing sources
changes more than size. Use two disjoint halves of test documents for an
internal consistency check. These Brown questions have appeared in earlier work.

Count a distinct gap and word once per training size. Exact originals pass.
Within each training size, test half and evidence band, take up to 60 nonexact
gap-word pairs by digest. Separate complete five-token witnesses from other
direct choices. Grade every distinct sampled construction in full context twice
under the grammar-only rubric. Blind both readers to provenance. Lead review
resolves disagreements. Report estimated totals by weighting each draw back to
its band. Empty gaps count against coverage. Uncertain outputs do not pass.
Broad frames can dominate the candidate-weighted answer.

For a provisional high-confidence rule ask for at least 90% grammatical
candidates with a one-sided 95% lower sampling bound of at least 90% in each
half, at least 100 covered gaps per half and at least 10 held documents per
half. Check nonexact alternatives separately. These are proposed targets, not
part of the paper. A threshold seen here needs replication on fresh text.

## Concentration check added during review

Many sampled lines came from the same gaps. Before aggregating the votes, add a
sensitivity check that omits the ten gaps with the most candidates under each
rule at each size, breaking ties by ascending gap number. Reweight the remaining
draw in each stratum to its remaining population.

## Follow-up after the main results

Ten gaps supplied 5,152 of 6,849 full-window candidates on the largest book run.
Before collecting any additional votes, check all full-window sets up to 50
candidates inclusive on all five sizes. This is the smallest of 1, 5, 10, 20, 50
and 100 retaining at least 100 gaps per half on the largest run. It is
deliberately exploratory. Drop entire broader gaps. Grade every member of each
retained set and reuse earlier decisions for identical displays. Repeat the
summaries for limits of 1, 5, 10 and 20. Report the same coverage and 90%
criteria without sampling error. Also report the fraction of retained gaps where
every candidate passes.
