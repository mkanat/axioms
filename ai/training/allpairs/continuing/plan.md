# What if we keep adding each answer to the matrix?

We know the [eight-position result](../origins/README.md),
[longer suffix comparisons](../../long_origins/exhaustive/README.md) and
[gap study](../condition/plan.md). This is a separate experiment with a new
question. When a writer continues on its own words for six decisions, should it
keep **every earlier position it can**? Can two disjoint groups of older
positions check one another?

## Decisions

Use the [paper's](../../../symbols.md) case-folded Mass alignments and
Collections plus explicit selection rules. The next position is zero. Include
punctuation. Each of the preceding positions has its own signed distance. A
question requires the words at some chosen subset of those distances to be
present at one and the same training occurrence. Allow the target to be End,
once per training row, with no clues from the next row or from before the start.

For a nonempty subset to qualify, at least one proposed next token must have
witnesses from two different training documents. Take the most frequent such
proposal by number of occurrences. Break ties by earliest supporting occurrence
in training order. The fallback for an empty subset is the training mode among
ordinary tokens, punctuation included. One control uses only one witness
throughout.

- **Suffix** chooses the longest qualifying consecutive suffix. **Literal** does
  the same with the single witness rule.
- **Three** chooses among all subsets of the nearest three positions. Prefer
  membership of the nearest available position, then the next and so on. For
  example −1 and −3 together beat −2 and −3.
- **All** applies that order to **every** supplied or generated position back to
  the first. **Reverse** reverses only the words older than the nearest three
  before applying All each time. This changes earlier evidence while preserving
  its inventory.
- **Even** and **Odd** each retain the nearest three then consider only earlier
  even or odd distances respectively. The two Collections can use overlapping
  training witnesses. **Both** adopts their common proposal when they agree.
  Otherwise it uses Three. **Keep** uses All unless the Three proposal has even
  one witness under the full selected Collection or All falls back. Keep then
  uses Three. This adapts an earlier consecutive rule to the gapped case.

Each rule sees only its own generated text after the initial prompt. Recompute
its decision each time. Stop after predicting End or six tokens. No repetition
veto. Test whether the previous All alignment plus its proposal can still supply
any next token with two-document support, and whether fresh All search then
recovers exactly that alignment. Check the search against literal subset
enumeration on small rows. Record gaps, reach of earlier positions, side effects
on stopping, repetition and whether whole outputs appear together in training.

## Samples and scoring

Use
[prepared casefolded text and the existing indexes](../../completion/README.md)
within each corpus. Give the first eight tokens for Brown and Books and the
first 32 for WikiText and PG-19. Include rows ending at the cut. Use every
eligible row in Brown, Books and WikiText. In PG-19 omit the
[previously flagged books](../../corpus/overlap.md) and take up to 100 eligible
rows per remaining document in ascending SHA-256 order of document ID, slash and
zero-based prepared row number in decimal. Exclude no prompt based on what
follows. Record repeated prompts and report separately the cases where the
entire prompt is unseen as a contiguous unit in training. These partitions have
been used in previous studies. Do not reuse earlier replies. Run on development
before test and disclose changes. Supply no answers or answer lengths to the
writer. Seal output before joining targets.

Primary comparison is All versus Three on the first decision of the larger PG-19
panel. The direct question about continuation is how this difference changes on
exact completions through six. Record next, first two and first six decisions on
all prompts, counting an exactly timed earlier End as completion. Also isolate
six actual tokens remaining, with no End in that target. Include the number of
correct leading decisions, wins and losses against Three, Suffix and All, and
directions by document. Note whether extra answers can already be found as whole
strings in the corpus. Score all other controls as secondary comparisons. Check
the changes that involve an alphabetic first target. Exact agreement with one
reference cannot settle other possible continuations or coherence.
