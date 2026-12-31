# One spelling, different reports

The [previous lexical comparison](../confirm/README.md) could rely entirely on
the three isolated words. We now keep one ambiguous word X in place and change a
single **other** word Z in a sentence using X. Supply both possible descriptions
of the Meaning as earlier reports on that spelling, using different tags. Ask
for a new report on the current use of X, which requires the new tag and a
choice of description. This is a closed distinction with supplied descriptions
and an open ending. It tests assigning a reading and using that to write. It
cannot demonstrate the independent discovery of definitions.

## Pilot

We tried [78 earlier pairs](../../../ambiguous/README.md) with both the noun and
the cue marked. These pairs were not reserved for us. In the pilot, nearest
positions at the exact signed distance in the prompt gave 26 pairs for the
observation groups below. Retaining side and allowing any offset within forty
places gave 55 and removing both restrictions gave 59. A comparison using only Z
with the words in the descriptions gave 54, 63 and 64, respectively. We will
check the pooled versions against one another as well as the other position
comparisons, keeping all results. Inspired by
[the earlier homograph comparison](../../../homographs/README.md), we use two
separately supplied descriptions as starting points for organizing the observed
positions of X.

## Second panel

Twelve new sessions are each writing eight fresh pairs under
[these instructions](authors.md). Authors have non-overlapping initial letters
and the [78 earlier nouns](earlier.txt) are reserved. Aim for half the cues
before X in each author's work. Retain every item. Obtain two separate blind
readings of each pair with order randomized and pairings reversed for the second
team. Use the [reader rubric](readers.md). The authors and readers are from one
model family.

Before viewing these examples or outcomes, save digests for this plan, the code
and the new items. Score both whole reports separately with equal fractional
credit for a tie. Count both correct uniquely in each pair as the main result.
Also report reversal, same answers and at least one tie. A choice based on X
alone cannot pass a pair. Report the results on all 96, the subset where both
readers support the intended pairing, and the subset with no unknown noun or
cue, no empty description after filtering, one word changed, no noun or cue in
the descriptions and no visible descriptive words after filtering. Report paired
success separately by writer.

## Procedure

Use the same PG-19 training index as before. With positions relative to a zero
word, keep at most forty positions either way within a paragraph. Take at most
120,000 occurrences of that zero word evenly spaced in the sorted index.
Case-fold for the observations and preserve original case for writing. All
reports are selected and transformed by the earlier block alignment. Record
delimiters and the central word are supplied. A pair of square brackets marks Z
for the first test. The two versions of a prompt are never considered together
at inference.

For each earlier report, retain alphabetic words absent from the other report
and both tags, with 1 to 1,500,000 appearances in training. Call the two sets A
and B. For each X in the index, look for an occurrence of a member of A within
forty places. Likewise for B.

- **Assigned.** Keep a group of X observations associated with A alone and
  another associated with B alone. Compare the fraction in each group having Z
  in the required positions. An empty group gives zero. The primary reading uses
  all offsets in the band (`unique_near`).
- **Both.** Also allow X observations associated with both descriptions into
  both groups.
- **Direct.** Drop X from the index comparison and change the origin to Z. For
  each term in either description, count sampled occurrences of Z with that term
  in the opposite offset from Z. Divide by the sum of the two words' frequencies
  as in the earlier ambiguous study. Keep the largest value per description. For
  the main control allow all offsets (`direct_near`).
- Compare exact signed distance, the absolute distance, sign alone and pooling
  all offsets for each method. In a separate comparison use the pooled direct
  rule to break ties in the pooled assigned rule.
- **Unmarked.** Remove the indication of Z. Use every other visible alphabetic
  word in the sentence with 1 to 1,500,000 appearances in training. Keep each
  one's own distance from X. Accept the union of their matches in the Assigned
  and Both procedures, again testing all four position measures.

If both earlier reports propose different answers, the higher support chooses.
Keep both in a tie. The task supplies X and a short text labeled by X for the
new example. It also supplies the two earlier labels of X in the form to be
used. This differs from asking the program to select which word of an arbitrary
text requires explanation.
