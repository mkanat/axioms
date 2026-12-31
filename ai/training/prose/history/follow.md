# Questions arising on development

These checks follow the [initial experiments](plan.md). The development
observations below suggested them, so the new comparisons need independent
testing. None changes the two main history decisions.

## Test the strongest placements against alternatives

On development, choosing an earlier article word that fit both sides of a
proposed slot usually hurt. But when at least two training answers differed
**only at that slot**, and the chosen local spelling was repeated, J gained
1,265 exact sixes. Of the new hits, 388 had no complete witness in T, E or P.
For E alone the corresponding gains were 996 and 325. These are the `J-rest` and
`E-rest` exchanges. All the following comparisons are on exactly the requests on
which the respective exchange fires.

- Keep that slot, then ask how well the strongest left-only or right-only
  observation would have done for the whole answer. Give those controls the
  two-sided choice of which position to fill. Check the word alone, too.
- Locate the new Mass in the original 2–256 training alternatives. Has it
  appeared at the same position relative to the aligned ending? Has it appeared
  with all other positions the same? Distinguish a new placement from
  re-electing a minority choice. Also separate words absent from the whole
  training vocabulary.
- Is the proposed first Mass still supported by the maximum number of training
  votes? Does the evidence lie entirely inside the training writer's guess, or
  does it reach back into the supplied opening? Separate E from P donors, and
  compare paragraphs clear of long copies. The earlier and current paragraph may
  each provide one of the two occurrences.
- Restrict attention to all six real words absent from all sources when counting
  new combinations. Also inspect first occurrences by article to distinguish
  many overlapping openings from separate successes.

An article can supply a reason to choose one observed training answer over
another. On development the `J.phrase.top` rule gained 43,210 first positions
and lost 33,416 six-or-End replies. The `E.rare.top` rule gained 4,285 first
positions and 81 six-or-End replies. Keep both, with the names `J-phrase` and
`E-top`. In a more specific case the winning +1 Mass is different, alphabetic
and absent anywhere in E and P. This `E-rare` rule gained 242 first positions
out of 10,822 changes. Since E does not contain that Mass, the alignment must be
to a later position in the training continuation.

Use these exact cases to compare to a new vote among training candidates whose
+1 Mass had the same maximum support. First keep any row with an uncommon
alphabetic Mass, ignoring its presence in E. Then look at the earliest position
of a qualifying E Mass in the elected answer. Seek competing rows with an
alphabetic first Mass also absent from J, and an uncommon alphabetic Mass at
this same position, yet **no** uncommon alphabetic Mass in E. Compare with and
without requiring training occurrence counts in the same power-of-two bands for
both the first word and the later word. Break votes as in the original column
control. Also try an unrelated history U. These are tests of a clue to which use
of a supplied ending is relevant. A shared name could produce an effect without
distinguishing different concepts represented by a spelling.

## Does a direct reply invite repetition?

The development column writer sometimes repeated precisely the last six Masses.
Among 9,783,470 openings with six alphabetic Masses on the left and six true
positions on the right, J did so 622 times. The author did it once. The events
never coincided. This could follow directly from the visibility rule for P. If a
voter lies six positions back, its continuation is the last six positions of the
supplied opening.

