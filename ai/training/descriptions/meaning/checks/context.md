# Does the intended use matter?

The [isolated readings](plan.md) allow any familiar sense. This separate reading
test asks what happens when a specific use of X is shown. It follows an
unlabelled rehearsal. Among 142 provisional choices, five had a strictly spelled
alternative of the same width with a better rate of common articles. The
following test also makes the two positional decisions disagree. No dictionary
evidence or reader response enters this test's selection.

## Compare two possible counterparts

A proposed partner Y of X survived the main election in
[the discovery study](../plan.md). Compare it against the strongest unchosen Z
for the following question.

- Look at all recurring proposals for X of the same target width as Y. Require
  both X,Y and X,Z to pass the [strict spelling test](plan.md). Require no word
  in common between Y and Z.
- Count how many articles have both expressions in their respective rows, at any
  displacements. Divide by the sum of the two expressions' total article counts
  in those roles. Take the unique highest rate among these eligible
  alternatives. Ties leave no rival. Z has to win this comparison strictly
  against Y.
- Now count only the articles at the displacement pair favored by the discovery
  procedure. Keep the same denominators. This time Y must have a strictly higher
  rate than Z.
- This alternative considers X only. Y has already passed the reciprocal and
  minimum support checks. Record separately whether Z passed the same support
  minimums and whether it also won a reciprocal election under the
  any-displacement rule. These requirements may leave very few comparisons.

Take up to 96 such questions. Use the same SHA-256 greedy exclusion of shared
words, pass quotas and refill as for the [primary test](plan.md). Then include
as many of the original 128 or fewer observed rival readings as have no word in
use so far. If two assignments are literally identical ask only once and count
this reading in both reports. Report the two sets separately.

## Ask about a new use

Use only the reserved fifth of **training** articles, zero-based ordinals
congruent to four modulo five. Take first prose paragraphs with 8–80 tokens and
exactly one occurrence of the entire X, counting overlaps and folding case. For
each X keep the smallest SHA-256 value computed from X and article ordinal.
Break any competition for that article by a separate fixed hash. Do not replace
an unavailable source. Keep the whole paragraph including its original case.
This selection needs neither candidate spelling to choose the occurrence, and it
never inspects the reserved short descriptions. A separate tally excludes every
paragraph mentioning either candidate in full.

Two new blinded readers per item each see only one candidate for the same X.
Keep the paired assignments on opposite sides of the [packet split](sample.py),
with different readers for the two sides and from the isolated test. The
[rubric](passage.md) asks separately about the marked use and whether the
expression would be warranted in a description of the main subject. This
distinguishes a word that applies to someone else in the paragraph from a valid
but less related description of the main subject.

Compare agreement by both readers on a close relationship (S, N or L) for the
disputed candidates in the first set. This is the primary endpoint. Show S
alone, agreement about applicability to the main subject, the combination of
applicability and a close relationship in context, and uncertainties. For the
repeated pairs in the second set, compare changes between the isolated judgments
and the contextual judgments for each arm. Such differences can also reflect
variation between readers and the different wording of the rubrics. Preserve the
full judgment codes and all denominators.
