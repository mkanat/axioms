# Does an ordinary letter chain propose spellings as well?

[Overview](README.md) · [Construction results](writing.md)

This plan was written before running the comparison. The exchange results on the
same folios were already known. The final exchange rule confirmed 537 of 5,000
new spellings. Requiring every consecutive triple gained more than any other
check, so a model of consecutive signs alone may do as well.

## The chain

Read each training word as signs with Start and End. Count which sign follows
each run of the previous `k` signs, padding the beginning with Start. The
probability of a spelling is the product of the fractions of times each of its
signs followed that run, including End. Use no smoothing. List the most probable
spellings that never occur in training, breaking ties by ascending literal text.
Take the first 10,000, as for the exchange rule.

Try `k` from one through four. Count either every occurrence of a word or each
distinct spelling once. That gives eight chains.

## The comparison

- **Primary.** Choose one of the eight chains inside the training text. Withhold
  each of its folio groups in turn, propose 1,000 spellings from the rest and
  add up the confirmations. Take the chain with the most, preferring shorter `k`
  and then distinct spellings on ties. Refit it on all the training text.
  Compare confirmations in the first 1,000 per group against the strict exchange
  rule on `s0` to `s4`.
- **All eight.** Report each fixed chain too. The best of these is chosen after
  seeing the answers, so it favors the chain.
- **Does the exchange add anything?** Count the confirmations each list has that
  the other lacks. Take the first 10,000 strict exchange proposals and rank them
  by the chosen chain instead.
- **Elsewhere.** Repeat on the joined reading, on quires M and T, and on the
  five matched English samples.

Score with the [same program](score.py), including the expected occurrences
after rearranging the letters of each withheld word.
