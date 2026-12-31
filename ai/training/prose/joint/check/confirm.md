# Can the set of positions confirm a single aligned occurrence?

[Screening the sample](agreement.md) motivated this comparison. Among 4,096
development changes from One, the ordinary joint choice got 738 right. Requiring
a second vote from the **set of positions** (cells) yielded 892, ahead of 868
for the nearest and 860 for the end pair. We picked cells after examining these
sample results. We specified the full corroboration comparison before computing
it or inspecting any test outcomes. The original development reports had already
scored the separate raw ballots on larger sets of cuts.

## The decision

Use the [primary writer](../plan.md). At each change it has an actual
observation where X and the other matching visible positions in the winning
Collection all occurred at the right distances from Y. Elsewhere keep One. Ask
whether the choice of Y is also supported by the
[paper's sets of positions](../../../../symbols.md#2-similarity-by-set-of-positions).

For each possible next Mass Y, take all observations with X at −d and Y at zero,
staying in the same training paragraph. Consider the final eight visible
positions, excluding X at −d itself. Form the set of other distances where the
visible Mass has matched **in any such observation**. Count each distance only
once, even when many observations agree. Choose the Y with most distinct
distances, then most observations contributing at least one distance, then
earliest contributing training address. This is the recorded cells ballot. The
two votes share evidence. Requiring them to agree is a test of combining two
ways of using the same rows.

Keep the primary change **only when the next Mass is the same**. Its address may
differ. Otherwise retain One. Use the same procedure with each of the ten
previously filed choices, holding the primary proposal fixed throughout.

| Ballot     | Second choice                                                           |
| ---------- | ----------------------------------------------------------------------- |
| anchor     | Most frequent Y at d after X.                                           |
| end_pair   | Also require the last visible Mass at −1.                               |
| cells      | Most distinct agreeing distances for Y as above.                        |
| counts     | Most agreements summed over observations, including repeated distances. |
| together   | Count the rows with the greatest K.                                     |
| nearest    | Count the rows with the greatest F.                                     |
| present    | Require F ≥ 1 before finding the greatest K.                            |
| continuous | Prefer F, then K.                                                       |
| priority   | Prefer K, then F. This repeats the primary vote.                        |
| reversed   | The same ordering after reversing the free visible positions.           |

For a tie, use the earliest contributing occurrence. End is a real answer.
Silence cannot confirm a different word. Count exact +1 only. Store accepted
primary replies in the [compact format](../../files.md), retaining the primary's
later positions through six or earlier End.

## Samples and measurements

At every primary change compare all ten decisions against One and against
requiring cells. Count original and retained choices, paired exact gains and
losses, and article directions. Also use the first change per evaluation
article. These firsts are selected from the original primary changes, including
those later withheld. Outside these changes every corroboration rule keeps One,
so both totals on the full corpus and the conditional counts are available.

Keep the original sample and its complement separate. Also exclude **all**
articles represented in the sample from a distinct evaluation, including their
unsampled changes. The 3,880 sampled development articles played a role in
choosing this test. Even development articles outside this set have contributed
to aggregate observations in previous experiments. The complete test partition
is the prospective comparison. Compare the sampled outcomes and choices with the
[saved sample calculations](agreement.py).

For cells report cases where its raw selection is the primary choice, One or a
third word. Among agreements, separate identical from distinct chosen addresses.
Check whether the union of positions contains more distances than the primary
observation, and whether additional observations support it. A second vote may
repeat the first observation. Repeat the equal-size withholding comparison from
[stability](stability.md) using the original ballot evidence, also conditioning
on One's first-column tie and single vote.

## Which alignments are unsupported?

Include alphabetic author Masses, paragraphs passing the
[shared overlap screen](../../files.md) and separately unattested last-five plus
next combinations for the author and proposal. Distinguish the following with
the recorded votes and independent continuous-match checks.

- X never precedes the entire W ending at d if the nearest vote's maximal F is
  less than W. Also count the other two cases from
  [the smaller vote comparison](agreement.md).
- A proposed non-End Y never followed the entire W ending if its independently
  observed ending after appending Y has width at most W. This lookup is
  independent of X.
- A full placement of X at −d, the W ending and Y at zero is confirmed if the
  winning primary row has F = W. It is also confirmed if F = W is possible and
  either nearest or continuous chooses Y. It is absent if either of the previous
  two absence checks applies. At F = W, the nearest and continuous winners can
  identify every distinct candidate when their union has the recorded number of
  alternatives. In that case absence of Y is conclusive as well. Report any
  remaining uncertainty separately. These proofs do not require retrieving
  further training rows.

All checks select cases by already recorded ballots or by post-writing
measurements. They do not use author words to choose alternatives. No rule in
this follow-up changes the declared primary writer or the original choice of the
live writer.
