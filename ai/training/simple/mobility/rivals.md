# Can we identify which new wording to use, after losing X?

The first [position question](questions.md) ranked an article taking Y over one
preserving X. On development, the specific joint rule ranked them correctly 61%
of the time with half credit for ties. The balance between Y and X among **all**
article outcomes gave 67%. Perhaps the evidence just predicts where the ordinary
author used a word which other writers would drop. Check the latter first by
ranking pages on the observed proportion of Simple accounts without X, ignoring
which other words appeared.

Here is a stronger follow-up. Hold X fixed and compare **two changes**. The two
alternative spellings must be disjoint in words. Give each one exactly the same
sample of X occurrences. A training introduction in ordinary English must
contain X just once, with no published alternative to X anywhere in that
introduction. This can leave very little evidence, especially for common
spellings with numerous partners. Let those cases stand as ties. Keep only
questions on new ordinary introductions allowing at least two absent
alternatives. The proposals available on an ordinary introduction are all
published Ys absent there.

Count occurrences of Y in training when X disappeared, out of all training
occurrences of X that disappeared in the same surroundings. Both numerator and
denominator are counts of articles. Also count Y in the same circumstances but
divide by **all** observed articles, whether or not X survived. Use the same
ordinary positions as in the first question. Freeze these predictions before
assessing the new alternatives.

## Matched changes

For one X take all the ordinary introductions on which the Simple account
dropped X and used exactly one of the offered complete spellings. Pair two such
articles if each offered both spellings and the authors made different choices.
For each X sort articles by a digest of the row and greedily choose the first
unused compatible partner. Match each article at most once per X. Keep the two
spellings disjoint. Do not require that one start with the same letters as the
other.

Predict the pairing with the larger sum of observed shares. Requiring the same X
gives both candidate spellings the same denominator within an article. The
prediction based entirely on losing X must tie. The one using only the
unconditional pair counts must also tie. Compare the nearest positions,
one-sided placements, reversed positions, and the primary joint placement from
the first experiment. Report outright wins, losses, ties, lack of evidence and
equal credit on ties. Count separately assignments where at least one partner
requires a later round and those where each choice kept both original neighbors.

The scoring pair is a diagnostic selection among a complete set of prior
ordinary-only offers. It gives the answerer two possible changes and rules out
retaining X. A separate unconstrained writing task must also decide whether
anything should be changed.
