# Checking the unpaired paragraph search

This check was written before opening any calibration material for the
[alignment study](../plan.md). It tests whether the two
[English collections](../../../corpus/simple/plan.md) remain separate, the same
spelling always denotes the same Mass, and the positions used for the proposals
are the ones supplied in the text. The [paper](../../../../symbols.md)
distinguishes observed positions from the positions available to a symbol.
Recovering a common subject in two articles supplies evidence about that
particular alignment. This check addresses the reliability of the measurements.

## Reconstruction

1. Start with the raw tokenized files. Independently compute the two row orders,
   verify every address against the scoring keys and identify the raw source of
   every public position. Verify the spelling vocabulary, the hidden, digit and
   capitalization flags and the truncation of each paragraph at 96 tokens. Tally
   the retained tokens, including lowercase recurrences suppressed because one
   of the first four tokens had that folded spelling. Positions of punctuation
   are never compressed.
2. Select up to 96 questions **per direction and cohort**, separately within
   each split, before reading the choices. Use the smallest SHA-256 values of
   `audit/simple/<side>/<split>/<cohort>/<ordinal>` in ASCII, with the original
   zero-based ordinal in decimal. Replay both visible and hidden versions of the
   same questions.
3. Use strings taken from the raw openings. For each single Mass or adjacent
   pair present in a sampled query, enumerate all paragraphs on either side that
   contain it. Repeated appearances in one paragraph count once. Stop recording
   the identities beyond 64 for each side. Keep separate incidence counts for
   the complete pool and its training rows. Any qualifying origin has its entire
   set of rows available.
4. Rebuild all comparisons from the original spellings and their first
   positions. Compute the 14 lexicographic orders separately, using the actual
   displacement or sum for each pair of positions. Check the proposed
   alternatives count, the top score, the number of ties and the chosen address
   including abstention against the saved files. Verify the reciprocal test
   where both questions were independently replayed.
5. For each true correspondence in the sample, ask whether it could have entered
   the comparison under either of two ceilings. First use at most 64 paragraphs
   for each origin on each side in the full pool, as declared. Then apply the
   ceiling using only the training counts. Zero in training qualifies under the
   second ceiling because agreement of both new rows supplies the positive
   evidence. This checks sensitivity to other queries being present. It makes no
   new predictions.
6. Independently permute planted rows, change the numbers denoting the
   spellings, change material omitted by the hidden filter, and vary the number
   of supporting paragraphs across 64 and 65. Check that a change to an omitted
   position cannot itself become positive evidence.

The output files are sealed before reading the scoring keys. The audit uses
those keys only to restore the text, stratify the questions and identify
corresponding openings after the search. Cases that overlap between directions,
and the dependence among many questions sharing a candidate pool, limit any
interpretation as independent trials.
