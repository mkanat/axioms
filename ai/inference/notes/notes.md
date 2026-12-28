# Four individual Entities, Part II working notes

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

The central question is how much more we need to know to force all twelve
answers. Exclude Collection questions. Allow arbitrary finite Euclidean
dimension. Reversing the two alternatives gives the same question.

There are 531,441 answer sheets and 3,147 valid ones. Fixing any one question
gives 453 sheets for a tie and 1,347 for each strict answer. A full ordering of
all six differences can contain extra information about disjoint pairs.

## Additional answers needed

Best case means the shortest consistent extension to a unique sheet. Guarantee
means the minimum worst-case number of adaptive questions, with the next
question chosen after seeing each answer. Ranges run over consistent starting
sets of distinct questions, including redundant answers.

| Known      | Best case | Guarantee |
| ---------- | --------- | --------- |
| One tie    | 4         | 7         |
| One strict | 4         | 9         |
| Two        | 3–4       | 5–9       |
| Three      | 2–4       | 2–8       |

| Starting answers    | Best case | Guarantee |
| ------------------- | --------- | --------- |
| A-B-C, A-D-C        | 3         | 5         |
| A-B-C, A-D-B        | 3         | 5         |
| A-B-C, A<D-C        | 3         | 6         |
| A<B-C, A<D-C        | 3         | 8         |
| A<B-C, B<A-C        | 4         | 8         |
| A-B-C, A-D-C, B-A-D | 2         | 2         |

The last row gives AB = BC = CD = AD. Ask A about B and C, and B about A and D.
Any answers suffice. AC and BD have no common Entity, so their direct comparison
is unnecessary. No assumption of a flat quadrilateral.

Five decisions are necessary in total. Treat the six differences as vertices,
joining two when their comparison is known. With fewer than five edges,
components can be ranked in either order. Some question compares two components
because the full comparison graph is connected. Hence its answer is
undetermined.

## Verification

Run counts.py with Python 3 to enumerate weak rankings, project onto the 12
questions and deduplicate. The recursive search minimizes over informative next
questions and takes the minimum or maximum over nonempty branches. A unique
sheet costs zero. The question names in the output put the answering Entity in
the middle. A sign of −1 favors the left.

Run verify.py for an independent enumeration of answer sheets. A sheet is
feasible exactly when there is no cycle of weak inequalities containing a strict
step. Collapse ties and topologically sort. To realize any such ranking, assign
six lengths 1 + epsilon times rank (add the perturbation to 1). For small enough
positive epsilon the Gram matrix based at A stays positive definite by
continuity from a regular tetrahedron. Section 37.1 then supplies a consistent
extension. These computations concern individual Similarity answers only.

## Worst-case guarantee from scratch

minimax.py computes exact adaptive depth on strict comparisons by branching over
both possible orders of two as-yet incomparable differences that share an
Entity, closing transitively and stopping once all required comparisons are
settled. A strict total extension can be realized by perturbing the edge lengths
of a regular simplex. The earlier weak-order search agrees for n = 4. For
starting knowledge with ties, first contract forced equalities and retain the
induced strict partial order.

Ties never worsen the guarantee from scratch. Simulate a strict strategy by
breaking each tie with a single fixed ordering of difference labels. Record real
ties. Each unasked required comparison has a directed path in the queried graph
at termination, or two total extensions would give conflicting answers. A path
means equality iff all its steps were ties. This works because arbitrarily high
dimension is allowed.

For m = n choose 2, at least m! / floor(n/2)^m distinct strict answer sheets
exist. For a given sheet, at each step of reconstructing a total order, the
remaining minima must be disjoint pairs. Binary information bound gives at least
log2(m!) - m log2(floor(n/2)) queries. Independent sorting gives at most
n(n-1)ceil(log2(n-1)), hence Theta(n^2 log n). The worst-case fraction
explicitly asked is Theta(log n / n).

strict.py counts strict answer sheets exactly via inclusion-exclusion over
sources. For n = 5, 542880 sheets imply at least 20 questions. Adding E to four
sorted Entities costs at most eight to insert E into their four lists and five
to sort E's list (two pairs, compare their larger elements, then insert the
remaining smaller element into three positions). That gives a simple upper bound
of 23. A [decision tree search](../heuristic/support/bounds.md) improves the
upper bound to 21. The
[five-Entity verifier](../collections/support/adaptive_five.md) shows that 21 is
optimal with individual questions. Allowing one comparison of disjoint
differences reduces the optimum to 20.

## Collections and Orderings

The [Part III notes](collections.md) extend these results to Collection
questions and to discovering the full Ordering of differences.

## Practical strategies

See [Choosing Which Similarity Questions to Ask](../heuristic/README.md) for the
algorithms and [the experiments](../heuristic/support/experiments.md) for
measurements and reproduction instructions.
