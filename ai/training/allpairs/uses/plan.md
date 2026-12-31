# Plan for grouping uses without descriptions

Use the [Structured homograph panels](../../homographs/README.md). Earlier
studies have already scored both panels, with descriptions. Develop here on dev
only and reserve test. Only use the spellings to direct training lookups. Use no
descriptions, supplied readings or number of readings in discovery. Restrict
observations to folded abstract windows extending 16 positions either side,
matching the panel. Retain alphabetic cues with training counts up to 500,000,
excluding the focus spelling. Compare a new occurrence with others of that
spelling.

Primary question on test is whether nested matrices give better agreement with
independent judgments than unconditioned pair evidence. Take every ordered A,B,C
of three pages with agreed labels A and B alike, C different, using only the two
named readings. Require identical original spelling at zero in all three and
remove every retained cue shared between any two from all three. No other words
or positions are visible outside retained cues. Score A closer to B as one, ties
as half. Average within each focus reading then across both readings and
spellings represented in both directions. Report ties, paired changes,
same-opportunity subsets, spread across spellings and all questions without
these controls.

Compare pooled, direct, signed distance sets, global cue pairs (up to 32 apart
in training abstracts), shared training occurrences of the target, shuffled
witnesses and a further change of origin to third symbols. Check how taking
connected components to closure compares with shallower steps. Freeze exact
comparisons after dev, before test. These are repeated comparisons of small
panels. The labels can share errors and do not establish a complete inventory of
senses.

## Freeze before test

Training group summaries and dev coverage have been inspected. Keep all
comparisons in [run.py](run.py) as specified in the
[methods](README.md#a-matrix-inside-a-cell). Primary contrast is normalized
overlap of shared origin sets versus normalized **global counts**, on strict
questions. Follow up with third words, strongest links and all links, their
shuffle controls, and upper bounds from sizes. Report paired changes against
global counts. Same opportunity means both A-B and A-C positive under both
methods, separately for the witness and third comparisons. Use the same
averaging rule on each subset. Also report redacted triples without requiring
identical case, and all triples with neither restriction. No tuning after test.
