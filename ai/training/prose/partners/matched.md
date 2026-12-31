# Does the identity of the origin matter?

This control follows the main development comparisons and precedes measuring the
following exchange on development or test. The observations in
[Similarity from Symbols](../../../symbols.md#alignment-by-mobility) suggest
that knowing the positions of a **particular** origin can help select
substitutes. On development, the number of admitted donors and the relative
amount of text available for the candidate spellings both appeared important.
Would observations of another Mass with the same amount of evidence do as well?

## Change the evidence and hold the opening fixed

Take [the main population](plan.md#openings), with an unobserved final pair
`u x`. Look up other alphabetic training spellings `x′` with the same number of
training occurrences as `x`. Require the same number of sampled observations in
each half, including when the sample reaches its cap of 32. Also require `u x′`
absent in the entire training partition. This means that dropping all
observations after `u` changes neither sample. The alternative is automatically
different from every candidate `y` after `P`.

For reproducibility take training IDs in increasing order within the group. Use
a deterministic offset and a stride coprime to the group size, both derived from
the ID of `x`. Search at most 64 distinct entries, skipping `x` itself and
failures of the predecessor check. Take the first valid alternative as the
principal comparison. Report the next two independently as checks on that
choice, each on its own support. These are repeated checks on overlapping cuts.

The opening still ends in `x`. Keep all earlier observations `P y f …`, the
eligibility of `y`, and the literal evidence for immediate followers of `x`.
Change only the observed positions used to test `x`–`y` agreement. Use the same
[two-sided, repeated and hidden comparisons](ballots.md) for `x` and `x′`. Vote
by column from the qualifying donors. Either arm may lack a witness. Then fall
back to the identical pool on both sides. Also measure the change in the
[agreement writer](agreement.md) when its second stage uses observations of
`x′`.

For a stringent test, restrict the entire donor pool, including the fallback, to
alphabetic proposals `f` with **neither** `x f` **nor** `x′ f` observed
anywhere. This removes immediate training support on either side. The comparison
is about choosing among proposals under that restriction. A correct first
position on this comparison does not say how often a writer should prefer a new
follower to a familiar one.

## What to measure

Compare exact first positions on every cut where the common fallback can answer.
Retain both cases where only one side finds a match and cases where both do.
Also check answers when both sides admit an equal positive number of donors, and
compare each against the same fallback. Count article directions, alphabetic
first positions, six real positions, and paragraphs free of the complete or
32-position overlap. Report the number of matched openings and distinct final
spellings. The question concerns the external positions of the particular
spelling. A gain would still leave open how much depends on broader subject,
spelling or other differences. The exchange changes all of these together.
