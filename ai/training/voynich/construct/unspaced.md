# Stress tests for the word division

The Books parameters of the [space finder](../../wordspaces/README.md) produced
53 internal cuts after revision against 30,926 on the main reading. The engine's
own contact control produced 47,897. A rate difference is already apparent at
the first alignment. The following checks use the same corpus and are
exploratory.

## Spaces erased in training as well

Keep ten occurrences as the minimum. Vary only the command-line cutoff on the
widths of columns at the initial alignment from 0 through 12, inclusive, in
steps of one. Zero keeps every local peak. Eleven is the original Books setting.
Keep the identical four recounts and the revision. Score actual and shuffled
training letters at each cutoff. Retain the full sweep. Any peak identified
after seeing these results needs an independent test. For a sense of the
underlying scale, examine inferred cuts at the places where the two readings
agree, at ambiguous gaps and inside transcribed words.

## Spaces available in training

Try this stronger question at the level of complete Collections. Given the
ordered EVA units of a line, which divisions into words can the training
inventory supply? No discarded signs. Both the raw training vocabulary and the
lists of proposed words are already fixed. Use the first 1,000 and 10,000 of the
strict list, and repeat with the frequency list. Do not promote a new spelling
to an observation. Test all divisions as well as giving the exact number of
words in advance.

- Allow a sequence of witnessed or proposed spellings. Count how many ways there
  are to divide the line, whether the transcription's division occurs, and
  whether that is the only one. The line boundaries are given. Count projections
  with no division at all as failures.
- Require each space to have a witness with the same two signs each way.
  Separately require whole-word adjacency, as a restrictive control. Check
  boundary sources at Start and End separately.
- Compare the original ordering experiment's weakest-witness rule on divisions
  of **equal length**. Count the top ties exactly. Compare with the spelling
  inventory alone. Report cases that needed a new spelling separately, including
  both competing lists.
- Count complete lines and recoveries requiring at least two newly supplied
  words. Check the assignments on the primary reading, joined reading and quire
  tests. State which tests expose the length and which expose boundaries.

These are constrained construction tests. They do not measure free generation
and they presume a given choice of EVA transcription units.

## Follow-up after the equal-length test

The observed spellings and 10,000 strict proposals together admitted 2,024 of
the 4,130 actual divisions. With the true number of words, the comparison chose
886 correctly as sole winners. Test the same comparison over all lengths, giving
no count. The original ordering code minimizes the number of contacts at each
successive support level from weakest to strongest. If one ordered list of
strengths is a proper prefix of the other this prefers the shorter list. Do not
add a length penalty. Report separately whether the winner contains multiple
different new spellings. Also pass the training units from each width cutoff to
the same order and prefix tests as in [units](units.md).
