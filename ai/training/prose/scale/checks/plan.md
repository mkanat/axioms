# What if two samples of English give different answers?

[Alignment by Mass](../../../../symbols.md#alignment-by-mass) asks for enough
examples to learn the possible placements of words. Two disjoint groups of
articles of about the same size can offer very different placements for a
particular opening. Part III's
[vote by position](../../../../symbols.md#2-similarity-by-set-of-positions) can
give a third answer after pooling the observations. Check what the individual
ballots force and what changes when the remaining articles enter. Treat finding
the same position as evidence of **Mobility**. A vote count alone says little
about the Meaning of a replacement.

This protocol belongs to the [scale study](../). Its smaller pilot exists for
verification. These training and opening draws use the same Wikipedia source as
the [other prose studies](../../files.md). The writing rules have already been
exercised on this source. The plan and programs here will be fixed before the
scale study's full-sized outcomes.

## Equal opportunities

Take the same main opening of each nonempty development or test article. Each
writer sees the same opening and earlier paragraphs where applicable. Answer
keys enter the comparison after all the answers for the partition are sealed.
Include abstentions in all denominators. Each article counts once. The extra
dense openings provide a separate check of the logical implications below, with
no extra weight in the primary comparison.

Compare A with B at the same sampling fraction, separately at 1/4096, 1/512,
1/64, 1/8 and 1/2. Article and token counts can differ. Neither draw may supply
a missing observation to the other. The primary comparisons use the literal One
writer and Text, by column at +1 including End and by whole ballot on six real
positions. Compare also Short One, Confirmed and History. At a six-position
request followed by an early End also count success through End, using all
requests as denominator in this additional check. Actual drafts to 36 positions
get a separate comparison on the smaller free sample.

For every comparison show how many answers agree, how many agree but miss the
author, how many match only on A or only on B and how many match on neither.
Look for direction changes across fractions and the two sides. These are two
particular draws. The observations across fractions are nested. A recurring
example or a majority on one draw cannot establish the effect of observing some
precise number of English words.

At the same sampling fraction separate disagreements by the **observed**
positions available to One at that opening. W is the longest contiguous ending
of the given prefix with a training occurrence. An occurrence supplies a vote.
An article may supply more than one.

1. Neither side has a final spelling, just one does, or both do.
2. When both have the final spelling and W differs, does the longer match help?
   Look separately at the competing case where the shorter match has **more**
   training occurrences. Hold the article side fixed in the directional counts
   before combining them.
3. At the same positive W compare support in distinct articles. Show the special
   cases of equal site counts, and of **more** articles with **fewer** sites.
4. Compare the number of votes for the two literal winners at the same W. Also
   require equal site counts. For the column writer take support for +1. For the
   whole writer take the complete vote including an early End. The controls and
   Text may reject this literal decision, so these counts always describe the
   available evidence for One.

Use the main openings throughout and check the cases without an entire paragraph
match or any 32-position run in the full training text, holding that criterion
fixed across all sample sizes. Excluding short rows that have an exact training
copy changes the question. A positive difference conditional on a wider match
need not justify always choosing that match. The topics and spellings causing
the difference can also affect the writer's success.

## What pooling can force

At the last step A and B partition full training. Keep the source order of all
occurrences. Let U denote the full collection of training articles. Use the
[ordinary One ballots](../../literal/) in this argument. Ties go to the earliest
supporting occurrence.

- `W(U) = max(W(A), W(B))`. If one is strictly longer, the voters in U are
  exactly those of the longer one, in the same order. Width, sites, articles,
  winning supports, ties and replies must agree with it. This holds even for the
  column ballot through all of its positions. If both widths are zero, One
  abstains everywhere.
- With equal positive widths the voters are disjoint and the article and
  occurrence counts must add. If both whole ballots choose the same reply, U
  must keep it and add the two supports. If their replies differ and U chooses
  **neither** of them, both halves must have provided votes for the chosen
  reply. Otherwise, at least one original winner has as many votes in U and
  still wins any residual tie by its earlier position.
- In column voting, apply the same argument at +1. If both halves elect the same
  first position, each retains just its voters with that first position. Those
  survivors still form the pooled voter's disjoint parts. Apply this argument
  through every shared elected position. At the first split the pooled winner
  can be a third Mass. It then has support at **that position after that shared
  prefix** on both sides.
- Beyond that split the elections in A and B can have different histories. A
  pooled column reply chosen by neither side can occur on just one side. For
  instance, A supplies `ax` twice and `aw` once. B supplies `bz` four times and
  `ay` three times. They elect `ax` and `bz`. Pooling gives `a` by six votes to
  four, then `y` by three votes to two for `x` and one for `w`. The complete
  `ay` occurs only in B.

Check these consequences on every main and dense opening. Contrast the forced
stability at unequal W with actual changes for Short One, Confirmed, History and
Text. Their access to shorter alignments, counts elsewhere or article history
can preserve or change answers. When U creates a distinct reply, count how often
it agrees with the author. Compare with the cases of losing a reply that a
smaller sample got right. Include the outcome where both smaller samples failed
and pooling also failed. Agreement by the two half ballots is a further check of
reliability.

## Independent evidence

Read the underlying [source files](../../../corpus/links/) outside the sampling
and writing code. Check page ID assignments and projected article and paragraph
boundaries including empty pages. Compare every projected token in order with
its required original. For each occurrence in every projected index check the
exact spelling, preceding two Masses with paragraph padding and original order
among equals. Strict order and the total count prove that no position is omitted
or indexed twice. Check every bit and address in the return index directly from
preceding occurrences in its row. Check that spelling IDs with zero occurrences
neither supply alignment votes nor acquire the alphabet flag of a different
unseen spelling.

After issuance, reconstruct all evaluation text and draws from original page IDs
and unprojected paragraphs. Recheck representative evidence for the actual
literal decisions in a single sequential reading of training. Take every
sixteenth article in main sample order, starting with the first, at all sizes.
Count exact positions, articles and support for the proposed replies. Check also
every main and dense case where the pooled One whole answer differed from both
smaller answers, and likewise for the first column split and new complete column
replies. All witness searches stop at paragraph boundaries. Earlier positions in
an article are not additional voters in the One ballot. No checks on outcomes
can select an alternative writer here.
