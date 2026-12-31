# Constructing introductions from paired observations

Read the [questions](plan.md), then the [paper](../../../symbols.md). Each
choice below is an experiment in using its positions, Collections and changes of
origin. The paper does not dictate these limits, voting rules or ways of
breaking ties.

## Two rows per observation

Use every [paired observation](../../corpus/descriptions/files.md) kept by the
[other direction](../write/). A short row D describes an article. The longer row
P is its first nonempty paragraph. Rows have directions, Start and End. All
positions refer to [case-folded corpus tokens](../write/encode.py), including
punctuation. Casing and typography are outside the question. End has ID zero.
Distinct spellings first seen in a request get different new IDs and never count
as equal to a training ID.

The writer sees the whole short row and from zero to eight real positions of a
new P. At zero the [input program](project.py) reads only D, including articles
for which P is missing. At positive cuts it [discards](inputs.py) the future of
P before assigning IDs. It gives these requests anonymous consecutive indices.
The [scorers](judge.py) can later recover article ordinals and titles. An
opening can end in the middle of a name, date or Collection, or at the last real
position. This experiment assumes the description belongs to the article. Many
descriptions originally come from the article or a related editorial source.
Supplying one can give away much of the answer.

## Align the observations

Let `k` be the number of supplied positions. Write six positions or stop at an
earlier End. An answer with exactly six real positions is at the limit. It makes
no claim that the next position should be End.

**Opening only.** In the training paragraphs find every occurrence of the
longest contiguous ending of the opening. Each occurrence proposes the next six,
padding with End. At zero matched positions and `k ≤ 8` use the positions
following exactly `k` tokens from Start in every nonempty paragraph long enough.
Beyond eight and without any matched ending, abstain. For later requests the
longest possible match is 42 positions. The
[sorted training positions](../write/sites.cpp) order 48 consecutive Masses
including the origin. This leaves the full six available for a ballot.

**Short row.** Find all D matches from Start through End. In their absence use
the longest agreement across the two outside Collections, still anchored on
Start and End. Write the request as `A X B` and training row as `A Y B`.
Intervals X and Y each have width one to six and differ. A or B can be empty. At
least one Mass must remain fixed. Maximize `|A| + |B|` across training. For
multiple placements in a training row prefer larger `min(|A|, |B|)` and then
earlier X. Each training article contributes one placement. This search is
[exhaustive within these limits](aligned.hpp).

**Place the prose.** For each of these articles try the position after `j` real
tokens in its prose. At `k = 0` use `j = 0`. Otherwise try `j = k` when
available, and every `j` from 1 through `k + 8` where the preceding Mass agrees
with the last visible one. Measure positions back from this origin. Prefer the
following, in order.

1. The longest contiguous agreement ending at the origin.
2. The largest count of all agreeing Masses at equal negative offsets.
3. The smallest distance between `j` and `k`.

Within each article use its earliest best `j`. Across articles keep all ties on
these three criteria. Another control fixes `j = k`, omits shorter rows and
skips comparison with the opening.

**Ballots.** Choose the most frequent whole answer across surviving
observations. Alternatively choose the most frequent Mass in the next column,
retain only observations agreeing with it and repeat through six positions or
End. Always resolve vote ties by earliest physical support in training. Both
types of [ballot](vote.hpp) select a witness for the whole answer. The
opening-only ballot counts occurrences, the paired ballot counts articles. If a
paired rule cannot propose, fall back to the corresponding opening-only rule.
All positions, votes, origins and proposed words are [recorded](ledger.py)
before scoring.

## Change the origin, move words, then ask again

Suppose D differs in the width or spelling of an interval. A corresponding
Collection Y may reappear in the longer row, possibly several times. Replace
each nonoverlapping exact occurrence of Y with X, left to right. A replacement
can change the earlier agreement and the position where the next words begin.
The [decisions](rules.hpp) explore when to do this.

