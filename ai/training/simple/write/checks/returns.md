# What changes when we use an interval again?

The [competing positions](competition.md) produced a puzzle on the ordinary
development and calibration pairs. On a page's first proposal the `rival2` test
recovered 26 author pairs where literal copying recovered 19 on development. On
later proposals the counts were 3 and 9. On calibration the corresponding counts
were 105 and 70 on first proposals, then 18 and 54. This distinction was part of
the original breakdown. The checks below follow from those observations and are
fixed before running the additional breakdowns.

The [paper](../../../../symbols.md#position-vs-mobility) distinguishes an
observed position from the positions a symbol can occupy. We have many ways to
get more observations. A second proposal at the **same** origin in the source
might offer very little additional evidence, particularly when the same two
spellings are offered again. Another proposal with the same spellings at a
different origin is a different question. The training evidence for an edge pair
always described its first opportunity on a page.

Use only the already specified `rival2` and original `all2` proposals, the
former as the main question here. No new answers. Keep both title cohorts
separate for each split. Count all proposed continuations and retain unrelated
answers in each denominator. Group before measuring agreement with the author.
The main comparison is still the next two real positions versus copying at the
aligned position. Include the fixed-width control, immediate next position,
agreement through an earlier End and the punctuation-stripped six-position
check. Keep paired wins, losses and net page signs.

## Is this the same question as in training?

Compare the following subsets with their complements, keeping the literal answer
on any other aligned opening. Where the prefix cannot be aligned both options
abstain.

1. **First eligible opportunity for this pair of edges** in the article. This is
   the central follow-up. Include earlier opportunities even if a stronger
   proposed pair won there. Do not replace a losing pair with a different
   proposal. Conditioning on a first **selected** proposal for this pair, as in
   the earlier reports, can count later opportunities.
2. First proposal on this page, first proposal for this pair, first proposal
   from source position `u`, first proposal to `d`. A turn is selected before
   checking how many tokens are left. For later proposals separately ask whether
   the same pair was chosen at a new source position.
3. A positive training article supplied the current interval width. Repeat
   inside the first-eligible subset. Report whether each first-opportunity
   result survives removing the edge pair with the most supporting training
   pages, or restricting evaluation to
   [clean introductions](../../../corpus/simple/plan.md#overlap-and-rivals).
   Neither restriction changes issuance.

## Did alignment revisit the old position?

Look back at **all** earlier alignments on the page. Count whether the current
source origin after the matched ending has appeared before, whether the proposed
landing word was aligned before, and whether this would return to or precede the
furthest aligned word. Split later proposals by those same questions. Mark
whether the longest visible agreement ending at the current position appears
more than once in the source. A tie broken by distance leaves several plausible
readings. Record one-word versus longer alignments.

For the previous aligned counts `a` and `b`, compare `u − a` in the source with
`n − b` in the opening. The first alignment stands alone. Subsequent ones can go
backwards or stand still in the source, go forward more slowly than the opening,
keep pace, or go farther forward.

## What was visible after the previous proposal?

Consider the most recent earlier proposal of the same method, with or without
the same edges. When two more positions are already visible, classify the
earlier continuation as matching that proposal, matching the original source,
matching both, or matching neither. If only one position has arrived, keep this
separate. Do not use any unseen answer or End decision. This asks how the
evidence changed _within_ an author's opening. A writer producing its own text
would have to live with its own earlier decisions. These checks cannot measure
that free run.

These groups intentionally overlap. They are descriptions of a reversal seen on
two development samples. The central first-eligible contrast and the other
grouped counts will also be reported separately on released later samples,
including outcomes that disagree.
