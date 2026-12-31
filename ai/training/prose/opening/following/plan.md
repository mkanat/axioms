# Can we keep writing after a proposed return?

This separate experiment follows the [frozen transport](../freeze.md) and its
development results. In development, the proposed X often lands at the intended
offset, and shifting a donor's following words can look useful in a six-position
window. How much does the position of a **Collection's right edge** matter once
it is the origin? Can another pass use the writer's own words? We specify the
following extension before generating or scoring it. The source of the ideas is
[Similarity from Symbols](../../../../symbols.md) on signed positions, aligning
Collections and changing the origin.

## What the writer has already supplied

Use only the original training frequency limit. Each opening vote that wins with
a return marker commits to supplying the initial X at offset h. Take the
**first** such proposal per predicted paragraph position and width, including
proposals where only part of X fits within six. The first proposal is chosen
before checking whether any reference words or even an earlier End remain. No
request can consult any other request's reference.

For a given training supporter, its opening Y occupies the role to be filled by
X. Every supporter of the winning vote agrees on h and the visible positions of
X in that vote. Use the earliest supporter for single-witness comparisons. The
original six-position vote is unchanged. Write all of X even if the earlier vote
ended partway through X.

- In the **primary view**, start the next decision after all six originally
  proposed positions, or after finishing X if that takes more than six. Call
  this generated length `g = max(6, h + width(X))`. Stop if the writer has
  already supplied an End and record those terminal cases separately.
- In the **edge view**, keep only the generated positions through the end of X.
  Here `g = h + width(X)`. Earlier voters can already agree on up to `6 − g` of
  the following positions because of how we selected them. This is a descriptive
  comparison. Report cases with no overlap separately. At `g ≥ 6` the two views
  must coincide.

In either view the new request has the **original prompt and a generated
block**. The writer can read only those positions, the original decision, and
the training observations. Give it no author-supplied words beyond the original
cut. Even an erroneous first block is kept.

## Six further positions

Write up to six **additional** positions or an earlier End. Let
`d = g − h − width(X)` count the generated positions after X.

1. **Fixed offset.** Continue from position g relative to the original cut of
   the earliest winning training supporter. If this falls at or beyond a
   training paragraph's End, supply End.
2. **Moving edge.** In that same training paragraph continue d positions past
   its returning Y. Both single-witness methods have exactly the same first
   block. Only the point where they resume reading differs. They must coincide
   if X and Y have equal width.
3. **New vote.** Collect every original supporter of the winning reply
   **before** spelling out the markers. Resume past each one's returning Y as
   above. Count exact whole replies. A tie goes to the earliest training
   supporter. Also run this comparison at the original fixed offsets.
4. **Restart One.** Present the original opening and generated block as a single
   visible prefix. Use the longest ending observed in training and the most
   frequent whole reply there. Without an observation, abstain. Also restrict
   the visible prefix to the returning X and its d following positions, removing
   all earlier evidence.
5. **Restart the opening comparison.** Reconsider the whole generated prefix,
   using the original opening writer and switch, with the new literal reply as
   its fallback. The original witness plays no privileged role in either
   restarted writer.
6. **Use Y in the second pass.** Change the internal prompt to the literal
   restart by replacing just the newly generated X with the earliest supporter's
   Y. Use this to obtain the next reply. The words actually supplied to the
   reader still include X. This checks the value of maintaining the donor
   spelling for alignment, including when X is entirely new.

## What counts as success?

The **primary outcome** is exact agreement on the whole generated block **and**
the following six positions, over nonterminal decisions for which at least
`g + 6` real positions remain. Report the paired contrast of the moving edge and
fixed offset where the single supporter must change width. Compare the new vote
and restarting One on all eligible events. Include page totals and the first
proposal per article chosen without knowing the outcome. Check full answers that
did not occur as a sequence anywhere in training, using the literal width at the
last true position only at scoring time. Also check paragraphs without a shared
32-position run or a complete training copy.

For interpretation count a correct block by itself, an additional first position
including End, and agreement through an earlier End or another six. If the
author stopped inside a proposed block the chain is wrong. A separate count of
the six later positions **ignoring errors in the generated block** measures
agreement at that location. It does not count as exact generation. Show
identical X and Y, changed spellings of unchanged width, shorter and longer X
separately. Distinguish new spellings, ties and multiple supporters. Report edge
results separately from the primary view and never pool two views as different
observations.

On correct generated prefixes, after writing, verify every restarted literal and
opening answer against the corresponding independent all-prefix ledger. Use
small constructed witnesses to test width changes, early End, diverging
continuations, reassessment of a generated block and invariance under changing
the withheld source words.
