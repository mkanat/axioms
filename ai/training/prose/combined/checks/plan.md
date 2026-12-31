# How much did we have to put together?

These checks of the [combined writer](../plan.md) use the positions and
Collections of [Similarity from Symbols](../../../../symbols.md). They were
designed before seeing the combined results. We already know from the
[overlap experiments](../../overlap/) and
[return experiments](../../returns/plan.md) that a complete phrase in the
supplied opening can be absent from training. A match on a later use of such a
phrase is interesting evidence for its Mobility. The claim that the phrase
itself is new demands both checks.

## Independent replay

Treat the decisions made by the component writers as given. Use their
[public interfaces](../../files.md), without including the combined writer's
implementation. Independently form a ballot at every cut. For each question
discard replies identical to the corresponding One on that question. Apply each
eligibility test to its own reply, including skipping a direct article reply
equal to the last six visible positions of this paragraph. Compare by the stated
order, protecting a leading End from the strong literal choice. Record the
result before examining the official output or looking ahead. Verify all six
positions of **both** answers on every request, including the parts after the
first Mass of a next-position answer.

After replay, compare One, strong, direct article with One, and combined. Use
all eligible cuts for each question. Include abstentions as misses. Check the
first position including End, all six real positions where available, and the
reply through any earlier End, distinguishing the trials with fewer than six
real positions left. Record paired changes on the same requests, support in
distinct articles and how much the largest article effects contribute. Where
several eligible interventions offer different answers, compare the winner to
the first such disagreement among lower priorities. Count the cases blocked by
preserving End separately. These are conditional comparisons on disagreements,
with no random assignment of alternatives.

## How much was present?

Consider an opening ending at `p`. For the actual position `p+j` look back to
see how many consecutive Masses ending there were available together in each of
three sources.

- **T** uses one uninterrupted passage in any training paragraph.
- **E** uses one passage within a completed earlier paragraph of this article.
- **P** uses one passage in the current paragraph ending **at or before p**. A
  span partly inside the withheld text does not qualify. Earlier positions
  within the six we are checking are still withheld.

No match crosses a paragraph boundary. The longest suffix of a known passage in
T is the width of the one-site literal alignment at that future position. Use
those widths in evaluation only. Independently compare all six-position results
with the [forward search](../../overlap/plan.md), singletons with vocabulary
membership and every claimed new exact answer with direct membership searches.
Find E and P by comparing against earlier positions of the same Mass and
extending left, retaining separate maxima at each possible cut. We need only
distinguish 32 or more preceding positions as a group.

With `j` equal to 1 or 6, a width of at least `j` means the answer appeared as a
whole. A greater width means it also followed some of the same opening. Check
all seven nonempty combinations of T, E and P separately from absence in all
three. At +1 also check the pair consisting of the last visible Mass and the
next one. A **new link** below means the ordered adjacent pair is absent from
all three. Check reversed order independently.

For a six absent from all sources, measure the longest contiguous piece present,
the largest number of early positions also observed after the last visible Mass,
how many adjacent pairs are new, and the fewest previously available pieces
sufficient to cover the six in order. These are lower bounds on necessary
assembly. Seeing a piece somewhere does not identify a writer's actual causes.
Include an impossibility category when even an individual Mass was unavailable.
Check the same questions on the actual six-position opportunities, on exact
recoveries, and on new written sixes, including errors. The distinction lets us
ask both what fraction of available new targets we hit and what fraction of our
new proposals succeeded.

Retain source, clear paragraph, article coverage, distinct wording and
nonoverlapping successful sixes. For the latter, take the first qualifying hit
in each paragraph and resume at the first nonoverlapping interval. This
describes concentration of successes. It is not a new trial selected before
seeing the outcome. Where a word was absent from training, distinguish its
presence in the prompt from a successful construction of a new spelling. Count
all punctuation as Masses in the main comparisons. Separately check sequences
entirely of alphabetic tokens.

A match here means that a published continuation occupied the predicted
positions. The paper's distinction between placement and Meaning is important. A
fresh sequence can repeat an old claim or template, and two reasonable sequences
need not agree word for word.
