# Can we keep a short ending intact and still say something new?

The earlier [exchange](../completion/exchange.md) could attach a topical clue to
an unrelated first half. In a [later test](../interiors/plan.md), changing a
middle interval sometimes destroyed a complete thought. For the opening about a
key, `the reception for which he was dressed` became
`the lock in which he was dressed`. Try widening an interval, as in the paper's
[alignment of Collections](../../symbols.md#alignment-of-collections). Retain
every word of a short ending and its period.

## Decisions before reading the fresh prompts

Two independent authors supplied 24 pairs of unfinished stories apiece. One
author was asked for everyday narratives, the other for older storybook, travel
or outdoor scenes. Each pair changes exactly one word with at least four words
following it. Generate separately, supplying one opening and PG-19 training
positions alone. No answer list, hidden length, changed position or paired
version goes to the writer. Only the displaced control takes more text.

1. Find a short ending of five through eight distinct words and a period in a
   row after a match to the opening's last one to three words. Sample at most
   16,384 positions per width.
2. Take up to three rare words from before the final four prompt positions. Seek
   a word in the first three positions of the short ending that follows the
   prompt's last word **at the same distance** in two other books, in each case
   with the earlier word preceding both. Sample at most 32,768 uses per earlier
   word and count up to 24 positions forward before a stop. Sum the fractions of
   supporting books relative to the two words' frequencies, using all nearby
   uses for the numerator after subtracting one book. Choose the strongest
   earlier word per ending. Multiply by the squared suffix width up to three and
   double if that whole short ending occurs in a second book.
3. In descending order, try at most 16 such endings. Keep the strongest new
   position intact. Between two adjacent words at or after that position, insert
   two or three words observed between them in a different book. Require one
   more position on each side in **that same observation**. The final prompt
   word and the period can take part. Prefer the addition with the most other
   sets of four surroundings observed both with and without it. Require at least
   two such sets. Use up to 16,384 observations per flank query, 48 candidate
   additions per ending and 128 observations per proposed addition.
4. Require the new ending alone, excluding the period, to have at most three
   quarters of its words in any contiguous training passage. Exclude copies
   within one insertion, deletion or substitution. Check the whole index. Record
   the base and both occupied and empty positions.

Compare the unedited base, selection using only direct counts at the same gap
and width, omission of the same-distance requirement, origins from eleven pairs
ahead within author, insertion just before the period and the earlier `early`
exchange rule. The period rule can choose a different short ending. The earlier
rule retains its original length and novelty requirements. Report its near
copies separately.

## What counts as a success?

The primary method inserts **inside** the short ending. Count all 48 pairs,
including abstentions. Require two readers independently to accept both whole
sentences as natural, intelligible story sentences. Two different readers must
match **each ending separately** to the intended opening over the other. A
reader can decline to choose. Reject missing, identical and literal giveaway
endings for this joint score. Report the individual outcomes too. Arrange the
blind panels so no reader gets two displays for one pair within a task. Recheck
accepted sentences with new readers. No grades enter generation.

Development used the earlier 40 interior pairs and illustrative fragments. We
inspected alternative priorities for suffix width, local counts, frequency,
repeated endings, alternative positions, and direct sourcing from an earlier
word. We also tried two separate flanks and wider insertions. Initial readings
on development were discouraging. In particular, the successful key example was
sought on purpose. All cutoffs and rankings are experimental choices.
