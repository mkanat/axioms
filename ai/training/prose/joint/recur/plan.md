# Can an inferred placement survive its own continuation?

A wording change is also a change of position evidence. The paper distinguishes
[the place observed from the place available](../../../../symbols.md#position-vs-mobility).
Here a Mass which the writer itself carried from an earlier position can become
part of the next alignment. This is a test of repeatedly **using** a recorded
observation, with the evidence in training fixed.

## Prompts

1. Take every independent prose opening whose request number i has high ten bits
   zero in `(i × 11400714819323198485) mod 2^64`. This gives a broad sample of
   about one in 1,024 openings before looking at any answer. Use the high six
   bits instead in the small rehearsal.
2. Separately take the **first** confirmed
   [transfer at six positions](../exchange/plan.md) on each article.
3. Do the same for the first confirmed transfer of the **next Mass**.

Keep the three groups separate even if a prompt belongs to more than one. Choose
the first transfer before learning whether the author had six real positions
left. These last two groups have much more support for repetition than an
arbitrary paragraph. Multiple cuts on one article can overlap.

## Four ways of reading each source

Use just the visible words of the current paragraph. At a prompt, compare
[One](../../literal/plan.md), [one differing position](../gap/plan.md) and
[that same position allowed to return](../exchange/plan.md). They have the
following direct choices.

| Source   | Whole                                  | Column                                                                 |
| -------- | -------------------------------------- | ---------------------------------------------------------------------- |
| One      | Most common six or through earlier End | Repeated column votes among surviving original rows                    |
| Gap      | Main, else One whole                   | Firm, else One column                                                  |
| Transfer | Confirmed marked whole, else Gap whole | Confirmed marked column with a mark on the first Mass, else Gap column |

First retain each reply exactly as chosen. Then, for **each** of these six
rules, take only the first proposed Mass, append it to the visible prompt and
repeat from scratch. Keep going to six positions, silence or End. Every earlier
decision stays fixed. The new opening can admit a wider alignment, lose all
evidence for the old placement or prompt a different choice of training site.
For example, a confirmed return at the third position makes that position a
genuine question after generating the first two. A continuation in training
could keep giving itself the strongest evidence.

Use no earlier article material, hidden answer, spelling rules or approval
signals. There are no choices of an ending condition supplied by the author. For
a subsequent silence keep earlier Masses and record no reply at and after that
point. The literal catalog only supplies counts and ordered positions already
available in the corpus.

## Checks

Verify the original votes and primary assignments against their saved
counterparts on every selected opening before assessing accuracy. Preserve those
replies in a separate file, including each method's proposed words when they
differ from the author. Use the same first Mass for the direct and repeated
versions of each rule.

- Compare exact agreement at one, two, three and six real positions, with
  immediate End also counted on the first question. Independently compare all
  six or through earlier End on every opening.
- Count gains and losses and numbers of articles with net gains and losses.
  Compare repeated against direct decisions within each rule and compare each
  step from One to Gap to Transfer under the same reading. Preserve examples of
  losses as well as wins.
- For a confirmed transfer in the original whole vote, locate the first proposed
  return. Count whether the same Mass still appears there in the successively
  realigned whole replies, and how often the writer still found a confirmed
  placement at that position. Break out returns after at least one generated
  word. Check what happens when the preceding words remain fixed.
- Distinguish exact agreement with the author from a reply being plausible.
  Count independent new sixes, immediate repetitions and effects of removing
  paragraphs with whole or 32-position overlap. Six new words as a group can
  still each come from well-attested observations.

This plan follows the small practice run of the direct transfer, before any full
development results for the one-difference or transfer writer. No rule is
selected for the live joint writer from these comparisons.
