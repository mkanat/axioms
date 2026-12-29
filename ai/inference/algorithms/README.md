# Why the Similarity algorithms work

These notes accompany
[Algorithms for Inferring from Similarity](../../algorithms.md). Assume finitely
many consistent decisions, distinct individual Entities and no bound on the
dimension of a drawing. We use the
[Euclidean Representation Theorem](../../../space/space_from_reason_alone.md#371-the-euclidean-representation-theorem).

## Drawing all the possibilities

Translate one Entity to the origin. The other $n-1$ position vectors span a
space of dimension at most $n-1$. Taking midpoints never leaves this space, even
with nested Collections. A translation, rotation, reflection or common positive
rescaling preserves the result of every comparison.

In the illustrated example we can therefore put A at zero and C at 6. Every
triangle ABC lies in a plane, and we can turn that plane so B lies on or above
the ruler. The semicircle includes both endpoints, so this also covers collinear
positions. No higher-dimensional drawing can give another answer.

An answer is possible exactly when the simultaneous distance conditions have a
real solution. We can square the distances without changing their order. This
makes all the conditions polynomial. For a way to verify either outcome, see
[Section 6 of Proof From Reason Alone](../../../proof/proof_from_reason_alone.md#6-is-there-always-a-finite-proof).

## Why it suffices to test a tie first

Take two drawings satisfying all the recorded decisions. Write $x_i$ and $y_i$
for the positions of Entity $i$ in the two drawings. For $0\le t\le 1$ use the
combined positions

$$
(\sqrt{1-t}\,x_i,\sqrt{t}\,y_i).
$$

Averaging coordinates gives the same formula for every Collection. Each squared
distance is the weighted average of its two previous values, with weights $1-t$
and $t$. The individual Entities remain distinct. Every given equality and
strict preference survives. If the two drawings give opposite preferences on our
question, some intermediate drawing gives a tie.

So if a tie is impossible, consistency guarantees exactly one preference.

Now suppose the first drawing gives a tie on our question. Let the second
drawing satisfy only the recorded equalities. For sufficiently small positive
$t$, all the finitely many strict preferences from the first drawing still hold.
The difference of the squared distances in our question is $t$ times its value
in the second drawing. Thus **every answer allowed by the equalities alone is
possible with the full record once we know a tie is possible**.

This is the reason for the order of the two steps. Dropping the preferences
before testing the tie could lose a forced answer.

## From Collections to squared distances

For $M=(X,Y)$, expanding the squared length of $(X-Z)/2+(Y-Z)/2$ gives

$$
MZ^2 = \tfrac12 XZ^2 + \tfrac12 YZ^2 - \tfrac14 XY^2.
$$

Repeated replacement eventually leaves only squared distances between individual
Entities. If both lists contain the same number of terms with multiplicities,
adding the same constant to every squared distance changes both sums by the same
amount. That's precisely the balance condition.

## Why linear arithmetic suffices for balanced questions

Give each unordered pair of distinct Entities an arbitrary real score $s_{ij}$.
Make a symmetric matrix whose off-diagonal entries are $-s_{ij}/2$ and whose
diagonal entries are all $L$. For sufficiently large $L$ this matrix is positive
definite by strict diagonal dominance, so it is the Gram matrix of independent
vectors. The squared distance between vectors $i$ and $j$ is $2L+s_{ij}$. Thus
every solution of the balanced linear conditions gives a drawing with the same
answers.

After imposing the equalities, the strict inequalities define an open set
relative to the remaining linear space. If both a tie and a preference are
possible, start at a tying solution and move a small distance directly away from
the solution giving the preference. The equalities and strict inequalities still
hold and the new preference is reversed. This explains why the linear algorithm
needs just two strict tests.

The
[simultaneous tie theorem](../../../proof/proof_from_reason_alone.md#5-when-does-linear-arithmetic-suffice)
gives a more general criterion.

## Paths, matching and possible Orderings

With individual decisions each constraint just orders two scores. Contract
equalities. Consistency makes the remaining directed graph acyclic. Two
incomparable vertices can occur in either order or be identified without
creating a strict cycle. Assign ranks in the resulting order and apply the
preceding construction. This proves completeness of the path test. The
reachability table computes the same paths by taking the union of each vertex's
successors and everything reachable from them.

For a balanced question, give each vertex weight equal to its number of copies
on the left minus its number on the right. The weights sum to zero. The
difference of the sums is the weighted sum of the scores.

A set is _upward closed_ if every vertex reachable from a member is also a
member. If such a set has positive weight, increase all its scores by the same
large amount. This preserves the known comparisons and makes the difference
positive. The same argument gives a negative difference from a negative-weight
set.

Conversely, sort any assignment of scores from largest to smallest, keeping ties
together. Starting with the minimum score at every vertex, reconstruct the
assignment by adding each successive gap to the vertices above it. Each such set
is upward closed. The common minimum contributes zero, so a positive difference
requires at least one positive-weight set. Likewise for a negative difference.

Every initial segment of whole groups in the paper's longest-first ordering is
upward closed. Its weight is exactly the running total. A single ordering can
miss some upward-closed sets. That's why seeing just one sign calls for another
test. If every running total is zero, every group has zero weight and the two
sums always agree.

### The remaining test

A full left-to-right matching makes the left sum at most the right sum. If the
matching fails, take the unmatched left copies and follow all alternating paths
as in the paper, after finding a maximum matching. Every reachable right copy
has a matched left partner, or there would be an augmenting path. All those
partners are reachable. There are therefore more reachable left copies than
reachable right copies. Take the upward closure in the original graph of the
differences on those reachable left copies. This includes all those left copies
and no additional right copies. Its weight is positive.

The reverse matching tests for a negative-weight set. This gives exactly the
four outcomes in the paper. The
[weighted matching paper](../../slop/collection_inference.md) gives the full
network construction.

The [ordering implementation](../experiments/algorithms/ideals.py) uses a
minimum cut for the remaining test. Connect a source to positive-weight vertices
with capacities equal to their weights. Connect negative-weight vertices to a
sink with capacities equal to the magnitudes of their weights. From each
positive vertex connect every reachable negative vertex with capacity equal to
the total positive weight. A cut below that total exists exactly when some
upward-closed set has positive weight. Reverse the weights to check the opposite
sign.

## Discarding disconnected decisions

If a group of decisions shares no Entity with the question or the other
decisions, draw it separately and translate it away from everything else. This
extends every drawing of the retained questions without changing any of their
answers. Consistency guarantees that a separate drawing exists.
[Which Decisions Matter?](../../decisions.md#what-can-we-discard-safely)
describes stronger tests.

## Agreement and cancellation

These shortcuts, the linear and coincidence checks and the three-Entity
calculation draw on the
[Space AI inference code](https://github.com/mkanat/space-ai/tree/f2d6e7a50080626c5c8ce443108fed2437f1224b/space/inference).
Here the goal is to recover the entire set of allowed answers.

Fix the two alternatives B and C. The function $f(P)=PB^2-PC^2$ is affine in the
position of P. In particular $2f((A,D))=f(A)+f(D)$. The sign of the sum gives
Agreement, including the case of a zero summand. Subtracting a summand of known
sign from the sum gives the Reverse Agreement cases. Both arguments hold in
every drawing. Iterating them preserves that guarantee.

For Two-Member Matching there are only two bijections between the two lists. The
one matching each member's terms to each other works in a direction precisely
when both members weakly prefer that side. Agreement settles that case,
including a tie. On a miss only the crossing bijection can work in either
direction. The general matching argument applies.

Each participant's row gives its coordinates as a weighted sum of the positions
of the individual Entities. Subtracting the rows gives a displacement. Common
contributions vanish. Negating either displacement preserves its length.
Multiplying both by the same positive factor preserves their comparison. This
also explains why dividing the two rows by different factors would be unsafe.

The
[cancellation experiment](../experiments/algorithms/combinations/cancellation.py)
also recognizes an individual decision after expansion. When the two lists each
have a single distinct term, with equal multiplicity and one shared Entity,
their comparison is exactly an individual Entity question.

## Linear elimination and coincidence

Every drawing gives positive squared distances between distinct Entities. For an
unbalanced decision we cannot in general shift every squared distance by the
same constant. Feasibility with independent positive numbers is therefore only a
necessary condition. Infeasibility rules out an answer. Consistency guarantees
the last remaining answer if two are ruled out.

Substitution preserves solvability. For strict inequalities, a real value exists
between all lower and upper bounds exactly when every lower bound is strictly
below every upper bound. A finite set of bounds on just one side is always
satisfiable. This is Fourier–Motzkin elimination. The
[implementation](../experiments/algorithms/combinations/elimination.py) retains
a variable equal to the difference of the two sums, then eliminates the
distances. The possible signs of that variable give the same linear test for the
three answers at once.

A squared distance that reduces to zero by substitution vanishes in every
drawing satisfying the equalities. If the two alternatives coincide, their
distances from every subject agree. Failure to reduce to zero leaves open the
possibility that the geometry itself forces coincidence.

## Three Entities

Write $x,y,z$ for the three squared distances and scale their sum to one. If $K$
is the triangle's area, Heron's formula gives

$$
16K^2=2xy+2yz+2zx-x^2-y^2-z^2=1-2(x^2+y^2+z^2).
$$

With positive lengths the first expression is nonnegative exactly when the
triangle inequalities hold. Thus we need the closed disk in the plane $x+y+z=1$,
excluding points with a zero coordinate. Its circle represents collinear
drawings. Any nonconstant equality cuts the plane in a line.

When the decisions balance, moving a feasible point toward the center
$(1/3,1/3,1/3)$ preserves all decisions up to but excluding the center. An
unbalanced question has a definite preference at the center, the one with fewer
terms. This preference is therefore attainable. A tie inside the disk allows a
small step away from the center, which reverses that preference while preserving
the decisions. Conversely a point giving the opposite preference would yield an
interior tie by interpolation. This proves the short test even in the presence
of balanced equalities.

For the general test, any equality leaves at most a line to check. Otherwise all
the linear conditions are strict. Any feasible point can be moved slightly into
the disk while keeping those conditions. Suppose the center fails at least one
condition. Pick a point arbitrarily close to the center that strictly violates
one such condition and preserves every condition true at the center. Take the
segment from an interior solution to that point. We may choose the endpoint to
avoid simultaneous first crossings of distinct boundary lines, since there are
finitely many intersections. Duplicate bounds have been removed, and opposite
bounds on the same line cannot admit a strict solution.

At the first crossing, one condition that failed at the center is an equality.
All the others remain strict and the crossing is inside the disk. Conversely,
from any such crossing we can move a short distance to the required side. This
proves the test with one equality at a time. Using the closed disk here could
accept a preference that only touches the circle.

The [implementation](../experiments/algorithms/combinations/triangle.py) checks
the target tie first. With only strict premises an interior tie permits movement
to either side. If the only tie is on the circle, the tie line must be tangent,
since every strict premise holds in a neighborhood of the tying point. The only
possible preference then agrees with the center.

## Extending the graph and finding a shortest explanation

An order between $AB^2$ and $CD^2$ has exactly the same effect on the score
construction above as an order between $AB^2$ and $AC^2$. The shared endpoint
plays no role. Thus we can include every Collection decision that reduces to
such an order or equality. If we omit other conditions, any answer forced by the
graph is still forced in the smaller set of drawings satisfying them all.

Suppose every decision contributes a single comparison. Any subset forcing a
comparison must contain a path in the appropriate direction, by completeness of
the path test. A simple path uses any decision at most once, even when the two
arrows of a tie carry the same decision number. So a shortest path in the
original graph uses the fewest decisions possible.

Breadth-first search visits vertices in order of distance from the start. With
searches at both ends, after completing layers of depths $i$ and $j$ the two
visited sets intersect exactly when a path of length at most $i+j$ exists.
Increasing one depth at a time therefore finds a shortest path at the first
intersection.

## The signed graph for fixed alternatives

For fixed X and Y let $t_i=iX^2-iY^2$. The corresponding difference for the
midpoint of $i$ and $j$ is $(t_i+t_j)/2$. Its sign compares $t_i$ with $-t_j$,
or equivalently $t_j$ with $-t_i$. Every arrow thus has a reflected arrow. Three
pair ties around a triangle identify $t_i$ with $-t_i$, forcing zero.

Contract ties. If the graph has no strict cycle, assign ranks $r$ in a
topological order. Give each signed vertex $v$ the value $r(v)-r(-v)$, using the
rank of its contracted group. Opposite vertices have opposite values, and each
strict arrow increases the value since its reflection also increases rank. Every
such assignment is realizable. Put X and Y at $-1$ and $1$ on the first axis and
put each subject Entity $i$ at first coordinate $t_i/4$. Give each one a private
perpendicular coordinate to keep all Entities distinct. This requires that
neither alternative occur in a subject.

Suppose there is no path either way between $t_i$ and $-t_j$. Try adding
$t_i<-t_j$ and its reflection $t_j<-t_i$. A cycle using just one new arrow would
require a path we already ruled out. A cycle using both requires old paths from
$-t_i$ to $t_i$ and from $-t_j$ to $t_j$. These force both members to have
nonnegative values, which the individual checks detect. The same argument with
signs reversed tests the other preference. If both preferences survive,
interpolation gives the tie as well.

## Combining deductions

Substitution preserves the position of every participant in each original
drawing, including inside nested Collections. Discarding a condition after the
substitution can enlarge the set of drawings. In particular the requirement that
another Entity be distinct from the replaced one may disappear. Thus we can rule
out answers in the simplified problem, but we need the original conditions to
certify the remaining possibilities.

Each drawing restricts to a drawing on any selected triple. For a weak
comparison it satisfies either the strict case or the equality case. Taking the
union over feasible cases therefore retains every actual answer. The same holds
when we discard combinations violating Agreement. A path of weak orders is
strict if any step is strict. If the endpoints tie, every intermediate value
equals them. A collision deduced under this assumption rules out the tie.
Failure to find a collision leaves the question open.

Each step preserves every possible answer. With a fixed finite set of questions,
only finitely many answers can be crossed off. We can stop earlier and test the
remaining answers on the original problem at any point.

## Adding decisions and restarting a search

Adding a consistent decision preserves every forced answer. If we add a
preference and a tie on the question remains possible, the equalities are
unchanged. The tie-first result above gives exactly the old set of answers. A
saved tying drawing satisfying the new decision witnesses this immediately.
Adding an equality can change the set even when a tying drawing survives.

Reordering the Entities permutes the variables and may change which Entity
serves as the origin. Relabeling and translation give corresponding drawings in
both directions. A completed test therefore applies to the original problem. An
interrupted search gives no evidence of impossibility.

The [experiments on combining rules](../experiments/algorithms/propagation/)
include implementations and comparisons with direct tests.
