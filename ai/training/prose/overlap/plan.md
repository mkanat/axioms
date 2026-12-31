# When has the writer already seen the answer?

This measurement uses exact Collections of adjacent positions in
[Similarity from Symbols](../../../symbols.md). The unit is one
[English Wikipedia paragraph](../../corpus/links/README.md) with the common
case-folded token IDs. Include punctuation and numbers as ordinary positions. A
run can cross a period. It cannot cross a paragraph boundary.

The check reads the evaluation answers **only for reporting**. It uses the
unlabelled prose and receives neither page titles nor link destinations. A new
Collection can consist entirely of familiar words. It can also be a quotation
from a source outside the training data.

## Questions fixed before the full evaluation

1. Is the entire held-out paragraph present as one uninterrupted run in any
   single training paragraph? Count an occurrence **anywhere** in a longer
   paragraph, even for one word. Report coinciding whole-paragraph boundaries
   separately using the independent
   [whole-row ledger](../../corpus/links/overlap.py).
2. Does a run of at least 32 consecutive positions occur anywhere in both
   paragraphs? Report the two conditions separately and their union. A **clear**
   row has neither. The threshold follows the
   [earlier passage check](../../corpus/articles/positions.md).
3. For every nonempty opening with six further real tokens, count the exact
   six-position continuation as observed whenever the same Collection occurs
   anywhere in one training paragraph. Reserve a separate marker for a shorter
   remainder. Also check the result within clear paragraphs.
4. If the six are absent as a unit, what is the largest width k for which
   **each** consecutive k-token piece occurred in training? Width zero means
   some individual Mass is absent. At five, both five-position Collections occur
   but their six-position combination does not. Report all positions, clear
   paragraphs, all-alphabetic sixes and the first eligible answer on each page.
   This last check can put extra weight on formulaic openings. Repeated and
   adjacent positions are dependent.

The first three checks were specified before examining the pilot outcomes. The
fourth follows inspection of the pilot exposure counts, before looking at the
full development and test outcomes. The pilot uses a small set of complete
training and development pages. Recompute pilot positions with the full training
set when evaluating development. We will run test only after the writers and
their evaluation choices are settled.

## How to check completeness

A training occurrence anywhere is a witness for all its sub-Collections. An
occurrence of the individual sub-Collections can involve different rows. All
searches in [the scanner](scan.cpp) retain actual positions so witnesses can be
inspected. They compare the exact sequences of IDs. The position filters used
for faster lookup have no role in the decision.

- For a held-out paragraph shorter than 16 tokens, select a single position,
  then check the entire paragraph around each matching occurrence. At 16 or
  more, use the first 16 positions and verify the remainder.
- For a long shared passage, take the disjoint held-out positions 0–15, 16–31
  and so on. Every span of length 32 contains an entire such block beginning
  between zero and fifteen positions after its left edge. Hence any shared
  32-span can be found by matching these blocks. Extend left by up to 15, then
  require enough positions to the right to make 32. Retain any one witness. A
  separate whole-paragraph check continues even after a 32-span is found.
- For six-token answers, index every available continuation and examine every
  possible training start. Retain its first match. Two identical questions still
  get two records.
- [Verify](audit.py) the positions directly in the integer tables. Check a
  systematic sample of the positive witnesses in the separate, case-preserved
  token files too. On the pilot, replay **every** decision with
  [the original positional lookup](../../completion/index.py).
- For an independent check of all matches and absences, read the length of the
  longest previously observed literal suffix at each cut. A continuation is
  present exactly when the suffix six positions later has width at least six. A
  paragraph has a shared run precisely when some suffix reaches 32, and occurs
  in full precisely when the last suffix reaches its length. These identities
  require the variant with just **one** training occurrence sufficient,
  searching every visible position with no maximum width.
- [Shorter pieces](pieces.py) use that same table after generation. The
  consecutive k-token pieces end at positions k through 6 of the answer. Every
  corresponding suffix must have width at least k. Check the two extremes
  independently against individual vocabulary membership and the direct
  six-position scan.
