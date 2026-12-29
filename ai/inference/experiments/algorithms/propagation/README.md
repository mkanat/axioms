# When should Similarity rules feed into one another?

**Use the cheapest rule that can expose the next inference.** In one five-Entity
example, combining four rules answered all 48 trials within 250 ms. A single
pass finished four. In a different experiment a single graph search followed by
Agreement beat the full procedure even when both avoided the solver on every
question.

We ran 48 paired trials on each of 72 workloads, covering 295,392 questions,
followed by a separate test on 192 fresh questions. We compared the **entire set
of possible answers** to each question. A method that rules out one preference
still has to establish whether the tie and the other preference are possible.

## Which method would we try first?

| What we have                                                                             | What to try                                                                                                                                  |
| ---------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| Only individual Entity decisions                                                         | Keep the [existing choice of graph index](../#following-chains). Use breadth-first search if we need the shortest explanation.               |
| Collection answers that compare two individual distances, even disjoint ones             | Put those comparisons in the same graph.                                                                                                     |
| The same two individual alternatives throughout, with individuals and pairs judging them | Use the [signed graph](#when-pair-ties-form-a-cycle) if no judge contains either alternative.                                                |
| Repeated Collection alternatives                                                         | Index participants by their contributions. Try Agreement in both directions.                                                                 |
| Known midpoint positions                                                                 | Substitute them in every role, including inside other Collections.                                                                           |
| A connected problem with unbalanced decisions about small groups                         | Derive strict and weak comparisons on each triple. Follow the paths and try the rules again when a new answer enables them.                  |
| Many updates to the same question                                                        | Preserve forced answers. After a new preference, check whether a previous tie still works.                                                   |
| Little recurring structure                                                               | Start with the [earlier specialized methods](../combinations/). Give expensive geometric searches a chance to restart with another labeling. |

These choices describe the tested cases. We measured individual methods and
combinations. We have no estimate of how often each kind of question occurs in a
working application.

## What the feedback loop actually does

The [integrated implementation](integrated.py) substitutes known positions,
builds a [graph](relations.py), applies [Triangle Inference locally](local.py)
and exchanges conclusions with [Agreement and Reverse Agreement](propagate.py).
It repeats the last steps while new facts or stronger graph bounds appear. It
shares deductions within a batch. It revisits substitution only in a
[separate experiment](resubstitute.py).

Here's one question where the second pass matters. Let $M=(A,C)$. Suppose we
know four things.

1. E is the midpoint of A and D. We can establish this by having E tie $(A,D)$
   and $(E,(A,D))$.
2. E ties B and M.
3. D ties B and M.
4. B favors C over D.

Does B favor A or D?

- **Substitution** tells us that $(A,D)$ ties B and M.
- **Reverse Agreement** with D's answer gives us A's answer. A ties B and M.
- **Local Triangle Inference** now tells us that B can favor A over C or tie
  them. In the graph we have $BA\le BC$.
- The last decision gives $BC<BD$. Following the two arrows gives $BA<BD$. **B
  favors A.**

We ran local triangles before Agreement. A single pass therefore missed the
newly available triangle. A different order could solve this example in one
pass. The longer chains alternate the two kinds of inference ten times.

| Workload                                                   | Previous method | One pass | Repeated passes | Previous time / repeated time |
| ---------------------------------------------------------- | --------------: | -------: | --------------: | ----------------------------: |
| Ten links, last question only                              |     Linear 0.84 |     2.12 |            1.04 |             0.81 [0.79, 0.86] |
| Same design, ten questions                                 |     Linear 2.11 |     4.10 |            1.04 |             2.03 [1.97, 2.07] |
| Reverse one link, leaving the last answer open             |     Linear 0.84 |     2.12 |            2.37 |             0.35 [0.34, 0.37] |
| Four Entities, midpoint supplied directly as a Collection  |     Hybrid 3.00 |     3.23 |            0.41 |             7.29 [7.07, 7.84] |
| Reverse B's preference, leaving all three answers possible |     Hybrid 4.59 |     4.82 |            5.12 |             0.89 [0.86, 0.91] |

Times are median milliseconds including setup. Ratios are medians of paired
ratios. Brackets give simultaneous confidence intervals. One pass can still
reuse answers from earlier questions in a batch.

For the five-Entity version above we measured **48/48 completions** for full
feedback, with a median of 0.54 ms. Hybrid, Linear Elimination, one pass and the
version without substitution each finished **4/48**. Across the four
deliberately forced workloads feedback used no fallback in 624 questions. On the
two open controls it used fallback in all 96. Avoiding the solver didn't always
save time.

[Feedback cases and ablations](feedback.py) · [Measurements](feedback.csv)

## How often did the rules suffice without a planted proof?

We withheld a fresh question from each connected record. The mixed cases used
distinct sites in an 11 by 11 grid or on a line, with individual and midpoint
questions. The sparse case used balanced questions on 16 Entities. Every record
had a drawing. Separate calculations established the complete answer sets even
when all timed solvers missed the deadline.

| Random record                     | Questions | Forced | Settled by the rules before fallback | Previous method and its time / integrated time |
| --------------------------------- | --------: | -----: | -----------------------------------: | ---------------------------------------------: |
| Three Entities, four decisions    |        48 |     25 |                                   10 |                     Triangle 0.38 [0.33, 0.50] |
| Four on the grid, eight decisions |        48 |     10 |                                    5 |                       Hybrid 0.88 [0.78, 0.95] |
| Four on a line, eight decisions   |        48 |     20 |                                    6 |                       Hybrid 0.87 [0.81, 0.93] |
| Five on the grid, six decisions   |        48 |      1 |                                    1 |                       Hybrid 0.92 [0.85, 1.00] |
| Sixteen, 32 balanced decisions    |        48 |      1 |                                    1 |                       Linear 0.34 [0.29, 0.42] |

The rules settled **23 of 240** questions, including 23 of the 57 forced ones.
Direct methods generally took less time. In the five-Entity row Hybrid finished
39 and the integrated method finished 40. The ratio there uses the deadline as
the cost of a timeout. Eight questions defeated every timed method in that row.
All eight allowed all three answers.

This measures the specific loop above. The specialized algorithms below were
tested separately. We didn't load all of them into that loop.

[Random inputs and replay](randomized.py) · [Measurements](randomized.csv)

### Retrying the same drawing with different labels

Some missed questions became easy when we changed the order in which the solver
encountered the Entities. We tried bounded Linear Elimination once. If it left
work for geometry, we gave Hybrid 40 ms at a time, first with the original
labels and then with consistent permutations. All attempts shared the same 250
ms. Each attempt had to return the complete answer set.

On a fresh set of 48 five-Entity cases, this improved completion from 41 to 47.
Seven questions gained an answer and one lost an answer. This was inconclusive
after adjustment. Adding the rule loop before the restarts also finished 47. On
four Entities all methods finished all 48.

We then fixed the two methods, the completion criterion and the sample size
before running **192 new five-Entity cases**.

| Finished by the deadline         | Questions |
| -------------------------------- | --------: |
| Both                             |       150 |
| Only the solver with restarts    |        37 |
| Only the solver without restarts |         1 |
| Neither                          |         4 |

Completion rose from **151/192 (78.6%) to 187/192 (97.4%)**. The two-sided exact
McNemar test gives $p=2.84\times 10^{-10}$. The effect is on deadline
completion. Both methods had the same total time allowance. Of these questions
181 were open, ten were forced and one allowed two answers. The experiment
covers this distribution and this solver.

[Restarts](reroute.py) · [Trials](reroute.csv) · [Confirmation](confirm.py) ·
[Held-out trials](confirm.csv)

## What changed for each rule?

### Substituting a known position

In [A Walk Down Main Street](../../../../inference.md#a-walk-down-main-street),
the library can stand in for the pair consisting of the school and bakery.
Coincident Marks checks whether the two alternatives coincide. Substitution also
replaces a subject and occurrences inside a nested Collection.

| How the midpoint was given | Coincident Marks finished | Substitution then Agreement finished |
| -------------------------- | ------------------------: | -----------------------------------: |
| One midpoint decision      |                     30/48 |                                48/48 |
| Two equivalent equalities  |                      1/48 |                                48/48 |
| Two successive midpoints   |                     10/48 |                                48/48 |

Both controls finished every trial, with no clear timing difference. We also hid
a midpoint in the members of an earlier Collection. The ordinary implementation
checked individual participants of ties against Collection participants and
finished 9/48. A second substitution pass after learning new ties finished
48/48. Looking for individual members inside the earlier Collections up front
also finished 48/48 and was **1.92×** as fast [1.74, 2.19] as the second pass.
That wider search cost time when the midpoint was given directly.

**Keep the original facts for unresolved questions.** Let B occupy $M=(A,C)$.
Can D tie M and $(D,M)$? That would put D at M and therefore on B, which is
forbidden. Deleting B from the problem could accidentally admit that tie. The
shortcut certifies forced conclusions. It only looks for certain coincidences
provable from linear equalities and limits the size of a replacement to 128
leaves.

[Substitution](substitution.py) · [Trials](substitution.csv) ·
[Second pass](resubstitute.py) · [Trials](resubstitute.csv)

### Keeping partial knowledge

A weak arrow records “at most as far.” One strict arrow makes an entire path
strict. With four Entities, transmitting a weak bound into a strict path was
**27.96×** as fast [25.74, 32.12] as transmitting only forced answers. On a
seven-Entity chain with four weak links and one strict link, the weak version
finished 48/48. Hybrid, Linear Elimination and strict-only propagation each
finished 0/48.

A weak path by itself only rules out one preference. In three cases with the
same graph bound, the full answer was respectively a preference or tie, a forced
preference, and a forced tie. Skipping just the preference already ruled out
saved factors of 1.42, 1.85 and 1.34 over Hybrid. Linear Elimination won the
forced tie case. On an open control the extra check cost about 2%.

[Weak paths and controls](weakbench.py) · [Measurements](weakbench.csv)

### When two weak links force a preference

Suppose A ties B and $(A,C)$, and C ties B and $(C,D)$. Then

$$
BA\le BC\le BD.
$$

Could B tie A and D? Both inequalities would have to be equalities. The first
would put B at the midpoint of A and C. The second would put B at the midpoint
of C and D. That would put A and D in the same place. **B must favor A over D.**

The collision test temporarily makes all the intervening distances equal. It
uses the squared-distance equations to prove midpoint positions, then checks
whether the resulting position equations identify distinct Entities. It can also
catch coincident alternatives of a strict preference.

On two links this was **5.37×** as fast [5.12, 6.55] as testing the remaining
answers geometrically. On five links it finished 48/48 against 0/48 for both
controls. When a tie really was possible the check sometimes added work. Failure
to find a collision leaves the question for the solver.

[Collision test](collisions.py) · [Measurements](collisions.csv)

### Disjoint differences

Suppose $(A,C)$ favors $(B,C)$ over $(A,D)$. We can put an arrow from $AB$ to
$CD$ in the graph. This came from an ordinary Collection question. There is no
requirement for the two differences to share an Entity.

We generated answers on 24 Entities by ranking 276 distances with ties. The full
record supplies 275 adjacent comparisons. The sparse version keeps a random
third. We never supply the ranks to the solver.

| Workload                               | Method                        | Linear time / graph time |
| -------------------------------------- | ----------------------------- | -----------------------: |
| One disjoint comparison                | Search                        |       9.23 [8.46, 10.01] |
| 48 questions on the full record        | Closure                       |     14.82 [14.29, 15.31] |
| 48 questions on the sparse record      | Search                        |     13.79 [12.12, 14.75] |
| 48 questions with four-member subjects | Closure and Ordering and Cuts |     33.40 [30.44, 38.65] |

Adding one decision that didn't reduce to a pair order made a failed graph
search inconclusive. Keeping the graph still helped on the full record. On the
sparse record almost every question required Linear Feasibility anyway, so
trying the graph first cost about 12–13%.

We also generated disjoint Collection questions from the **unchanged 34,691
individual decisions** in the [Space AI word record](../#following-chains). Of
7,489 disjoint comparisons with two-step proofs we sampled either 1,000 or
3,000. A separate control sampled two observed distances involving four distinct
words. Only 80 of 48,000 control questions were forced.

| Word questions per trial   | Fastest earlier method | Direct lookup | Earlier time / direct time |
| -------------------------- | ---------------------- | ------------- | -------------------------: |
| 1,000 with two-step proofs | Matching with Search   | Search        |          1.12 [1.09, 1.14] |
| 3,000 with two-step proofs | Ordering and Cuts      | Closure       |          1.14 [1.09, 1.20] |
| 1,000 random               | Matching with Search   | Search        |          1.17 [1.13, 1.20] |

These results are about new questions we constructed. We didn't time the
production Space AI implementation.

[Disjoint decisions](disjoint.py) · [Trials](disjoint.csv) ·
[Word questions](words.py) · [Trials](words.csv)

### When pair ties form a cycle

Suppose $(A,B)$, $(B,C)$ and $(C,A)$ all tie X and Y. What does A think? None of
the individual answers are given, so ordinary Reverse Agreement has nowhere to
start. **A, B and C must each tie X and Y.**

For one fixed pair of individual alternatives X and Y, let $t_i$ be the squared
distance from individual $i$ to X minus the squared distance to Y. The three
ties give $t_A=-t_B$, $t_B=-t_C$ and $t_C=-t_A$. Following those equalities
around the cycle gives $t_A=-t_A$.

The signed graph stores both $t_i$ and $-t_i$ for every subject. A pair favoring
X gives two arrows, from $t_i$ to $-t_j$ and from $t_j$ to $-t_i$. Ties give
arrows in both directions. If no path settles a pair's answer, check the
individual signs too. This solves the whole problem when every subject is an
individual or a pair of individuals disjoint from X and Y, and every decision
and query uses those same alternatives.

With 56 decisions and 40 questions, signed Transitive Closure beat Linear
Feasibility by **62.07×** on odd rings of ties, **66.62×** on even rings and
**78.31×** on alternating strict chains. Every member of an odd ring had to tie.
Every individual question in an even ring was open. For one question signed
Graph Search was faster than computing Closure. When individual answers already
settled every pair by Agreement, ordinary Agreement was **2.47×** as fast as
signed Graph Search. Two-Member Matching would also apply to the two
individual-only controls and wasn't timed here.

[Signed graph and justification](cycles.py) · [Measurements](cycles.csv)

### When the alternatives are Collections

We indexed nested participants by the share each Entity contributes. This lets
us recognize the same alternatives despite regrouping. On 24 questions per
batch, indexed Agreement and Reverse Agreement took the lead when the required
member answers could be found locally.

| Alternatives and evidence                          | Linear time / indexed time |
| -------------------------------------------------- | -------------------------: |
| Four-member alternatives with member answers given |      110.88 [107.2, 117.5] |
| Member answers inferred from partner and pair      |       69.79 [68.44, 72.43] |
| Same alternatives regrouped                        |       68.90 [66.41, 72.81] |
| One Entity shared across subjects and alternatives |       36.73 [35.77, 38.17] |
| Shared Entity, half the questions decided locally  |          1.64 [1.63, 1.66] |
| Shared Entity, no questions decided locally        |          0.96 [0.95, 0.97] |

With ordinary individual alternatives our earlier Agreement implementation was
about six times as fast as this more general index.

[Generalized Agreement](general_agreement.py) ·
[Measurements](general_agreement.csv)

### How much propagation should we do?

We made 48 balanced decisions about 16 subjects, their partners and intermediate
Entities. Two graph steps reveal each partner's preference. Reverse Agreement
then gives each subject's preference. We varied how many of 24 four-member
Collections agreed. All remaining questions allowed all three answers. All
methods that used the graph settled exactly the same questions before calling
Linear Feasibility.

| Answered locally | Linear (ms) | Graph Search then Agreement (ms) | Repeated passes without local triangles (ms) | Full loop (ms) |
| ---------------- | ----------: | -------------------------------: | -------------------------------------------: | -------------: |
| 0 of 24          |        8.92 |                             9.33 |                                        14.74 |          23.97 |
| 6 of 24          |        8.95 |                             7.39 |                                        12.25 |          23.78 |
| 12 of 24         |        8.86 |                             5.43 |                                         9.63 |          24.19 |
| 18 of 24         |        8.82 |                             3.41 |                                         7.05 |          25.48 |
| 24 of 24         |        8.92 |                             0.10 |                                         2.37 |          25.26 |

When all 24 had proofs, a single search stage feeding Agreement was **87.64×**
as fast as Linear [84.35, 90.28]. The full loop kept looking for unbalanced
triples as it learned facts. Skipping that check made it **10.68×** as fast
[10.47, 10.89] on that row. When the partner answers were already given, plain
Agreement was fastest.

[Workload and methods](crossover.py) · [Measurements](crossover.csv)

### Updating previous answers

After a new strict preference, a previously unforced answer set stays the same
if a tie is still possible. If the tie disappears, a preference is forced. When
we started with two answers we already know which preference that is. A new
equality can change the partial information, so we clear the cache of unforced
sets. Forced answers survive every consistent addition.

We appended one decision before each question. All methods kept expanded rows.
On eight-step streams where partial knowledge persisted, rechecking the tie was
**2.25×** as fast [2.21, 2.40] as caching only forced answers. Saving a drawing
that showed the tie and checking new preferences against it gave a further
**1.83×** [1.56, 1.87]. The combined gain over recomputing was **4.16×** [3.90,
4.23]. The saved drawing used exact rational squared distances on four Entities.
If it failed a new check the solver looked for another drawing.

Compared with recomputing, the drawing cache gave factors of 3.15 when a
preference became forced, 2.71 when a tie became forced, and 1.88 on random
repeated questions. On fresh questions saving drawings cost about 9% extra.
Caching forced answers sufficed in the three-Entity control.

[Incremental inference](incremental.py) · [Measurements](incremental.csv)

### Shortest explanations

Graph Search can find an answer without finding the shortest chain. For a
shortest explanation we kept the original decisions, including individual tie
edges, and recorded a path of decision indices.

Ordinary breadth-first search was fastest among the three explanation methods on
a single dense question, a sparse batch and long separate chains. On 128
questions over 9,024 decisions, using Closure to choose a direction and
searching from both ends took 36.15 ms against 64.81 ms for ordinary
breadth-first search, a factor of **1.80** [1.71, 1.92]. Closure alone returned
just the answers in 4.74 ms. Using Closure to prune a one-sided search never won
a workload.

[Shortest chains](shortest.py) · [Measurements](shortest.csv)

## How we checked the results

- The [runner](../combinations/runner.py) discarded one warm-up block, then
  randomized workload and method order in 48 blocks per experiment. Setup and
  all queries were timed. Generation, imports and validation were outside the
  timer. Methods shared inputs and started with fresh indexes. Batches and
  update streams count as one observation each.
- We used separate pinned logical CPUs on one AMD Ryzen 9 9950X running Linux,
  Python 3.13.15 and Z3 4.16.0. Some experiments ran concurrently. Compare
  paired methods within a workload. Many designed examples vary labels,
  orientations and order while keeping the same mathematical problem. Their
  results measure repeatability on those examples.
- [Verification](verify.py) regenerates inputs and schedules and compares the
  returned sets with exact expectations or known witnesses. All methods that
  completed the same question agreed. A timeout provides no answer. Separate
  untimed checks recovered the cases on which all methods timed out, without
  changing their recorded outcomes.
- A [separate check](crosscheck.py) tested both orientations of 9,742 questions.
  These included every legal simple three-Entity question against zero or one
  decision, 1,024 nested cases and 864 four-Entity midpoint cases. Seven
  required relabeling after an initial one-second timeout. All matched the
  independent calculations. The [counterexamples](test_adversarial.py) test
  where stronger shortcuts would give wrong answers.
- The [analysis](compare.py) covers all [planned methods](design.csv) within
  each workload. We used two-sided exact paired sign tests for time and exact
  McNemar tests for completion. Both omit paired ties. Holm adjustment covers
  554 timing comparisons and 247 completion comparisons together. The median
  ratio intervals use order statistics with Bonferroni correction for at least
  95% simultaneous coverage across the timing comparisons. We count setup toward
  every designated 250 ms deadline and charge misses 250 ms. A ratio involving
  misses describes that budgeted cost. It cannot establish an uncapped speedup.
- The study was exploratory. We added workloads as we found new cases to test.
  The [separate confirmation](confirm.py) had one fixed endpoint, deadline
  completion, on 192 fresh cases. It uses its own two-sided test.

[All paired results, including wins, losses, ties, deadlines and adjusted p-values](comparisons.csv)

## Reproduction

Run from the repository root. In each raw CSV the bits 1, 2 and 4 in a digit of
`masks` denote first preference, tie and second preference. An empty field
records a timeout. The statistical comparison needs only the Python standard
library.

```bash
P=ai/inference/experiments/algorithms/propagation
M=ai.inference.experiments.algorithms.propagation
python3 -m "$M.compare" | cmp - "$P/comparisons.csv"
python3 -m "$M.compare" --confirm
uv run --locked --group gcd-search python -m unittest discover -s "$P"
uv run --locked --group gcd-search python -m "$M.crosscheck"
uv run --locked --group gcd-search python -m "$M.verify"
for sample in randomized reroute confirm
do
  uv run --locked --group gcd-search python -m "$M.randomized" "$P/$sample.csv"
done
```

For fresh measurements choose an available CPU and set `SPACE_AI_WORDS` to the
[pinned snapshot](../#following-chains) if it isn't at
`~/projects/space-ai/space/words.csv`. Use a fresh results directory.

```bash
export INFERENCE_RESULTS=$(mktemp -d)
for study in feedback substitution resubstitute weakbench collisions disjoint words general_agreement crossover cycles incremental shortest randomized reroute confirm
do
  taskset -c 8 uv run --locked --group gcd-search python -m "$M.$study"
done
uv run --locked --group gcd-search python -m "$M.verify"
python3 -m "$M.compare" > "$INFERENCE_RESULTS/comparisons.csv"
python3 -m "$M.compare" --confirm
```
