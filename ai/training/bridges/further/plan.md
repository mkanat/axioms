# Can a second change of origin reveal new related words?

[Similarity from Symbols](../../../symbols.md) suggests a loop in which
alignment gives evidence of Mobility, similar Mobility suggests similar Meaning,
and that Meaning permits further alignments. The
[first experiment](../README.md) used short utterances to pair four words, then
predicted positions in books by moving from one member of a pair to the other.
Here the new positions themselves provide the alignment for a **second set of
four words**. No word in the second vocabulary appeared in the first set of
1,640 selected words.

This is our protocol before we examine later word positions or collect judgments
on these examples. We explored the supply of alignments in A and B, including
individual words, variant ways of requiring repeated support and how often the
two proposed assignments agree. The data have been used in other studies. The
main earlier comparison used the rest of PG-19 training as one block. This study
partitions that block again and makes new predictions.

## Separate the witnesses

1. **A** is Tatoeba English training text. Start from the
   [frozen](../before.sha256) 410 groups and their position-based pairings. Each
   group contains four words that fit one entire utterance. Their other uses in
   two-occupant utterances determine the pairing. As in that study, word counts
   in B bound the initial vocabulary.
2. **B** comprises the first 1,218 PG-19 training books. It supplies the new
   alignments. Keep all case-folded tokens, including punctuation, and stay
   inside paragraphs.
3. **D** comprises the next whole training books up to and including the one
   bringing this second block to 100 million tokens. D supplies fresh placements
   and passages. The first study called D and E together C.
4. **E** is the remaining training books. Use E only to confirm proposals after
   saving them. Readers will never see E outcomes. No human or agent ratings,
   dictionary, links or translations enter discovery or prediction.

## What counts as new?

For either signed offset, +1 or −1 from an original word, take the B neighbors
that occur there in at least two books, with **no** occurrence there with any of
the other three words in B, or with any of the four in A. Use ASCII alphabetic
neighbors of at least three letters that occurred at least 20 times in B and are
outside all 410 groups.

Exclude an entire second group if **any** two of its words could already have
been linked by either of two observations.

- They fit the same complete utterance frame in A with at least three other
  letter-initial words, as in [the original inventory](../frames.py).
- They fit the same local frame with two distinct immediate neighbors, including
  boundaries, that admits at most five distinct occupants. Check this separately
  in A and B. Count every occupant, including punctuation, following
  [the local experiment](../../reciprocity/README.md).

Common individual neighbors and wider frames can still exist. The direct
comparisons below ask how much they explain. A word in one study can also appear
in another. Our evidence requirement concerns these particular pairs in the two
named inventories.

## Discover the second pairing

Take two different original groups G and H. Use a fixed sign in G and a fixed
sign in H, which may differ. Look for all one-to-one assignments in which each
member of G and its counterpart in H have permitted **the same new word**. Each
original group therefore proposes a pairing of the four new words. This is the
paper's proposal to change the origin to a proposed similar Meaning, applied
twice to the same four positions.

- Enumerate the four possible signs and 24 assignments per pair of groups. If
  several eligible sets fit one assignment, choose one by smallest SHA-256
  digest of the four **sorted** words. This choice ignores which original words
  were paired.
- The **primary panel** consists of cases where both assignments of the new
  words into pairs agree. Keep groups in digest order, using a new prefix for
  this ordering. Skip a group if any of its four new words was already used in
  this panel. The original groups can recur. Check how much depends on the most
  often reused originals and on the order of selection.
- Keep the **disagreements** separately using the same rule. Compare the mean of
  the two assignments with the one neither proposed. Sharing examples between
  panels is possible.

As another check, require a common fixed neighbor on the other side of the new
word in the **same row**. Use only one original group for this check. Keep one
group of new words per original group and sign. For each fixed neighbor, take at
most five candidates per original word, preferring more distinct books with the
original adjacency and then earlier first occurrence. Among all eligible sets
choose by the digest of the four sorted words and then fixed neighbor ID. Again
retain disjoint second groups in digest order. Report this comparison
independently.

## Test the new positions

Do the four words proposed by these alignments actually admit one another's
positions? For each of them, look for fresh alphabetic followers in D outside
the group and the full initial vocabulary of 1,640. Require a witness in two D
books, **zero** with any of the other three words in D, and zero with any of the
four words in A and B. Hold the offers fixed under every assignment. Keep up to
five per donor by the number of supporting books, then earliest first
occurrence. In the main comparison give all four donors the quota of the one
with fewest offers, including zero. Each recipient thereby gets the same number
of chances for every assignment.

As an intermediate check, look in D for the local frames of at most five
occupants defined above. Does a proposed pair share a local frame yet? Report
this separately from predicting new individual positions.

The primary count is how many times the proposed partner has that follower in
**at least two E books**, compared with the mean of the two alternative
assignments. Report opportunities, gains, losses and coverage. Also check
predecessors, single-book confirmation, the first offer alone, and the effect of
using every donor's own quota. Absence in E leaves a placement unconfirmed. A
book can repeat another book.

### Comparisons on the same words

The two selected alignments give an exact partial-match control. Ignoring the
pairing, every possible exchange has the same two original groups and signs in
common. All three assignments tie. For additional comparisons, score each pair
and prefer the assignment with the stronger weaker member, dividing credit
equally among ties, as in the first study.

- Compare B and D word frequencies separately, dividing the smaller by the
  larger. Also compare spelling by matched letters in order divided by the
  average length.
- Compare B and D signed neighbors directly by the
  [original overlap](../propose.py). Count every neighbor and include the edge
  of a paragraph.
- In all 410 original groups count opportunities for two new words to be aligned
  at the same sign from **different** original words. Use the same exclusivity
  and two-book requirements as in discovery. Count each contributing original
  group once. Compare this partial support with the count that additionally
  requires the original words to be paired. Also compare their shares relative
  to the number of original groups occupied by either new word.

## Read the words independently

For the primary panel extract one use per new word in D. Prefer a short
punctuation-delimited sentence, excluding the other three words and the eight
originals. Prepare all six comparisons per group with complete displays. Two
separate agent sessions see each pair in opposite order, with the method,
proposed links, IDs and counts hidden. Each reader sees at most one comparison
per group. The readers share a model family and can make correlated errors. No
human evaluation is implied.

The main Meaning count is how many of the proposed pairs both readers put in S
or C, compared with the two alternatives on the same uses. S indicates
substantially the same concept, C a close concept within a narrow class or a
related sense. Distinguish opposites, more remote relationships and unclear
cases. Count grammatical exchangeability separately. Keep missing displays in
the denominator. Report the exact instructions with the reader files and give a
reproducible example of the complete chain.