| Name                                   | Proposal                                                                                                                                                                                     |
| -------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `plain` and `column`                   | Use only the opening and the whole or column ballot.                                                                                                                                         |
| `first`                                | Take the first eligible short-row match at `j = k`.                                                                                                                                          |
| `description`                          | Hold `j = k` and vote without looking at the opening.                                                                                                                                        |
| `aligned`                              | Use both rows and retain the original prose.                                                                                                                                                 |
| `forward`                              | Place the prose first, replace from `j` onward, then vote.                                                                                                                                   |
| `reciprocal`                           | Replace from Start, then place the revised prose against the opening and vote.                                                                                                               |
| `fixed_forward` and `fixed_reciprocal` | Keep that rule's winning article and recover its original prose. Map the cut back by the changes in width. For a cut inside a replacement keep the interior offset, capped at the old width. |
| `late`                                 | Take the `aligned` decision, then replace from `j` onward.                                                                                                                                   |
| `confirmed`                            | Keep `reciprocal` when a second finalist had another Y for the same X and proposed a placement at the same first offset in the six. Otherwise keep `aligned`.                                |
| `at_least`                             | Require at least as long a prose-ending match under `reciprocal` as under `plain`, or take `plain`.                                                                                          |
| `near`                                 | Allow that match to be shorter by one.                                                                                                                                                       |
| `backed`                               | Allow one shorter only with at least two supporters of the answer.                                                                                                                           |
| `together`                             | Allow it to be shorter by the number of matching positions in D.                                                                                                                             |

A `_col` suffix specifies the column ballot. For controls changing the spelling
after voting, stored counts and movement fields refer to the ballot. A placement
counts if it touches the proposed six, including when it begins in the supplied
part. The first such offset is zero for a straddling placement. `confirmed`
tests position agreement. Its two contributors can disagree elsewhere in the
proposal.

For proposals touching a replacement we also ask how much evidence there was for
the exact answer. The four mutually exclusive groups are one finalist, several
finalists all offering different complete answers, some agreeing on the winning
answer with dissent, and unanimous agreement among multiple finalists. Within
each separate cases with evidence for a different earlier occupant (`varied`)
from the rest (`no_other`). These are the final observations after alignment,
before resolving ballot ties. Additional supporters indicate recurring language
and can also reflect a recurring article template.

**Loss of evidence.** One further ballot removes exactly equal descriptions from
the paired search. Their prose can still appear in the opening-only fallback.
This measures a different route through the same training data. It cannot
establish performance on unseen articles by itself. In the wrong description
control, pair as many same-length descriptions in the requested split as the
following greedy search finds. Try changed intervals of width one through six,
keeping at least one position fixed outside. At each width go through still
unpaired requests in order. Try intervals from left to right. If the most recent
available match with the required fixed outside positions is a different
description, pair those articles and remove both. Use the other description in
each direction without changing either opening. Score both directions only when
both source paragraphs are available. A different description could also be
true.

**Reusing observations.** At a fixed `k ≤ 8` repeated exact short descriptions
can have hundreds of thousands of matches. The optional [shortcut](reuse.hpp)
retains the `j = k` ballot and a table of which articles have each Mass in the
eligible window. An agreement over a suffix containing that Mass requires one of
those articles. If the best agreement omits it, search again on the shorter
suffix. A zero-width agreement can win only at the original cut. At zero
supplied positions the whole paired result can be reused. Checks include the
[independent enumeration](replay/) and an identical byte comparison with the
full direct development run at eight positions.

## Longer writing and a second reading

Keep the same [sample](draft.py) across methods. The broad sample contains
requests whose zero-based request number `i` gives a first SHA-256 byte below 8
on the UTF-8 string `expand/36/i` with `i` rendered in decimal. Also take up to
2,500 requests in ascending order of that digest where a placement touches the
proposed six and `reciprocal` and `aligned` differ. These groups can overlap.
The second is selected for a mechanism and cannot estimate the overall rate of
success.

[Write](generate.cpp) up to 36 real tokens or an earlier End in two ways. Keep
going in the original selected prose or reopen the original question every six
positions, including the writer's own words in the opening. The whole column
ballot still votes within one six at a time. The [checker](longer.py) replays
the first six against the prior ledger and reconstructs every later decision
from its recorded source and substitutions. It checks repeated sixes including
overlapping ones. Separately it flags a token made entirely of digits absent
from both parts of the request, and whether any such token is absent from the
author's remaining paragraph. A new number is a warning about unsupported
detail. Neither its absence nor its presence establishes truth. The
[blind reading](passages/plan.md) takes a smaller sample and compares those
warnings with whether readers see a new assertion, a conflict or neither.

Then [hide D](cycle.py) from the independently implemented
[reverse writer](../write/decisions.md). Ask it for the whole description given
the opening alone and given each proposed extension of six or 36 positions. Give
no continuation state to that writer. Compare `shared` and `repeated`. Repeat
with the independently selected [broader return](../write/breadth/plan.md) using
`linked_positions_raw` and `linked_positions`. Check whether a successful return
already appeared literally and whether the reverse writer's first supporting
article was one of the contributing training articles.

