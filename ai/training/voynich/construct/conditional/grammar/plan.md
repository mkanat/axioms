# Do deeper matrices improve grammatical placement?

Follow-up to the [recorded choices](../depth/README.md), whose outcomes we know.
Freeze the count rule and all English questions. This tests the effect of
changing depth on these two-candidate decisions. No new training or source of
candidates. Compare successive depths on the same cases. Score grammatical
successes per attempt. An abstention earns no success. A descriptive win is a
positive weighted difference. Look for agreement across folds, and check whether
uncertain judgments could reverse it before claiming a reliable gain.

Stratify by sample, held fold and the complete sequence of choices at depths 2
through 5. R means recorded, A means alternative and T means tie. Take the first
40 questions by deterministic digest per full Brown stratum and eight per
excerpt stratum or all if smaller. This oversamples changes. Weight each case by
stratum size divided by draw size to recover the population estimates. Use the
first held occurrence of a repeated question. Restore original punctuation and
any truncated ending for grading only.

Credit originals automatically. Have two independent Sol readers grade every
distinct sampled alternative in context with the [grammar rubric](rubric.md),
including alternatives never selected. Hide methods and sources. Have the lead
review every disagreement before calculating results. Count grammatical rivals
passed over separately from invalid choices admitted. Neither ranking nor
abstention says that a placement is impossible.
