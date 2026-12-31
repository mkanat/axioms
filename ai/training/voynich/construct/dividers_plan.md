# Is there a better way to put the spaces back?

[Overview](README.md) · [Word division](spaces.md) ·
[Letter chain comparison](chains_plan.md)

This plan was written before running the comparison. We already knew that our
divider recovered 437 of 4,130 complete lines using 10,000 exchange proposals,
359 with training words alone, and that a [letter chain](chains_plan.md)
proposes Voynich spellings better than the exchange does. We have never compared
our divider to an ordinary method. The task is unchanged. Each line arrives with
its signs in order and every space erased.

## Our divider with different new words

Keep the weakest-boundary comparison and the training words. Add the first 1,000
or 10,000 new spellings from the exchange, from the letter chain chosen inside
training, or from the exchange as ranked by that chain. The last differs from
the first only at 1,000. **Primary question.** Do 10,000 chain spellings recover
more complete lines than 437 on `s0` to `s4`?

## Ordinary dividers

- **Word probabilities.** Choose the division with the largest product of word
  probabilities. A word's probability is its share of the training words. Set
  aside the share of training words that occurred just once, and spread it over
  all spellings by the chosen letter chain. This method ignores which words are
  neighbors. No proposed list is needed.
- **Chain with spaces.** Treat the space as one more sign. Learn how often each
  sign follows the previous `k`, and insert spaces wherever that makes the line
  most probable. Smooth by Witten and Bell's rule, giving a run weight against
  the next shorter run according to how many different signs followed it. Choose
  `k` from one through seven inside training, by withholding each folio group in
  turn and counting complete lines. Ties go to the shorter `k`. This method has
  no list of words at all.

**Second primary question.** Does either recover more complete lines than our
divider with 10,000 exchange proposals?

## Scoring

Count complete lines and individual words with both boundaries right. Our
divider gives no answer on a tie, as before. Report lines gained and lost
against the exchange with 10,000. Report separately the lines free of marked
uncertainties, those with an unseen word and those of eight or more words.
Repeat on the joined reading, quires M and T and the five matched English
samples.
