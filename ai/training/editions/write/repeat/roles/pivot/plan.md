# Can changing exactly one word change who acts?

Use the [same BSB and ASV training passages](../plan.md) and learned
correspondences. Retain the [matched experiment](../twins/) as a pilot. There
the immediately surrounding three words were the same across two contexts, but
many other words were different. In this experiment exactly **one** word in the
source changes. The interval between it and the repeated word can also grow by
four words. Include a different change at the same position where the listener's
role should stay fixed.

## Open requests

Fix the procedures before obtaining six new [authors' texts](prompts.md). Each
author writes twelve sets. Each set calls for three versions of a modern
instruction, different at just one position. Two versions change the role of the
listener, as with "check on the runners before you leave" and "check whether the
runners before you leave". A third retains one of those roles. Move the
difference from four, five or six positions before the second "you" to eight,
nine or ten by adding the same four words within the interval in all three
versions. Within a given instruction ask for the continuation after either
"Thou" or "Ye" has been supplied at the very start.

In Near give the target through the position immediately before the second
"you". In Early give just three target positions. Always give one complete
modern source and which of its positions repeats. Give the location of the
change **only to hint controls**. Each version is a separate request. No
alternate sources or options enter writing. The [readers](../twins/reading.md)
judge whether the intended role was clear in the modern instruction alone. Use
two fresh AI readings per instruction. Keep all six versions of any one set in
different sessions in each round. Keep every set in the main test.

## Use one alignment to find another

The [paper](../../../../../../symbols.md) suggests aligning symbols by their
observed Mobility and comparing Collections where a variable number of positions
can intervene. We implement this proposal as follows. There are no supplied
grammatical classes in the writer.

- Start with the same [two pairs of forms](../README.md) and the
  [order of their alignment](../twins/README.md) learned from paired passages.
  Call the aligned groups G and H. In BSB to ASV these give "thee" with "you",
  and "thou" with "ye".
- Where the source word X begins an eligible aligned interval with one of these
  four forms, record the **previous source word P**. Which group is best
  supported for X one position after P? Require at least two witnesses and no
  tie. Call this the immediate choice for P.
- Examine two consecutive alphabetic words P E. Count where X occurs **three to
  six positions after P**. Count separately for each E, the immediate choice for
  P and the actual aligned group for this later X. This aligns different P words
  through their immediate positions. A site can participate at several
  distances. We inspected training counts for several starting words, positions
  and distances in developing this rule. For "the" after P, the earlier choice
  "thee" or "you" gave 222 later occurrences in the opposite group and 149 in
  its own. The other choice gave 117 opposite and 37 in its own.
- **Scan** all adjacent alphabetic pairs after the earlier X, starting at least
  three positions before the current X. Keep pairs where P has an immediate
  choice and E has at least two observations with each immediate choice in the
  preceding counts. Maximize the smaller of those two totals, resolving ties at
  the **closest** position. Use the counts for E and the immediate choice of P
  to predict the later group. Again require a unique leader with two witnesses.
  This can use the observation at a new distance in the request.
- Choose the form from that group compatible with the earlier target word,
  retaining that earlier word if undecided. Use the same letter and continuation
  rules as in [Letters](../plan.md). A skipped position is a miss.

## Comparisons

Keep Base, Memory, Letters and [Joined](../twins/plan.md). In **Wider**, extend
Joined by four positions on the previous side. Unlike Joined, Scan and its
variants read the complete modern source for their comparisons to earlier words,
even if the writer has departed from that wording in the target.

- **Inside** limits Scan to the last six source positions. **First** breaks ties
  at the earliest origin. The following controls all use the same origin as
  Scan.
- **Literal** uses only the observed P E pair at distances three to six without
  sharing counts across P. **Withheld** drops just that P from the shared votes.
  Its immediate choice still enters. **Bare** pools all E.
- **Exact** requires the same distance in training, up to ten. **Far** uses
  distances seven through ten. **Reverse** requires E P in training with the
  first of the two words three to six before X.
- **Distinct** compares the two ways to align the immediate groups with the
  later ones. Count pairs of observations with different immediate groups and
  different later groups in each order. Choose the more frequent order if each
  of its two cells has at least two witnesses.
- **Opposite** always takes the group opposite to the earlier immediate choice.
  This is a strong control for a pattern suggested by training.
- **Hint** supplies the changed position in place of having to find a pair. Also
  do so for Literal, Distinct and Opposite. Even when P has no immediate choice,
  the marked Literal can use the exact words.

The pilot gave 49 of 72 four-pronoun contrasts for Scan, with two swapped.
Joined got 25 with nine swapped, Opposite 48 with none swapped. Scan chose a
pair ending in "the" for 137 of 144 instructions. Use "the" at half the changed
pairs in the new exercise, another word at the other half. Authors choose the
actual wording subject to the instructions.

## Comparisons to report

The principal checks are the four correct pronouns and four swapped pronouns,
**short and long separately and jointly** for Near. Compare Scan against Joined,
Wider, Inside, Literal and Opposite, showing all other controls. In the
additional same-role cases count how often either number changed pronouns, and
how often all six pronouns were right at each length. Treat several answers tied
together by the same evidence as dependent. Report by author, distance, before
or after, "the" versus another word and whether both readers agreed with the
intended roles across both lengths. Include the all-six wording check when all
readings of that set agreed. Keep the number of times Scan found the actual
position in both contexts. Check also two words, six positions and whole exact
endings for the four requests, plus Early with all beginnings wrong. These are
small constructed comparisons with many repeated patterns.

As a separate exploratory transfer check, use ordinary BSB to ASV rows in
development and test where "you" appears exactly once in the source and exactly
one of the four forms appears in the target. With **no** target information
known, predict just the aligned group. Run the same search from the start of the
source. Compare with the directly preceding word and with the majority group,
showing how often no group was supported. The target may have used the
corresponding spelling in a different way. The earlier work already examined
these ordinary passages. We generated these position records during pilot
development and left the scoring for after the freeze.
