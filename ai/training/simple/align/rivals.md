# When the title points to a different subject

In the [different-title collection](../../corpus/simple/plan.md) a Simple
English opening may have a counterpart under a different title in ordinary
English **and** an ordinary article with its exact original title on another
subject. Use the text of both candidates without supplying the titles. Which has
stronger evidence of describing the same thing as the given opening? This is a
second, deliberately hard comparison on supplied candidates. It complements the
unpaired search.

## What the choices can see

Use the [same visible and hidden positions](direct.md) and fixed 96-position
limit. Count each Mass in all the question and candidate rows from training and
the current split. Include all distinct ordinary alternatives, including the
otherwise unpaired ordinary rivals. An introduction present twice contributes
once in this comparison. Remove exact duplicate texts from the supporting
observations before counting the row frequencies. Repeated spellings inside one
paragraph count once.

Score **both candidates**, even without support under the 64-row cutoff. A tie
gets half credit. Preserve all ties, including zero evidence for both. Keep
separate forward and backward scores and the numbers of cases available in each
split. Include the prior true-page agreement, the length of shared text, the
presence of uppercase Masses and numbers, and whether the two rival paragraphs
themselves share a passage as diagnostic controls.

- **Same as the direct search.** Count distinctive singletons and adjacent
  pairs, then rarity, then agreement at one displacement, then number of common
  words.
- **Any shared spelling.** Count distinct words, including words seen on more
  than 64 pages. Compare to aligned pairs, first occurrences with signed or
  reversed displacement, the first four positions, and exact opening length.
- **A position shared by several origins.** Require lexical words at signed
  distances from one to four. Count how many distinct position triples of the
  form (word, distance, other word) occur in both. Compare with the reflected
  analogue, the same endpoints disregarding distance, adjacent pairs only, and
  with all clues from the first four positions removed.

The primary diagnostic asks whether the visible paragraphs as a whole can favor
the independently identified subject when the first position or the first four
spelling sets favor the other topic. On such disagreements ask whether any
improvement persists after removing all six-position runs shared with the actual
counterpart and cases where a candidate is a list of senses. The title matches
and paired subjects were set by the corpus procedure independently. Neither
requires identical wording, and a later entity assignment can be imperfect. If
two answers discuss closely related topics, identifying the wrong page need not
imply confusion about every word. Inspect errors and retain all cases in the
first score.

This design precedes examining the rival examples. Use training, calibration and
development to explore additional placements. Freeze them separately before
opening reserve or test.
