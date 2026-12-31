# Continue from a generated Collection

The [opening comparison](../README.md) asks whether a repeated phrase will
appear within the next six positions. Here the writer **continues for another
six positions from its own output**. In
[one example](examples.md#returning-to-the-origin-twice) it supplies
`as riachuelo , is a brazilian`, then uses that new text to place `riachuelo`
once more. The [paper](../../../../symbols.md) suggests reconsidering positions
relative to different origins. How much can the writer keep by measuring from
the **end of the returning Collection**?

## What carries forward

Whenever the winning proposal uses a marker for the opening X at offset h, keep
the first such proposal for each target position and width. Include partial
returns and supply all of X even when it extends past six positions. In the
**primary view**, keep every position the original writer already supplied,
including any words after X and an earlier End. The generated block then has
length `g = max(6, h + width(X))` unless it stops. We count these stops
separately. All methods share the same first block. Only the second decision
differs.

- For the first winning training supporter, which returned **its own** opening
  Y, resume at the same fixed offset g from its original training cut. Or resume
  the same number of positions **past Y** as we have already supplied past X.
  The difference is the displacement `width(Y) − width(X)` in that training
  paragraph. At equal widths both methods must give the same continuation.
- Count a **new vote** among all supporters of the winning reply. Resume each
  one at the fixed offset or aligned with the right edge of its own Y. Vote on
  the whole next six positions, ending sooner at End and breaking ties by
  earliest supporter.
- **Restart** the literal [One](../../literal/plan.md) on the generated prefix.
  Also try starting that lookup with only X and any subsequent words, or putting
  the earliest supporter's Y in place of the generated X internally for this
  lookup. Finally, restart the **original opening rule**, including its usual
  comparison with One. This last pass receives no information about which
  training paragraphs supported the first one.

The [plan](plan.md) followed the opening results on development and preceded
these comparisons. Only at scoring time can we see the author's continuation. We
count a chain correct only when **both** the generated block **and** the next
six positions match. Thus a correct chain has between 12 and 16 ordinary
positions. There is no request for a hint or a correction along the way.

## Development

The 33,898 first proposed returns come from 17,507 articles. Of these proposals,
694 include End, of which 48 are correct through End. This leaves 33,204
decisions for continuing. Their generated prefix is exactly right 1,430 times.
In each of those cases the two restarted decisions also match the independently
computed all-prefix decisions at the corresponding new cut.

The author has at least g + 6 positions available in 28,311 cases, with a
correct initial block in 1,236. An absent reply counts as a miss. For comparison
we count the prefix followed by **one** additional position including End, or
through the next End or six. These two measures use all 33,204 nonterminal
decisions. The final column removes the requirement that the first block be
correct, giving a check on accidental agreement at the later position.

| How to write the next six               | Block and one more | Exact chain | Block then through End or six | Last six alone |
| --------------------------------------- | -----------------: | ----------: | ----------------------------: | -------------: |
| First supporter at fixed offset         |                918 |         344 |                           430 |            493 |
| First supporter past Y                  |              1,139 |     **403** |                           504 |            528 |
| New vote at fixed offset                |                938 |         378 |                           474 |            546 |
| New vote past Y                         |              1,144 |     **433** |                           542 |            573 |
| Restart One                             |                617 |         245 |                           295 |            294 |
| Restart One with only X and later words |                433 |         133 |                           178 |            169 |
| Restart One using Y internally          |              1,139 |         404 |                           507 |            529 |
| Restart the original opening rule       |                651 |         274 |                           323 |            337 |

### The same supporter with a different origin

When the first Y and X change width, 14,639 cases have enough room for both
blocks. The first block is right on just 247 of them. **Moving the origin gets
59 chains right. Leaving it fixed gets zero.** The gain occurs across 56
articles. This comparison holds both the supporting paragraph and the generated
prefix fixed.

- For longer X the aligned supporter gets 38 chains of 12,643. For shorter X it
  gets 21 of 1,996.
- Even when both versions supply six ordinary positions, 57 gains and no losses
  remain on 13,253 cases. Limiting to paragraphs without a complete copy or a
  shared run of 32 leaves 44 gains and no losses on 14,199 cases.
- If we keep the **first proposal per recipient article** before checking for a
  generated End or sufficient length, the gain is 41 with no losses on 14,873
  opportunities across all widths.
- Across the 13,328 cases where Y and X differ in spelling at equal width, both
  methods give 189 correct chains. They also agree on 155 out of 344 when X and
  Y are identical. These identities are checked for every reply, including the
  errors.

### A new vote or a fresh lookup?

The aligned new vote gains **229** and loses **41** against restarting One. In
210 articles the vote does better, in 38 worse. Comparing only the first
proposal per article gives 143 gains and 25 losses. Against the first aligned
supporter the new vote gains 40 and loses 10. It changes just 1,404
continuations. On the 9,493 eligible events with more than one supporter the
vote gets 256 chains right and the first aligned supporter gets 226.

| Subset                                  | Available | Correct first block | Aligned vote | Restart One | Restart opening |
| --------------------------------------- | --------: | ------------------: | -----------: | ----------: | --------------: |
| First paragraphs                        |     8,728 |                 882 |          245 |          99 |             127 |
| Later paragraphs                        |    19,583 |                 354 |          188 |         146 |             147 |
| No whole paragraph or 32-position match |    27,178 |                 915 |          233 |          86 |             107 |
| Entire chain absent in training         |    27,131 |               1,023 |      **257** |          43 |              72 |
| X includes a previously unseen spelling |       618 |                  64 |            2 |           0 |               0 |
| X continues past six positions          |     4,522 |                 179 |           85 |          31 |              31 |
| First vote was tied                     |    13,916 |                  69 |           14 |          10 |              10 |

The absent-chain check covers all g + 6 positions to be generated. A new
sequence can copy an opening from the visible prompt and almost everything else
from one training paragraph. The right-edge comparison isolates what happens to
the positions **after** the copy. A restarted literal lookup that keeps the
donor spelling internally also does well. The new vote gains 40 chains and loses
11 against it.

### Can the second application place X again?

The restarted opening rule gains 29 chains and loses none against restarting
One. [An additional audit](again.md), prompted by this comparison and a
[successful example](examples.md), splits those gains by what the second vote
did.

- Fifteen gains come from switching to a longer match with no return marker.
- Fourteen gains, over 12 articles, come from returning the **same X** in the
  second block. All 14 chains were absent from training. In 212 cases the
  renewed proposal was for the original width of X and fit completely in the
  next six. The first block was right in 31 of these.
- Given those 31 correct first blocks, **16** repeated X at the proposed offset,
  **9** at the offset from the first block, **4** immediately and **1** at the
  next possible offset after the proposed one, wrapping to zero when necessary.
  Using the same offset but taking X from one position later in the prompt gives
  zero.
- In 157 of the 212 cases, X appeared exactly twice in the prefix supplied to
  the second decision. Of these the rule got seven complete chains right, each
  on a different article. The remaining events could already have more
  repetitions.

The small number of gains puts a limit on this conclusion. Reusing a generated
position can work, including for a second generated return. Across all events
restarting the opening rule loses 217 chains while gaining 58 against simply
continuing the aligned vote.

An [additional comparison](carry/) asks whether the **original supporters**
already contain the positions needed to return X again. Using just those
supporters recovers all 14 exact restarted returns, placing X at the same offset
in each. The 14 successes therefore do not establish that making a fresh search
on the generated text was necessary.

### A separate view from the end of X

We can instead begin the new decision immediately after X even when the original
vote already agreed on a few more words. This includes 29,583 events with room
for both blocks. The first supporter at a fixed offset gets 433 correct versus
513 past Y. The aligned new vote gets 539 compared with 267 from restarting One.
These are shorter chains and the continuation can already have been partly
determined by the choice of supporters. Where there is **no overlap**, both
views coincide by construction. That subset gives the aligned vote 225 correct
chains against 87 for One over 10,533 cases. We never combine the two views as
additional observations.

## Check the results

- [Can the same voters place X a second time?](carry/) includes a live
  comparison on your own prefix
- [Examples and supporting revisions](examples.md),
  [instructions and record fields](reproduce.md)
- [Design checksum](design.sha256), [development freeze](freeze.sha256),
  [second vote audit](again_dev.sha256)
- [Primary scores](results/dev.beyond.scores),
  [paired comparisons](results/dev.beyond.pairs),
  [restart verification](results/dev.beyond.check)
- [Shorter view](results/dev.edge.scores),
  [paired comparisons](results/dev.edge.pairs),
  [verification](results/dev.edge.check)
- [Second switches](results/dev.again.chains),
  [second positions](results/dev.again.positions)
