# Can two discovered alignments teach a third?

[Recognizing a counterpart](plan.md) sometimes depends on one identical
spelling. A successful alignment offers new comparisons between words with
different spellings. This experiment asks whether some of those comparisons can
in turn reveal other articles about the same subject. I chose the procedure
below before reading any alignment result. See the
[separate study](../mobility/) for a parallel test on intervals of varying
length and on known pairs.

## Observations from pages chosen by the aligner

Take the strict reciprocal matches discovered in the unpaired **training**
search with all Masses visible. The procedure can read only the unpaired
paragraphs and the original choices, with no information about correctness. Take
an origin A that occurs exactly once in each member and compare what appears at
one, two and three positions on either side. Keep the case of a word in which
the ordinary English side alone has X, the Simple English side alone has Y, and
X and Y are at the same signed distance from A. Require exactly one occurrence
on the side in which they are present. Drop numerals from these observations.
Continue to count punctuation in the distance. Count at most one supporting
paragraph pair for X ↔ Y, regardless of the number of origins under which the
observation can be made.

Retain X ↔ Y when at least three pairs offer that evidence, at least two
different origin spellings occur and X and Y are one another's unique strongest
surviving partner by number of pairs. Record the count, displacement and which
alignments contributed. Interpret these as **candidate correspondences**. In
particular, more general or more specific expressions may be suitable in another
account of the same subject without being interchangeable.

For a second pass, divide the shuffled Simple training pile in two by the parity
of the blinded row number. For each half, learn the reciprocal table on the
other alone, using the same criteria with support reduced to two pairs on these
smaller samples. In each half allow an accepted X ↔ Y to serve as an additional
origin, still requiring unique positions and exclusive new fillers. Then repeat
the original acceptance rule on all observations, with a first and later table
saved separately. Inspect gains and losses of correspondences. New origins seen
in just one further article can supplement earlier evidence. They need at least
three total witnesses and two origin spellings to stand on their own.

## What it changes

In the unpaired search on new articles, allow a Simple Y to take the place of
the proposed ordinary X. Replace Y by X in a single pass before discovering
paragraph proposals. Preserve all positions and the original visibility flags,
including exclusions determined by the literal opening. Recount both proposals
and placements across the entire mixed pile. Preserve the literal choices for
direct comparison. On **every** new question compare

1. alignments by Mass only,
2. the signed correspondence table and its extension,
3. the first table using reflected offsets instead,
4. the first table with destination words rotated among exchanges with similar
   numbers of supporting pages,
5. a more permissive comparison learned from occurrence in the same aligned
   paragraphs without checking relative positions,
6. a separate variant supplied with the known training pairings through the
   [other study](../mobility/).

The primary transfer is the first signed table used on the hidden Simple
questions. Count each change in choice against the literal vote. Measure how
many former misses were omitted from the candidate list and how many were
already among the candidates. Report loss of direct agreements, abstention,
unique winners and wins already obtainable by swapping the wrong words. Include
the more conservative decision to accept these new alignments only where the
original method had no reciprocal agreement. Analyze the visible case and the
reverse search too. With stronger evidence from already visible spellings,
additional exchanges can harm recognition.

This test supplies no assumption that learned partners can replace each other in
a sentence. Its target is recovering an article with the same subject. Assessing
actual wording is the task of the [corresponding writing study](../write/).
