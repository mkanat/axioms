# Decisions for the held-out comparisons

The [initial plan](plan.md), [first new-name reading](panel.md),
[occupied-position follow-up](occupied/plan.md) and
[four-choice experiment](slots/plan.md) record the order of decisions. This
supplement records choices after the initial development comparisons. The
[method details](methods.md) and [commands](reproduce.md) specify the apertures,
votes and counting. The shared source is the
[paired English collection](../../corpus/descriptions/files.md).

## Primary question

The main comparison is exact recovery of the **next six real Masses** at the
eight-position cut. Use the whole-answer ballot. Compare `reciprocal` to both
`plain` and `aligned`. The first comparison measures the combined value of the
short row and the new use of positions. Only the second can isolate an effect of
exchanging intervals and changing the alignment. Distinguish that effect further
with `forward`, `fixed_reciprocal` and `confirmed`.

On development there were 61,395 requests and 58,724 with six author positions.
The unrestricted opening ballot recovered 5,160. The first description witness
gave 2,314 and the description-only election 4,207. With both rows aligned the
result was 8,967. Moving the interval after positioning gave 9,327. Moving it
before positioning gave 9,403. Compared with both rows aligned this last rule
gained 486 and lost 50. Its advantage over the later change was 119 gains to 43
losses. That is why the two controls must remain visible. A gain against the
opening by itself could arise largely from choosing a different source.

Keep all three fixed cuts, the additional position and End checks, wrong
description comparisons and masking tests. Keep the most frequent next Mass
among the comparison ballots. Treat column votes, ways of resolving disagreement
and the entire set of subgroups as secondary comparisons. Include every eligible
article once at each cut, including an abstention. Also check the first opening
per distinct D, the 1,000-article screen, the long-overlap screen and exact
recoveries with no earlier six-position occurrence. Use both prior sources for
claims about a new combination and exclude answers already present in either
supplied row. Count outcomes before and after excluding unusually common
descriptions. Avoid treating related articles as independent random trials.

The initial zero-cut development comparison selected pages with both rows.
Before release, we changed the [input projection](project.py) to issue requests
for all available descriptions without opening the paragraph file. This includes
16 additional development requests that cannot be scored. At that cut the greedy
pairing for the wrong-description control now operates on all requests. Count
the swapped comparison only when both source paragraphs exist. The positive cuts
still require the actual two or eight visible positions.

After development of the exchange rules, add a descriptive check of
[agreement among finalists](methods.md). Keep support for the **whole** answer
distinct from evidence for a different old occupant at the same position. This
breakdown changes no writing decisions.

## Longer writing and reverse evidence

Use the broad and movement samples and both 36-position rules described in
[the methods](methods.md). Report changes against following the same source, the
frequency of using more than one source, explicit stopping, repeated windows and
digit-only additions with no author match. The first question is what happens on
unselected openings. The movement sample is an opportunity to inspect a specific
mechanism. Its results will depend on which claims the writer attempts.

Use the [third panel](passages/plan.md) for a separate question about
unsupported but plausible claims in the longer prose. Include the original
author's passage to show what even exact word recovery can require beyond the
supplied information.

Give the reverse writer only the proposed prose. Include `linked_positions` and
`linked_positions_raw`, the [broader search](../write/breadth/plan.md) developed
independently in the other direction, alongside `shared` and `repeated`. The
latter two compare using one initial alignment pool. The broader return checks
whether an improved reverse writer changes the result. Separate a recovered
description that appears literally in the proposed paragraph. Also count whether
the reported first reverse donor is among the contributing forward articles.
Lack of a shared first donor cannot rule out other shared evidence. Compare
proposed and original descriptions exactly through End. When choosing between
prose continuations the decisive measure is agreement with the **withheld
prose**, even when a proposal recovered D exactly. Retain the controls that use
a literal copy or count matching positions from Start and End.

## Initial statements

Use the width and modal restrictions and `both` for the primary statement
comparison after the [development selection](panel.md). Compare against the most
frequent connector, the suffix decision and the return to earlier positions.
Report paragraph matches and initial statements separately. Check the preceding
position in all placements and in the title screen. Report results on both all
articles and equal weighting per initial spelling for the five omitted groups.

In the first omitted group in development, 1,060 of 2,888 placements began with
the same word, `species`. This prompted the five-group test covering every
spelling. With both widths restricted the five omissions together left 9,912
placements. The initial strings of one through four letters gave 7,951 correct,
one initial letter gave 7,984, starting at the second letter gave 7,797 and
reading from the far end gave 5,359. Across the 1,621 initial spellings the
corresponding averages were 63.42%, 63.13%, 61.44% and 53.70%. We will retain
all four comparisons. Fitting more written positions need not help at the
article level.

Preserve both blind panels, including their failures, as separate experiments.
After grading, check the novelty of accepted displays with the name and one
learned final Mass removed. The [last planned comparison](slots/plan.md) tests
which of four alternatives might belong immediately after two visible positions.
Its main crossed rule uses the connector group favored by prose alignments and
the pair favored by internal Collections in D. Report results by actual choice,
on all applicable article positions, in a one-position intervention on
unrestricted continuations and on
[the two independently authored sets](slots/question.sha256). The authors of
these last two sets were given the six admissible words. The unambiguous targets
and deliberate ambiguities have different interpretations. Keep them separate.
Do not use the new targets for choosing among rules.
