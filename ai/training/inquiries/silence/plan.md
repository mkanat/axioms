# When is a question unsupported?

Start with [Position vs Mobility](../../../symbols.md#position-vs-mobility),
[Direction](../../../symbols.md#direction) and
[Combining the Matrices](../../../symbols.md#4-combining-the-matrices). A
question may use words from its passage in the wrong positions. Conversely,
words missing entirely from the passage can be quite natural in a question about
it. Can we use observed positions in the questions that **do** have answers to
tell the difference?

## Two rows, several origins

Use the [common supplied examples](../schema.md). Keep the passage P and
question Q of every answerable training example. Discard even the answer words
for this experiment. Count each **distinct folded training passage** once for
each observation regardless of how many questions use that passage. A position
is a token including punctuation. Fold case independently at each position.

Take a token x at i in Q. For each distance d of one, two or three, align the
two rows on the word d places to its left. Every such occurrence in P proposes
the position d places to its right for x. Require a real passage position there.
Repeat with the right neighbors, reversing the signs. Define

- L as the union of the sites from the left origins.
- R as the union from the right origins.
- C as their intersection.

For example, using the one-position origins only

```text
Who sent the yellow flag today ?
Ada sent the orange flag today . A yellow light remained on .
          -1    0    +1
```

In P, the position from `the` is also the position from `flag`. It contains
`orange`. The Mass `yellow` occurs elsewhere. Its position agrees with neither
of these origins at these particular occurrences. A competing occurrence
agreeing with both would reverse the finding for this x.

For each x record its number of passages with a question containing x and the
number of these passages also containing x. Call x **retained** if there are at
least two such question passages and the second count is strictly more than half
the first. This is a proposed operational use of the paper. There are no
preselected question words or grammatical categories.

**Primary rule (`conflict`).** Stay silent if a retained x has a nonempty C but
no x in C. One conflict suffices. Otherwise pass the proposed answer unchanged.
A repeated x gives separate questions about separate occurrences. An empty C
provides no contrary evidence. A pass says only that this test found no reason
to decline.

## Which observation matters?

Keep the following alternatives even if the primary comparison loses. All use
the same letters and observations. Each applies its own check to the original
question, without consulting the other decisions.

1. Ignore order. `missing` declines if a retained x occurs nowhere in P. `bag`
   further requires some left and right origin within three positions to occur
   somewhere in P at distinct positions. `somewhere` requires C itself before
   declining on missing x. `elsewhere` keeps only conflicts for which x occurs
   somewhere in P. `independent` requires some x in L and some x in R, possibly
   at different occurrences, when C is nonempty. `either` requires x on just one
   side in this last check.
2. Change the placement. `adjacent` requires only the two immediate origins.
   `without_one` keeps distances two and three. `mirror` reverses every sign.
   `unsigned` accepts either sign independently at the same distance, requiring
   two distinct passage origins. `previous` and `following` use the exact C, but
   look for x one place to either side of each proposed site. Every k in C is
   strictly internal to P. Compare these misplaced tests directly at shared
   opportunities. They can be much more restrictive.
3. Change the training evidence. `any` checks every question word, `unseen` only
   those absent from all training questions, `always` only retained words that
   always reappeared, `common` any word in at least two question passages.
   `rotated` uses retention of the next spelling in lexical order within each
   exact count of question passages. Singletons stay fixed. `local` uses the
   same two-passage majority rule conditional on nonempty C and asks whether
   **an x appeared in C**. Count each passage once for eligibility and once for
   any such success.
4. Try a proposed correspondence. `exchange` forgives a conflict if a y in C
   occupied that place for x in at least two other training passages using C
   there. `mutual` additionally requires x in C for y in at least two training
   passages. These are possible agreements of use. Opposites and words used for
   different reasons can give the same observations. `joint` declines on either
   a missing retained x or a conflict.
5. Keep two fixed extremes. `all` permits every reply and `none` every
   abstention. No gate supplies words when the original writer stayed silent.

The choice of three, minimum support, majority, aggregation, variants and
decision to decline are experimental. No unsupported examples, proportions of
unsupported questions, alternative answers or passage labels enter them.

## Comparisons before opening labels

First issue every permission and its visible counts from one prompt at a time.
Independently seal ordinary answers. Apply these decisions to the same answers
by [positions](../positions/), [movement](../move/) and
[other wordings](../lexicon/) as available. Primary writer is `positions` with
`combined`. Verify the prompts agree before joining by ordered row. Count
abstentions, exact replies, wrong attempts, missed answers, denials on
unsupported questions, gains and losses of exact outcomes on the same questions
and how many of the competing proposals were already empty. Keep aggregate exact
results through End on the common denominator. A wrong attempt on a supported
question changed to silence is still a miss. A silent writer's exact outcomes
can consist entirely of unsupported questions. Include the proportion answered
and the results on supported questions alone. Score only after sealing each
output.

The primary test of discrimination is **within the same passage**. For each
supported Q and each unsupported Q about it with the **same number of positions
whose words occur nowhere in P** and **same number of those positions with
retained words**, count when the supported question alone passes and when the
unsupported question alone passes. Also count both and neither, signs by passage
and by article, and first such pair per passage. No pair supplies information to
the writer. Include all pairs without the matching rules, with matching lengths,
with the same first word, and where all retained words are present. Compare
retention frequency, word presence and shift controls on these same pairs.
Within these panels the ordinary `missing` rule necessarily ties if the retained
absent counts match. This helps isolate behavior that can change while those
counts stay fixed. Few articles, few eligible pairs, or many tied decisions
weaken the comparison.

Also check ties using **the same number of refusals**. Within each passage
consider the actual nonempty replies. Compare how many unsupported attempts each
rule rejects and how many correct answers it loses to the expected numbers if
the identical refusal count was distributed uniformly there. Repeat within
matched counts of missing question positions. Report actual and expected counts
with the number of replaceable decisions. This control uses outcomes only for
measurement. Repeated templates and differences in construction of the two kinds
of question can persist. Demonstrate detections and misses on controlled swaps
of word order and give attributable cases with the eligible positions available
for replay.

This plan is written before computing the first development permissions or
consulting their labels. The shared practice examples are the only training
input. Keep changes suggested by development separately identified, with the
tests and their instructions fixed before any subsequent release.
