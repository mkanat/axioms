# Storage experiment plan

Measure the cost of representing observations. No prediction or test score. Use
the Brown train/dev/test concatenation, including punctuation, as a single input
for this accounting only (previously used splits). Use PG-19 training through
the first complete line reaching 10 million tokens as a larger query case. Count
the full training expansion using every row length from the prepared PG-19
index. Casefold, split on whitespace and retain every row.

1. Use the existing completion index as the occurrence store. Inventory ordered
   endpoint pairs and third positions, with replacement as in M, and also count
   distinct-position triples. Report the longest row's contribution. Build a
   second packed on-disk table of all ordered pair witnesses for Brown, grouped
   by Mass pair with signed gaps recoverable. Measure nonempty cells, distinct
   signed gaps per cell in total and actual bytes. Check every bucket against
   total pair/third counts.
2. Time pair lookups for all ordered pairs among the four most frequent Masses
   (including the diagonal), and all ordered pairs drawn from first, middle and
   last tokens of the longest row. Also query the first 1000 Masses in code
   order against the most frequent Mass. Retain duplicates between workloads.
   Compare the full occurrence pair multisets across indexes on Brown, and
   against an independent direct row scan on both inputs.
3. For the most frequent pair (top Mass twice), compare a third-symbol histogram
   over all positions, computed by expansion and by weighting each row by its
   exact pair multiplicity. Check against each other. Check all operations on
   synthetic fixtures including repeats and empty rows. Use single process CPU
   seconds and logical file bytes. Report limitations.
