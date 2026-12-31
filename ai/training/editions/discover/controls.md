# Which observations can explain a match?

These are secondary contrasts in the [passage alignment study](plan.md). We keep
training and writing separate, and compare decisions on identical questions. The
executable rule inventory is in [common.py](common.py).

## Literal clues and the order of possible partners

`length` credits the shorter length relative to the sum of both. `words` and
`narrow` count the intersection of the sets of distinct words, once uniformly
and once with the exposure votes. `order` and `literal` preserve order, again
with uniform and exposure votes respectively. `mirror` reverses the offered row
in the weighted comparison. `letters` also accepts two words when their
nonoverlapping common initial and final letters together supply at least three
letters and at least two thirds of the longer word. These tests use the same
factor of two and sum of weights as the main comparison.

For partners using **only shared neighboring origins**, compare the pairs of
words immediately surrounding an occurrence in the two unpaired editions. Use
Start and End at the two outside edges. A pair of origins can have up to 16
different occupants across the two editions. Require two distinct shared pairs
of origins to link two occupants (`flank`).

Most other controls start with the proposed **training passage pairs** from the
literal comparison. In the result files the bare names select a **unique
reciprocal** highest fraction at the two endpoints.

- `topic` counts anywhere in the paired rows, `gap` restricts to one shared
  interval, `edge` additionally requires equal distance from either endpoint.
  `opposite` measures from the other side on the second row. `equal` requires
  both distances equal, `point` a single position on each side.
- `rotate` turns the right partners of `edge` by half a list within bands
  defined by the bit length of their second-edition exposures. `different` drops
  links with a common pair of initial or final letters or one word contained
  within the other. `reflected` reverses the target positions during the final
  comparison with `edge`.
- The ending `_either` permits several partners as in the main study. `_close`
  admits every link with at least half of the best support fraction at each end.
  `_distinct` applies the letter screen to the `_either` links. `_swap`
  exchanges their target words within exposure bands while preserving how often
  every source and target participates. Exchange two targets only if all four
  words differ and neither resulting edge is among the original or already
  generated links. Keep unexchangeable links unchanged. `flip` reverses the
  offered row with `gap_either`.
- `single` differs from Gap in removing **only each aligned occurrence**. Other
  occurrences of the same word in the row can now participate. Add `_compete` to
  `single` or `gap` to let literal agreements from the original training paths
  compete when selecting the highest fractions. Literal matches are always
  admitted during final evaluation.

## Can inferred correspondences uncover more positions?

1. After the one-to-one `edge` step, treat its partners as possible matching
   origins alongside literal ones. Keep every proposed link from this first
   pass. Permit at most one proposed partner per word, requiring a reciprocal
   best among unused endpoints as before.
2. In `unused` just exclude both sets of already used endpoints and choose
   additional links in the original matrix. In `divide` keep the training row
   pairs fixed but realign them using the new origins before counting. In
   `again` also recover the training rows again with these extra
   correspondences. This can admit new row pairs. `third` runs that last step
   once more. All passes require the same local edge condition and cannot
   replace an earlier assignment.

A different route uses an intermediate spelling z in a third **training**
edition. Try American Standard, Berean Standard and Darby separately. Require
both x → z and z → y to be learned, with x, y and z distinct. Use the `_either`
links of each rule. The Darby → BBE inventory is read in the reverse direction
for BBE → Darby. No third edition supplies words during the held-out
comparisons.

Add all such links (`_via`) or require two different intermediate editions
(`_twice`). For `_novel` admit an extra link only when **none** of the initial
BBE → YLT training row associations contained x and y on their respective sides.
`_other` uses the same frequency-banded exchanges on just the extra links,
disallowing collisions with direct links. For each x take equal numbers of
additional partners found through other editions (`_same_n`) or from the
remaining direct support fractions (`_direct`). Use the smaller number
available. Rank the indirect additions by number of supporting editions, the
direct additions by their fraction, with alphabetical ties. Direct means the
original training alignments here.

## Inside a word

Take two proposed Gap partners with at least the first three letters in common.
Align at the end of their longest common prefix. Keep each change of the
remaining two suffixes if seen with three or more different prefixes. Compare
this with the same number of suffix changes obtained simply by enumerating every
possible word pair sharing at least the first three letters in the training
vocabularies and taking the most frequent changes. Break any ties alphabetically
on the ordered pair of suffixes. Apply the same prefix test to the supplied
words during retrieval.

`ends_mass` and `raw_mass` respectively use these changes alongside literal
matches alone. `_more_mass` adds the changes to Gap. `_new_mass` adds them to
Gap only when at least one spelling is absent from **both** training
vocabularies. The result for any pair of passages is independent of the
remaining candidates.

## What if no book occurs on both sides?

For this stress test only, split the training books by count of retained
passages, assigning the largest remaining group to the smaller half and breaking
ties as in [book_halves.py](book_halves.py). Keep Samuel, Kings and Chronicles
together. Group Matthew, Mark and Luke together. Keep each numbered pair of
letters together. Call the two sets a and b. Use the same words and exposure
weights as the main study in the **final** comparison. Only the two training
lists used for discovering partners change.

`aa` uses the first set for both BBE and YLT. `ab` keeps the first set for BBE
but supplies the second set for YLT. `ba` and `bb` reverse these choices. This
keeps the same book assignment frequencies across the two types of comparison. A
different book can still have very similar words and passages.

- The smallest number of recovered training pairs across the four conditions is
  2,105 in development. Independently order each set of pairs by hashing the
  first text and take only that many **before** counting the new interval
  observations. Keep the same exposure denominators. Repeat with seeds 0, 1 and
  2 (`thin0` through `thin2`).
- For each Mass x in the first list retain the smaller available number of
  direct Gap links to second-edition words in the two alternative conditions (aa
  versus ab, bb versus ba). Keep the strongest by support fraction, then
  alphabetical order (`quota`).

On development, every same-book half improved on the literal choice and every
different-book half hurt, even at equal quotas and counts of recovered training
pairs. The comparison tests the importance of shared material in this corpus.
Book selection can also change vocabulary and style.

## Look up editorial addresses after issuing all comparisons

The [address audit](keys.py) counts how often training passage pairs in each
round actually have the same address. For each proposed link x → y, also look
for an address in the unseen books where BBE contains x but not y and YLT
contains y but not x. Count each distinct link and every such address
separately. Record how many links contain words available somewhere in their
respective held-out editions. Repeat on links where **no** training address had
both x on the BBE side and y on the YLT side, even allowing literal overlap.
Also test only the extra links through other editions. These are diagnostics of
a new co-occurrence. An editor can place two words in corresponding passages
without providing direct evidence that the two words express the same thing.
