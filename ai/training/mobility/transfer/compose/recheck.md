# Independent sensitivity check

Decided after the first census, before collecting any new judgments. Three
reclassifications alone could move 23/416 to 20/416, below the 5% benchmark.

Recheck all 160 test rows with a disagreement or uncertainty on **any** edit in
the first panel. Include the one fully agreed failure after successful singles
and 40 rows selected uniformly without replacement from the 348 fully agreed
successes, using Python Random(20270103) in file order. Hide group, original
labels, sources and sibling variants. Shuffle and assign all seven variants per
row to fresh pairs of GPT-6.2 Sol readers at high effort. Use the
[original rubric](plan.md#reader-instructions). A fresh GPT-6.3 Astra reader at
medium effort rules on any new splits or uncertainties without seeing either set
of labels. Lock those votes before comparing panels.

Replace all seven decisions for each of the 160 disputed rows. Preserve the
other 456 rows at their original decisions to give the comparison the same
616-row base. Report single-pass eligibility changes, retained, lost and new
failures, any unresolved combinations, plus results if the 41 masked checks are
replaced too. On the fixed 416 initially qualified rows, separate the loss of a
single from failures retained despite all three singles passing. Compare the
independent decisions on the 41 checks directly. This is a sensitivity analysis
conditional on the original disagreements and a sample of checks. It does not
estimate a fresh population error rate.
