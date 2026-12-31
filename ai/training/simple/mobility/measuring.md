# How to read the comparisons

These are operational choices for testing
[Similarity from Symbols](../../../symbols.md). The paper supplies the ideas of
aligning on a Mass, replacing an origin by a possible relative in Meaning,
treating a Collection as a unit, and combining signed positions. It leaves
choices of counts, widths and decision rules open. Our observations are always
recoverable as particular word or phrase positions in introductions.

## What the editor sees

Supply one **complete ordinary English introduction**. Withhold the entire
Simple account. Ask each published X → Y a question on each article containing X
exactly once and Y nowhere. On the ordinary side of training, require the same
two facts. Measure the presence of X and Y in each corresponding Simple
introduction. Count X alone, Y alone, both, or neither. Thus every supporting
article is one ballot. Repeated Y in a Simple article counts only once.

Count how many contiguous positions on either side of X agree between the query
and the training use, up to three on each side. Stop at a discrepancy or a
boundary. Start and End are two different positions. Call these lengths L and R,
measured outwards from the word or Collection. For each rule keep the articles
at the strongest agreement and count their ballots.

| Rule        | Agreement or requirement                                                               |
| ----------- | -------------------------------------------------------------------------------------- |
| Joint       | Largest smaller side, then largest total. The recorded depth is 10 × min(L,R) + L + R. |
| Wide        | Largest total, then largest smaller side.                                              |
| Near        | Apply Joint with one position per side.                                                |
| Left, right | Use just that side, up to three positions.                                             |
| Back        | Exchange the two sides of the query before applying Joint.                             |
| Exact       | Require both nearest neighbors and use only those two positions.                       |
| Turned      | Exact after exchange of sides.                                                         |
| Anyway      | Union of Exact and Turned, counting each article once.                                 |
| Away        | Both neighbors two places away must agree. Ignore the intervening ones.                |
| All         | Include every training use meeting the X and Y requirements.                           |

Where equal ranks could be produced by different widths, an article satisfying
both would have matched the union of their positions, improving the rank. Thus
two maximal agreements counted together have disjoint articles. The
[optimized counts](positions.cpp) have a [direct check](direct.py) that compares
individual training uses to supplied queries.

## Predict a difference in these uses

Read the [initial questions](questions.md) first. For one exchange match a
target article using only Y with another using only X. Both original articles
offered exactly this same exchange. Order by a preassigned digest of cohort,
split and article row. After separation by the two outcomes, match in order
without replacement up to the size of the smaller group. Rematch within each
subgroup being reported. This gives a diagnostic sample conditioned on the
outcome. A different question tests actual writing across **all** the input
articles.

The primary score is the share of training Y-only ballots among those saying
either Y alone or X alone. Compare shares by exact cross multiplication. A
larger share where Y is the actual outcome wins. Missing evidence or exact
equality gives half credit. The unrestricted All rule necessarily ties. Both the
rank ledger and [assignment scores](rankings.py) keep missing evidence separate
from ties based on observed cases.

We also compare several denominators using the same joint placements. `alone`
divides Y alone by all ballots. `present` includes both in its numerator.
`balance` subtracts X alone from Y alone before dividing by the total. `raw-y`
uses just the count of Y alone. Added after the pilot, `drop` uses the share
without X and `among-changes` conditions Y alone on the absence of X. The
[two-alternative check](rivals.md) requires two choices that both dropped X and
obtains new ballots on an identical population for different Ys.

For the primary matched comparisons, a page can support many different
exchanges. We give both pooled credit and an unweighted mean by exchange. The
disjoint check greedily takes assignments in digest order using each article and
exchange at most once. It still allows related articles and repeated subject
matter. We do not treat all rows as independent trials.

The aligned subset requires the specified choice between both immediate
neighbors. The six-neighbor check preserves up to three outside tokens or
boundaries on each side. Internal means that both sides have at least three
tokens. The later [fixed-neighbor check](concentration.md) holds either one or
two positions on both sides constant between the two ordinary contexts. New
edges means that no eligible ordinary training use of X matched both immediate
neighbors. Distinct spellings uses one word on each side, at least four letters
per word and different first three letters. These are simple screens for
overlap. They cannot separate every inflection or closely related article.

## Change the wording

The [writer](admit.py) takes Y alone on a **strict majority** of the strongest
ballots, at least two positive articles. For each procedure choose one change
per article by largest share among all ballots, largest positive count, greatest
depth, widest X, earliest position and first pair in spelling order. A missing
choice leaves that paragraph unchanged. Compare each procedure on both page
coverage and changes gained or lost relative to keeping the original.

The main procedure uses Joint. Other actions use each placement rule above, or
apply the same decision to only the first or first two published rounds.
`favored` uses more Y alone than X alone, and `favored-twice` additionally
requires two Y-only ballots. `both-edges` and `new-edges` separate proposals
before selection by whether the two nearest neighbors are attested together.
`all-new` prohibits any individual word of Y in the original, and `collection`
requires at least one multiword side. The original Joint procedure also admits
these placements in competition with others. The stricter
[local editor](local.md) checks each direct witness among the closest uses.

Use the two reciprocal restrictions `initial-strict` and `final-strict` on the
full set of proposals. X must prefer its Y to every other Y for this X, and Y
must prefer the same X. Compare article support at first publication and after
the third pass, respectively. The opportunity to acquire more support can change
which initial exchanges are retained. We also compare strict preferences from
[independent contexts](corroborate.md), with at least two position matches.
After seeing that many unrelated words shared two contexts, we added the
fraction of distinct contexts that matched as another possible order.
Specifically divide by the sum of the two context inventory sizes. This leaves
the two-step threshold on the number of **shared** contexts unchanged. We use
the same denominator for the erased and reversed controls.

These checks produce separate outcomes.

1. **Somewhere in the other account.** Y alone gains one over the original, X
   alone loses one, both or neither has no effect. Blank targets remain in their
   own group.
2. **Where proposed.** Check each variant including both immediate neighbors.
   Count the complete interval anywhere in the second introduction. Also test up
   to three outside positions on either side. Either or both proposed and
   original intervals may be present on a page.
3. **Complete paragraph.** Replace just that span in the case-folded ordinary
   input and count exact whole-introduction matches and lost matches. Replacing
   the span can be useful locally even when the authors differ on the rest.
4. **Several changes.** In that same order of preference allow multiple disjoint
   changes per article. Require at least one unaltered token between them and do
   not introduce the same complete Y twice. Count all of the above by article
   and by placement. A [separate experiment](repair.md) examines genuinely
   touching changes and compares with direct discovery of the entire interval.

For the touching experiment, the second, independent offer can come from any
separate positive decision with Y alone more frequent than X alone. Pick the
highest ranked touching offer by the original rule. The `independent-majority`
condition also insists on the full majority threshold for the second piece.
Report incidence among the original single choices and also among all admitted X
→ Y opportunities. Two admitted changes can suggest one another. The latter
denominator can therefore repeat a placement and is reported along with distinct
physical intervals.

When a change is eligible, the [continuation study](../write/) receives a
separate ordinary-only table with eight fields. These are page and position from
zero, X, Y, Joint depth, Y-only count, X-only count and total. The
`majority.tsv` suffix denotes the weaker comparison of Y only versus X only. In
`local.tsv`, the sixth field counts only direct aligned witnesses and the full
local majority is required. Neither export includes answers from the new Simple
page.