Let the current position be p. If a J ballot chooses a witness in P at p − d,
then d ≥ 6. Let w be the aligned width. The last w Masses already agree at
separation d. Appending this witness's first z Masses extends the agreement to
w + z. When w + z reaches d, the text ends in two identical adjacent Collections
of size d. This uses the
[paper's signed positions](../../../symbols.md#4-combining-the-matrices). The
distance where an actual new occurrence supplies the answer and the distance
where the algorithm starts to repeat its own output need not have the same
distribution.

Count separately the nearest eligible distance, the remaining distances where
w + 6 ≥ d, and longer distances. Also count when the first Mass alone completes
the two copies. Compare with other uses of the same alignment width and support.
For a literal return of the last six, check whether the first and last spellings
are alphabetic, whether they are the same, and whether the returned six occurred
elsewhere in E or earlier in P. Look at the component positions through +6,
including cases of a correct first word with a wrong continuation. Count
first-position and six-position accuracy as well as stopping at End.

Compare the following simple decisions with the selected column writer. Fall
back to the E comparison under the same width rule when a discarded P choice had
a qualifying E alternative, otherwise to T. Discard only a distance-six return,
any P return completing the repetition within six positions, or any P return
doing so in at most one position. Count already-existing repeats separately. For
the final comparison, when an active J ballot issues a literal repeat of the
preceding six, return to T regardless of the choice of J witness. This still
permits literal repeats issued by T. This wording clarifies the actual
development comparison, which initially described an unconditional removal.

## When to stop

The column J intervention lost 6,124 correct immediate End positions while
issuing 29,370 fewer stops on development. Inspect the conflicts with the
literal ballot. Did T favor continuing or stopping? Compare a single aligned
site with multiple sites, a short visible opening with a longer one, a word with
punctuation at the visible edge, a wider J match with an equal one, and E with
P. P has no observed End. Count the positions before each proposed End and
whether the author stopped there, earlier or later.

Check whether following T at a disagreement over immediate End helps when the J
opening has no more support than a single occurrence, when the local width is
tied with T, and when J would add a stop or remove one. The check considers the
resulting entire six-position reply. A gain at a true end can be offset by
premature stopping on a larger number of requests. These are single-step tests
on supplied text. Any account of long feedback must also test with the writer's
own words.

## What if Mobility tells us where to look?

The initial `J-rest` result picked a placement from article evidence and then
checked the position against training. In a final follow-up, reverse these
steps. This is a use of
[alignment by Mobility](../../../symbols.md#alignment-by-mobility).

- First mark every alphabetic position in the training proposal where another
  alphabetic Mass occurred in the same frame. Keep the original requirement of a
  real following Mass and 2–256 training positions at width at least three.
  Another spelling must occur at the same position with **all other proposal
  positions fixed**, including an earlier End.
- Now use only the marked positions. As before, require the original spelling
  absent in the supplied source. Align with the same immediate neighbors on both
  sides. Choose the widest two-sided match with the original balance, left and
  position tie rules. Retain a change only if the chosen spelling occurs twice
  in the source.
- Compare this procedure in J, E, P, S and U. In J compare with checking
  repetition before choosing the winning placement, putting the left width
  first, and requiring the left alignment to reach into the actual opening. Also
  try three relaxations of the training condition. Require the preceding
  proposal and next Mass, the remaining proposal and previous Mass, or just the
  two immediate neighbors. The first position always shares the preceding
  visible Mass. For a displaced control, rotate the strict marks one position
  forward among alphabetic positions with a real follower, wrapping to the
  first. Skip cases with unchanged marks when evaluating the displacement by
  itself.
- Finally apply the same strict test **after** using the article to resolve the
  [tied columns](ballots.md) of the proposal with the `J.full` rule. Compare
  with this new initial proposal and also with making the ordinary strict
  change. Check what happens when the two proposals differed. Each test retains
  the relevant proposal on unmarked openings.

There is no lookup of the actual answer in this process. The mark comes from two
or more training witnesses. A third, locally repeated Mass with similar
placements may still represent something unrelated.

### Did a new opening make a later placement possible?

After the first development run, separate each placement by its one-based
position k and whether the tied vote changed any positions before k. Check which
of those preceding changes lie inside the required left-hand alignment,
especially k − 1. A different proposal can also change the mark itself, or
change which of several opportunities wins.

For a stronger check, isolate proposals that changed **only before k**. The
original and revised proposals are then both genuine training witnesses with the
very same text from k onward. Reapply the same strict placement procedure to the
original proposal. Does the writer still change k to the same Mass? Was k even
marked? This is an intervention on a supplied **proposal**. The changed
positions need not be the explanation for any improvement in the underlying
author's writing.
