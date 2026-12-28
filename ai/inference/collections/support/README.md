# Results and methods

For four Entities with nesting, the cost depends on what we can choose.

| Task                                                                  | Individual Similarity | Full Ordering |
| --------------------------------------------------------------------- | --------------------: | ------------: |
| Give a shortest description in a universe we choose                   |                     2 |             2 |
| Give a shortest description in the hardest universe                   |                     5 |             5 |
| Discover the answers, choosing each question as we go, worst case     |                    10 |            10 |
| Discover the answers with [all questions chosen in advance](fixed.md) |                    12 |            15 |

- **Start from nothing.** The [first $k$ decisions](first.md) can settle at most
  as many answers as there are among $k+2$ individuals. This is exact for both
  targets. The proof explains why even Collections containing many more
  individuals cannot beat it. With [only simple pairs](first_two.md), two
  answers can settle at most nine individual answers or eleven Ordering
  comparisons. Nesting raises those maxima to twelve and fifteen. For individual
  answers the next exact maxima with simple Collections are
  [25](three_decisions.md), [53](four_decisions.md) and
  [97, 160, 243 and 351](more_decisions.md). For any number of decisions
  [the gap from nesting is at most ten](simple_growth.md). Starting with nine
  decisions, there is an example where each additional answer settles every new
  question involving one new Entity. From fifteen decisions onward we can leave
  just [seven questions open](nine.md).
- **Compute the maximum.** The [reversal formula](reversals.md) uses only the
  questions. Temporarily give all of them tied answers and count the individual
  questions on which either preference is possible. Minimizing this count over
  consistent sets gives the exact number we have to leave open.
- **Keep the earlier answers.** At eight decisions we can settle 351 questions.
  If we [keep an optimal seven](extend_optimum.md) and add one Entity with the
  eighth decision, the maximum is 350. If we
  [introduce one Entity at every step](extend_optimum.md#introducing-one-entity-at-every-step),
  it is 349. For this last case the exact maximum for every $k$ is
  $3\binom{k+2}{3}-\min\{2k-1,k+3,11\}$. One sequence
  [keeps just eleven questions open](extend_optimum.md#keeping-the-same-eleven-questions-open)
  indefinitely. Getting the best result at nine decisions requires giving up at
  least one answer at seven.
- **Update an existing inference.** With one question that
  [genuinely uses a new Entity](extend_optimum.md#can-one-answer-about-a-new-entity-settle-an-old-question),
  every old strict preference that was possible remains possible. The only old
  questions worth rechecking are the ones with just one possible preference and
  a possible tie. If all earlier answers were strict, even the set of possible
  old Orderings stays the same.
- **Choose a description.** The [line criterion](lines.md) tells us which
  individual answer sheets or Orderings can be forced with just $n-2$ nested
  Collection answers. Even those same answers can cost $\binom n2-1$ in a
  different universe.
- **Fix the answers and choose a drawing.** The
  [four-Entity classification](four_costs.md) gives the minimum for every one of
  the 3,147 individual sheets and 4,683 Orderings. The
  [cluster argument](ultrametric.md) covers any number of Entities when every
  triple has a tied longest side.
- **Start with direct comparisons.** The [component bound](components.md) gives
  a lower bound from known shorter differences. There is an exact rule for
  [two](two_known.md) or [three](three_known.md) known individual answers on
  four Entities. Forcing the [entire shape](shape_priors.md) from the same
  starts requires a stronger condition on the known ties.
- **Start with Collections.** There is an exact rule for
  [one known simple answer](one_known.md) in any number of Entities. For
  example, on four Entities 36 of the 585 possible answers save a decision for
  individual Similarity. None save one for the Ordering. For a longer list the
  [two tests](credit.md) decide when every known simple answer counts toward the
  minimum for an Ordering.
- **Work from existing answers.** The [inference test](../decisions.md)
  determines which answers are possible. Its search finds a shortest description
  from a finite menu. For a square the individual sheet costs five individual
  answers, four simple answers or three nested answers.
- **Specify the entire shape.** The [shape theorem](shape.md) gives the minimum
  for every drawing with rational squared distances up to scale. For example,
  three ties can force a square.
- **Discover the answers.** The [adaptive bounds](adaptive_general.md) show that
  learning the full Ordering costs asymptotically twice as many questions as
  learning the individual answers. There is also a bound
  [starting from Collection answers](adaptive_prior.md). For
  [four Entities](adaptive.md), both targets cost ten in the worst case. For
  [five](adaptive_five.md), allowing one disjoint comparison reduces the worst
  case for individual answers from 21 to 20.
- **Limit nesting.** The [reduction to two cases](../archive/eight.md) gives an
  exact minimum through eight Entities and the [next check](../archive/ten.md)
  reaches ten.
- **Require every participant to be a pair.** Under this
  [stricter rule](pairs.md), the Ordering and exact shape each cost $n-1$
  answers at every size except four. Four Entities cost four answers.

## How many answers do simple Collections save?

These notes extend the [Part III bounds](../../notes/collections.md). A simple
participant is an individual Entity or the Collection of two distinct
individuals. We allow both kinds of participant in every slot, subject to
Participation. We count answers in a shortest description, with the freedom to
choose the universe. There is no dimension cap.

**For three through ten Entities the minimum is exactly $n-1$.** The conjecture
that the minimum is $n-1$ for every $n\geq3$ remains open here for $n\geq11$.
There is also a
[proof for every size](../archive/README.md#a-general-proof-for-a-restricted-set-of-questions)
when each question involves just three individuals or directly compares two
differences.

|  Entities | Arbitrary nesting |      Simple Collections |
| --------: | ----------------: | ----------------------: |
|         3 |                 1 |                       2 |
|         4 |                 2 |                       3 |
|         5 |                 3 |                       4 |
|         6 |                 4 |                       5 |
|         7 |                 5 |                       6 |
|         8 |                 6 |                       7 |
|         9 |                 7 |                       8 |
|        10 |                 8 |                       9 |
| $n\geq11$ |             $n-2$ | between $n-2$ and $n-1$ |

The lower bound through ten already applies when the target is only the
individual Similarity answers. The
[upper bound](../../notes/collections.md#one-extra-answer-always-suffices)
forces the entire shape. The same minimum therefore holds for the full Ordering
and for all Collection answers. In brief, name the points in sequence. For each
consecutive triple A, B, C give the tie at A between B and $(A,C)$. Then
$2AB=AC\leq AB+BC$, so successive steps cannot decrease. One last comparison
makes the first and last steps equal. All the triangles straighten out and all
steps are equal.

The [research archive](../archive/README.md) contains the lower-bound arguments
and verification programs.
