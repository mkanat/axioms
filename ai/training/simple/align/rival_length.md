# How much can candidate length explain?

The nominal rivals in the calibration sample include many apparent
disambiguation pages. Any score giving a point for each shared spelling could
then favor the actual counterpart simply because the longer page has more
chances. Keep all the original scores. Add three comparisons chosen after
calibration and before looking at development answers.

1. Ignore the question and favor the longer candidate by number of raw positions
   up to 96, then separately by surviving word positions. These are deliberately
   strong controls for the form of the candidates.
2. End both candidates at the shorter original length, and compare unweighted
   spelling counts, first positions on one displacement, and ordered endpoints
   separated by one through four positions. Leave the question unchanged. For
   another control give the two candidates the same number of surviving word
   positions, cutting each right after its last such position. Preserve all
   gaps. If no word survives in one of the candidates, both lose all positions
   and both tie.
3. Inspect earlier sense indicators and, if available, separate
   [ordinary disambiguation flags](../../corpus/simple/plan.md). These editorial
   labels and their presence or absence are solely for evaluation. For the
   stricter subset require the wrong ordinary rival be explicitly unmarked, no
   list-like pattern or Simple marker on any of the three texts, no shared six
   with the actual counterpart, and the opening favoring the rival. Unknown or
   changed item assignments stay outside this subset only.

Report this second analysis on all calibration, development and held-out
questions. These tests ask whether comparable amounts of surviving Mass help
choose the right article. Even matching raw lengths fails to equate the number
of ideas expressed and the prominence of a unique proper name.
