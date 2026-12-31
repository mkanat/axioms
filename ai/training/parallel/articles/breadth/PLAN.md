# How often do earlier paragraphs help at a fixed cut?

This study keeps **every paragraph with at least ten tokens** in its
denominator. Each supplies exactly one opening, at the tenth position. Some are
the first paragraph of an article. Some end exactly at that position. Both kinds
count.

The [main study](../PLAN.md) deliberately selects cuts where a Mass from an
earlier opening recurs in that earlier continuation. Here we ask what difference
that rule and several less selective rules would make to an existing direct
continuation system. The fixed cut was chosen before collecting development
counts. The plan is fixed after observing development coverage and before
reading any test records or scoring any continuations in this study. It uses the
[article corpus](../../../corpus/articles/README.md) shared by the other
experiments. The two article studies overlap, including at some identical cuts.

## Construction

Use the definitions of Mass and Mobility, alignment of Collections and signed
positions from [Similarity from Symbols](../../../../symbols.md). Fix the last
visible Mass at zero. Examine the preceding sixteen complete paragraphs on this
same page. Keep all earlier cuts 4 through 64 that share the exact Masses at
positions -2, -1 and 0, including their case. Count punctuation as positions.
Each older paragraph becomes available only after freezing its own decision. The
article boundary clears the history.

For any match, use the existing [donor ranking](../history/donor.py) and
[proposal selection](../history/select.py). Each donor supplies its best
alignment, maximizing ordered agreement relative to length, then the number of
agreements, equal signed positions, recency and shorter old opening in turn.
Alignments keep the final three Masses fixed. Transfer observed changes to
recurring intervals. Also allow the unchanged old ending and partial
replacements aligned from either edge. Each paragraph supports each distinct
proposal at most once. Prefer the longest identical suffix at the cut, more
supporting rows, more distinct original endings among supporters, then donor
rank. Use the existing deterministic ties.

Compare this agreement procedure with four within-page controls.

- `single` takes whole-interval transfer from the strongest single donor, chosen
  first by suffix length, then by the ordinary donor rank.
- `copy` reuses that same donor's unchanged continuation.
- `transfer` uses the agreement rule allowing only whole-interval transfer.
- `copies` uses the agreement rule allowing only unchanged endings.

All five procedures receive the same prior paragraphs. Keep the proposals
available from any row, those available at maximum suffix length, and all
literal copies. These give retrospective upper bounds on exact recovery within
the allowed proposals. An upper bound supplies no information to construction.

## Direct comparison

Use all four [literal continuation controls](../literal/PLAN.md) on every cut
where the shared three positions occur in a preceding paragraph. The literal
counter receives only the ten written tokens in case-folded form. `greedy3` and
`whole3` use a three-position alignment. `greedy12` and `whole12` extend that
alignment up to twelve positions with repeated training support, limited by the
visible opening length. The greedy rules choose the next Mass and align again.
The whole rules choose a single most frequent observed continuation through End
or six positions. Preserve the direct controls' shorter fallbacks, ties and
score of a miss on an empty prediction. Verify direct support independently from
the opposite end.

For each fallback, consider replacing its output with the agreement answer under
each of the following rules, judged without the target.

| Rule      | When to use the earlier paragraphs                                                                                                                                 |
| --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `triple`  | Any matching final three positions.                                                                                                                                |
| `ordered` | One matching cut has at least five identical positions in order, covering at least half the longer opening.                                                        |
| `recurs`  | One such ordered cut also repeats an alphabetic token from before the final three positions within its next six. The token must be absent from the current prefix. |
| `suffix6` | At least six consecutive identical positions leading up to the cut.                                                                                                |
| `votes2`  | At least two different earlier paragraphs support the selected continuation.                                                                                       |
| `longer`  | The selected donor has a strictly longer identical suffix than the alignment used initially by the extended training control.                                      |

All rules require `triple`. A qualifying alignment admits the already selected
answer from the full set of donors. It need not be the winning alignment.
`recurs` matches the main study's selection criterion restricted to position
ten. Only `longer` consults a property of the direct training alignment.

## Primary comparison and accounting

The primary measure is exact agreement with the recorded continuation through
six positions or End, whichever comes first, including punctuation and ignoring
case. The primary rule is `ordered`. Compare against both `whole12` and
`greedy12`. Check whether agreement improves on the strongest single donor and
the transfer-only vote. Isolate the effect of moving entire intervals by
comparing `single` with `copy` and `transfer` with `copies`. Show results from
every rule even when harmful. No success criterion selects which rules run.

Exclude after prediction any opening whose target paragraph or **any** matching
donor paragraph is a whole-paragraph training repeat or has a contiguous match
of at least 32 case-folded tokens with training. This is the primary screen.
Without a match, only the target is screened. Report the unscreened population
as well. As diagnostics, consider screened cuts with at least seven alphabetic
tokens and five lowercase alphabetic tokens in the visible opening, and
separately those where the target and every competing donor have length at
least 32. The latter avoids short rows embedded in longer training paragraphs
that can survive the main screen.

A win means the agreement answer matches the author and the fallback misses. A
loss has the opposite outcome. All inactive cuts use **the same fallback answer
on both sides**. Their gain and loss counts are exactly zero regardless of
whether that answer would have matched. This permits measurement of the overall
change without computing either system's absolute score outside activation.
Report activated counts and matches on those cases. Express overall change as
10,000 × (wins − losses) divided by **all** eligible fixed cuts under the
corresponding screen and horizon.

Count exact agreement through the first one, three and six positions when
available, counting End once. Also evaluate six actual tokens without End, and
the initial through-six comparison on targets with at least two alphabetic
tokens. Compute winning and losing pages by net change. Average first within
pages and then equally over pages, including pages with no activations. Drop the
ten pages with most eligible activations, ties by first appearance, and
separately drop the one page with greatest positive gain. Describe a gain as
spread across articles only when the mean change per page is positive, more
pages improve than worsen, and both deletion checks retain a positive gain.

## Novelty and checks

For an additional count of exact multiword continuations, retain only
case-folded tokens whose entire spelling is alphabetic. Require at least two
such words in the answer. Search for the whole run within each preceding
paragraph of the article, the visible prefix and every training paragraph after
the same normalization. Do not join across paragraph boundaries. Use the
[training scan](../words/README.md) and check all positive matches against the
original rows. Count gains on these unseen answers per 10,000 **fixed cuts,
including inactive ones**. Only activated cuts need this audit, since unchanged
fallback outputs contribute zero to the difference. This measures a contribution
to the overall gain. The prevalence of unseen answers among unmatched openings
remains unmeasured. Exact copying cannot succeed on this subset by construction.

Independently replay coverage from the original paragraphs using delimited text
matching and a separate count of ordered matches at every competing cut. Require
agreement on every identifier, prefix, set of donor rows and both ordered and
recurrence decisions. Tiny tests include arbitrary hidden tails, boundaries,
multiple matching cuts in one older paragraph, shared proposals, zero-change
cases and lexical normalization.

In development, 612,276 paragraphs met the length condition, including 60,708
first paragraphs. Before screening, 70,075 had a prior three-position match,
48,943 met the ordered criterion and 2,017 met the recurrence requirement. These
counts guided resource allocation. No thresholds are learned from the author's
answer.
