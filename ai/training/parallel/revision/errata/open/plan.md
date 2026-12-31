# A reader at the opening quote

How much of a natural continuation can we write from positions in a book that
the reader has already seen? A training example in PG-19 book pg43627 reads
`Page 36 , ' villanous ' changed to '` up to the cut. The next part begins
`villainous ' ( he writes a villainous hand ) .`. Predict the first token, then
try to continue through the end of the paragraph. The first word, its length,
the existence of a closing quotation mark and the presence of an actual
correction must all be unknown at the cut.

## What we already know

The [two-choice experiment](../plan.md) has examined both spellings in the
second half of PG-19 training books. It locates notes in the first and last 75
paragraphs. Its results motivated this question. This is a new prediction task
on previously studied material. Within the first half I inspected examples,
counted eligible openings and ran exploratory predictors, including an early
comparison on 2,500 books with spelling counts from the entire first half. These
pilots are for design only. The order counts below include the fix to advance
the 75-paragraph window even if the trigger line has a cut.

Use the same first 14,300 training books for all learning. Evaluate the next
14,300 as the main sample, then the 50 development and 100 test books
separately, without updating evidence. Previous experiments have used those two
small splits, though the notices have not been studied there to our knowledge.
Freeze the prediction code, training tables and this plan before applying these
writers to those three samples. Keep all cases and trace selections by book ID,
zero-based paragraph and count of visible tokens in that paragraph.

## Which prefixes qualify

1. Begin a possible block as soon as a token contains the letters `transcrib` or
   `errata`, ignoring ASCII case. Use the rest of that paragraph and the
   following 74. Triggers can extend a block. Search anywhere in the book.
2. In one such paragraph stop after a quote, a single alphabetic token X,
   another quote, one to six tokens containing no separate quote, then a further
   quote. Accept straight single and double quotes and curly double quotes, with
   the [prepared tokenization](../../../../corpus/README.md). Allow overlapping
   openings and keep even paragraph-final ones. The intervening tokens form the
   **phrase**.
3. In the earlier books use the two-choice count of books where only the first
   or only the second spelling appeared outside the note blocks. A book can vote
   once on each side for a phrase. The **main sample** uses only phrases
   entirely made of alphabetic tokens with at least two books supporting the
   prevailing side and at least four times as much support as the other side.
   Keep both directions. This restrictive question sacrifices coverage, so also
   report every opening. For direction when there is no exact match, use
   [the earlier alignment](../plan.md) of phrases at signed offsets from the two
   origins.
4. Allow the writer the visible opening, all earlier completed paragraphs
   outside these triggered blocks, and finished earlier notices from previous
   paragraphs. The same paragraph contributes no additional examples. Nothing
   carries over from one evaluation book to another. The search cues and
   thresholds are our choices. We give no meanings to the intervening words.

## What to write

Test three uses of [Similarity from Symbols](../../../../../symbols.md). These
are proposed rules built on its Mass comparisons, signed positions and alignment
of Collections. The paper supplies no spelling threshold or ranking.

- **Mass.** Treat a word as a Collection of letters. Align the longest common
  prefix, then the longest nonoverlapping suffix. Require at least one retained
  letter and a single unequal interval at most two letters long on either side,
  allowing empty intervals. Its cost is the longer changed length, except an
  adjacent exchange costs one. Search all alphabetic spellings in the earlier
  vocabulary outside blocks used in the two-choice task and in the visible body.
  Also write strings by transferring a learned interval change, in either
  direction, between the same two flanking letters or boundaries. Require the
  result to give the same alignment. Exclude X itself here and test copying it
  separately.
- **Direction and letter positions.** Orient each distinct pair of earlier
  spellings with just one side attested toward that side. There were 6,151 such
  pairs, of which 4,750 align. For each change measure the number of distinct
  pairs with both flanks, the sum of counts for each separate flank, then the
  count without flanks. Keep the reversed table too. The simple comparison
  prefers presence in this book, then any attestation in the body or earlier
  inventory, smaller cost, higher book count, higher earlier count, then
  alphabetic order. The learned comparison inserts literal pair evidence before
  cost and change support after cost. When the first side is expected in the
  body, try writing the opposite kind of spelling by preferring absence in this
  book, a previous reverse pair, lower cost, reverse support, absence and low
  frequency in the earlier inventory. **Directed** selects this inverse rule for
  the first side and the learned comparison otherwise. Test their exchange as
  well.
- **Position in the book.** If a previous notice with the same phrase and
  opening mark has a second word followed by a quote and that word could be
  located uniquely in the body, use its position as an origin. Use the most
  recent such notice. For strong second-side phrases, earlier books with
  consecutive usable positions gave 500 forward steps, 28 backward and two
  stationary. Counting each book once gives 206 forward, six backward and six
  ties. Use the winning direction to resolve ties among the closest body
  spellings before frequency, keeping the simple rule if the walk finds none.
  Compare a walk in the opposite direction, either body boundary and the simple
  rule on exactly the same openings. The **joint** writer uses the directed rule
  and applies this walk among local ties remaining after letter evidence, before
  frequency.

Compare additional controls in [writer.py](writer.py), including prior quotation
replay, phrase-only replay, most frequent near spelling regardless of cost,
lowest cost before presence, the earlier vocabulary alone and the book alone.
Separate giving priority to literal pairs, using raw changes and using changes
in matching positions. Every rule makes one choice, with alphabetic tie breaks
and abstentions scored as misses.

## Can a word lead to a longer continuation?

Use the joint word and the most recent earlier tail of at most 64 tokens with
the same phrase and mark, starting with a single alphabetic token followed by a
quote. Compare replaying the tail, writing just our word and the visible closing
mark of X, and replacing every recurrence of the old word in that tail. For a
further step, align a second use of the old word in the tail with a passage in
the earlier body. Expand maximally in both directions within its paragraph,
requiring another alphabetic token. Use the longest alignment, then the more
balanced, earlier in the tail and earlier in the book.

Transfer its offsets to our word in the body, substituting that excerpt into the
revised tail. Try up to 32 occurrences per word and prefer the closest place
with room for the excerpt, counting one extra step between paragraphs. Compare
the first usable occurrence and a fixed two tokens on either side. Fall back to
replacing the word, then to writing it with the closing mark. All of this
precedes seeing a single token of the true continuation.

## Comparisons and potential failures

- Primary comparison is joint versus simple exact next token on the main sample.
  Report both possible directions, total successes, equally weighted mean per
  book and paired wins/losses. Also compare directed and ordered individually to
  simple. Contrast walks on openings with a strong second-side phrase, a usable
  origin and multiple closest body spellings.
- Count how often any eligible spelling could succeed. After prediction,
  distinguish earlier occurrences of the same unordered spelling pair from
  unseen changes. Among distinct alphabetic changes keep a further check with
  one first occurrence per unordered pair, excluding pairs found in either
  search of earlier notes or previously in this book. Separate targets present
  in this book from those absent. Check spellings unseen in any earlier training
  book including its notes and anywhere in the visible prefix. These are
  diagnostics. They never restrict the primary score.
- Score full nonempty continuations through the paragraph boundary including
  punctuation, and also the first three alphabetic tokens where the original has
  that many. Separate targets containing two distinct alphabetic words, and
  openings where an excerpt can actually be moved. Report representative errors
  and the number of contributing books. A continuation can be a pure quotation
  or a recombination of visible strings. Neither establishes broad command of
  prose or the meaning of an unfamiliar word.
