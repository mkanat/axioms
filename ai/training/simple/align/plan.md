# Can the paragraphs find each other?

[Similarity from Symbols](../../../symbols.md) suggests that alignments can
supply their own evidence for further alignments. A first paragraph in one
English Wikipedia edition gives an account of a subject. Another paragraph in a
second edition may give a different account. Can the text alone tell us which
ones go together? Can the alignments it finds help resolve new cases?

## Separate the two sides

Use the [two English editions](../../corpus/simple/plan.md), including both the
equal-title and different-title cohorts. The creators of these files used IDs,
titles and shared item evidence to identify pairs. Keep that key for scoring
only. Independently permute the two sides. The writer gets only the tokenized
English openings and the tokenized Simple English openings in their new orders.
No page labels, title, metadata, dictionary or annotation. The same code
predicts in both directions. In the main experiment the two pools contain
counterparts for one another, though openings can be missing. This is a
substantial restriction. Do not use the correct correspondence even to remove a
possible false match.

- Discover training matches on the training sets **alone**. Save predictions
  before checking them. Pass these alignments to a
  [separate exchange study](../mobility/) as an alternative to known pairs.
- Include all training introductions among the alternatives for each later
  split, mixing both cohorts throughout. Query the entire pool each time, with
  no indication which openings will be scored. Evaluate introductions of the
  indicated split only. Keep the earlier English training exposure of
  calibration and reserve distinct from the original development and test
  assignments. Use calibration for adjustments and development for the last
  check before freezing. Never combine them with the final two tests.
- A success means choosing the independently linked page. It does not prove that
  any two words are interchangeable or even that the two accounts agree on the
  same claims.

## What to keep

Compare up to the first 96 original positions, beginning at Start. In the
visible experiment use any Mass containing a letter or digit, folding case. In
the hidden experiment drop the first four positions and any recurrence of their
spellings. Keep a token only if the original token consists of letters and is
lowercase. Apply this separately in every paragraph. All omissions leave the
other positions fixed. Hidden suppresses many obvious names, dates and numbers.
A lowercase word can still identify a named thing. Measure the effects of each
intervention after selection.

## Choose an alignment

1. Use a single spelling and a pair of adjacent spellings as origins. Count the
   rows on each side where each origin occurs. Propose every other paragraph
   sharing such an origin with at least one and at most 64 paragraphs on
   **each** side. This threshold limits the search and keeps commonplace
   agreements from supplying their own candidates.
2. Count distinct such shared origins. Prefer the greatest count, then the least
   total number of paragraphs on the two sides for any of those shared origins.
   Then align on each common first occurrence. Prefer more distinct shared
   spellings agreeing at one signed displacement, then more shared spellings
   altogether. Each spelling contributes once at its first visible position.
   This is an experimental ordering, not a formula given by the paper.
3. Keep the first proposal in the independent order at an exact tie. Record how
   often a single winner exists and whether choosing either way returns to the
   same paragraph. For a stricter training source use only unique reciprocal
   wins with at least two shared distinctive origins. Count all abstentions as
   misses when scoring unrestricted recognition.
4. Use the identical list of proposed pairs to compare a simple count of shared
   Masses, matches on opening positions, numbers and capital letters,
   distinctive single words, pairs, and alignment by displacements. Reverse the
   direction of the positional test to separate order evidence from merely
   possessing the same words. Where appropriate, isolate cases without matching
   openings or long shared stretches. All these variants still benefit from the
   proposal condition.
5. Inspect the restrictions against a direct enumeration. Report the number of
   genuine pairs omitted by the search rule, effects of retaining only
   reciprocal winners, both directions of lost/gained answers, and overlap with
   training.

Now use the matches found on unpaired **training** paragraphs. Compare the
occupants between two coincident spellings. If two different occupants recur
across several independent alignments in different frames, try using the one to
recognize the other in a new paragraph. Ask which previously missed matches are
recovered and how many false matches are introduced. Include tests against
natural, paired alignments supplied by the corpus as an explicitly
supervised-by-pairing comparison, and disordered exchanges. Record any
additional controls, design choices and negative results separately. This first
protocol predates the calibration and training results.
