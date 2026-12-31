# What if the spaces or written forms are unreliable?

We know the [earlier results](README.md) on these same texts. This follow-up
tests the dependence of a conclusion on observations that could be mistaken. A
failure to find witnesses is never a label of scribal error.

1. Align the two readings of uncertain spaces by their exact EVA unit offsets.
   Count single-sign words, and how many remain isolated when every uncertain
   gap is joined. Separate rows free of the marked uncertainties. Count each
   occurrence once.
2. Hold the [word matrix](matrix.py) and training observations fixed. Test the
   same held lines of at least three words. For rejected lines ask whether
   replacing one word by any observed word could satisfy all requirements. Also
   count the weaker condition that every missing pair touches one word. No
   witness for the omitted word is needed for that condition.
3. Separately, allow one space to be inserted, deleted or moved within two
   adjacent words. Then allow **all** internal divisions to change. Preserve
   every EVA unit, keep both ends, require at least three resulting words and
   record the effect of supplying the true count. Count any successful division,
   even a copy of training. These are upper bounds on recovery by choosing among
   these alternatives. They give the search the whole line.
4. Repeat on the joined reading, the clear subset of the main reading, withheld
   quires and all five matched English samples. Distinguish three to seven words
   from eight or more. Keep whole texts separate. Test the search against
   exhaustive enumeration on small examples.

A second test should address mistakes without presupposing any word division.
Run the signed-position check on the EVA units with all spaces removed from both
sides, with and without the original consecutive-triple check. For a rejected
row, ask whether one substituted sign could give a permitted row and how often
that choice is unique. As a positive control, take admitted rows, replace one
internal sign by a different sign drawn from the training occurrences and
measure detection and recovery. Use deterministic placement by row index and no
held-out information to pick the alternative. The introduced substitutions only
measure sensitivity to that intervention. No estimate of a historical error rate
follows from them.

## Direct check of whether the recorded gaps have positional evidence

The word-matrix and substitution counts above are now known. To test gaps
without assuming that words even exist, use the
[original space finder](../../wordspaces/README.md) with all spaces removed in
training and test. Use first-alignment peaks at width zero to avoid selecting a
threshold by success. Include the engine's contact rule and shuffled training
control. Repeat the exploratory width eight and original width eleven after
revision.

Score predicted cuts against the recorded ones. Keep the same letters in the
same order and compute the expected matches if the lengths between spaces were
permuted uniformly in each line. Also hold the first and last lengths fixed to
check for effects of the ends. Include all projected rows and the clear subset
separately. Check both readings and matched English. This asks whether spaces
fall in predictable places, leaving their function open.

## Could one damaged training folio be essential?

After the gap and artificial substitution checks, repeat the position tests
requiring every supporting observation to occur on at least two different
training folios. Count f85, f86 and fRos as a single source. This gives exactly
the rows which would still pass after removing any one training source. Use
whole unspaced lines of signs, lines of words and the original new spellings.
Repeat with triples. Use one document in place of one folio in English, with the
same foldout grouping. Do not rerank any list or change which targets count as
new.