For six positions, let a reverse observation break a choice between `reciprocal`
and either `plain` or `aligned`. A direct control takes the former only if the
whole D occurs in the proposed passage and is absent from the alternative. A
return rule instead requires that the reverse writer supplies D through End only
for the former. Additional checks exclude literal copies and shared winning
donors, ask which proposal has more equal offsets in the recovered D as measured
from Start and End after breaking ties on exact recovery, or reverse the default
in a tie. The offset test counts each origin separately and uses End only when
proposed. None of these selections sees the author's withheld words.

## A statement with an explicit name

In training [find paragraphs](seams.cpp) where the short row appears in the form
`N C D R`. The name candidate N takes 1–12 positions from Start, C takes 1–6, D
is the entire short description, and R takes exactly one position before End.
Keep every possibility at first. For each pair `(C,R)` count the distinct Masses
immediately before C, then the total observations. For each paragraph take the
pair maximizing those two counts in that order, then the shortest C. Require at
least two distinct predecessors. Call this the closed search. In the broader
search allow up to 24 positions in N and use the earliest D beginning after 2 to
30 tokens. Further words can follow D. Supply the modal R from the closed
search. The width control requires N to have the supplied name length. The modal
control requires C to have the most frequent width in the closed search.

The [writer](seat.py) puts the supplied name at Start, then C, then D, then R
and stops. Only C and R have to be inferred.

- The common proposal uses the most frequent observed pair.
- The suffix proposal uses the most frequent pair among observations matching
  the longest ending of D up to four Masses with at least three supporters.
  Otherwise use the common proposal.
- Hold fixed all its positions except the Mass before D. Inspect the spelling of
  the first D word. Take the longest matching initial string from one to four
  letters with at least three distinct observed first words in that family. Each
  distinct word casts one vote per observed alternative. Use the earlier vote on
  ties. Other versions take one initial letter, positions starting at the second
  letter or positions reading backward from the end. Letter positions are
  Unicode code points after case folding.
- A direct rule tries the same first word and requires at least two articles.
  `both` uses this when possible and otherwise uses initial letters. If the
  evidence for a refinement is missing, retain the suffix proposal.
- For `return` take `both` and use the ending of D again, among its supporters
  at the selected depth whose C ends in the chosen Mass and has the same length
  and R. With at least three remaining votes reconsider the earlier positions in
  C. A control instead holds the suffix choice fixed throughout.

The [spelling check](withheld.py) repeats the boundary selection itself with
training articles removed in five groups. Divide the first SHA-256 byte of the
initial short-row spelling by 51, round down and cap at 4. For an article whose
first spelling belongs to group `g`, use only boundaries inferred after removing
that entire group from the initial position. The same spelling may occur in
other positions. Count both every observed placement and the average fraction
correct within each distinct initial spelling, giving all such spellings equal
weight.

## Scores and limits

Count exact real positions +2, +3, +6 and longer only if the author supplied
that many positions. At +1 include an immediate End. Through a given limit
requires exact matching to it or all the words and End if the author stopped
earlier. A complete result requires the entire remainder and End. An exact
statement segment only needs to occupy the start of the paragraph in full. For
the connector position use the first complete D beginning after 1–28 positions
beyond the supplied two. Score the Mass immediately before it. A correct
position here can occur in a wrong sentence. The name screen requires that the
folded, tokenized article title exactly match the visible opening. This excludes
titles with extra disambiguating text. A title match still need not mark a
grammatical boundary.

[Primary counts](effects.py) include both directions of change for each pair of
writers on the same questions. The first request per distinct D reduces the
influence of common descriptions. An additional screen sets aside exact
descriptions with at least 1,000 training articles. The
[prose overlap check](../../prose/overlap/) identifies a complete paragraph or a
shared 32-position run elsewhere in the training prose. The
[new wording check](novel.py) searches every full proposal touching an exchange
in the named rules against the complete training prose and short descriptions.
It checks for a contiguous copy from either visible row. It independently
cross-checks the author's exact sixes against the prose overlap report at cuts
two and eight.

Reproducing an author's sequence measures a specific fact about word order.
Other sequences may also make sense. Repeating the supplied description can say
something true without matching that author's choice. In particular, recovering
D by returning to a training donor can indicate reuse of the same words and same
evidence in both directions.
