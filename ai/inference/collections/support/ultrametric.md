# When the longest side is always tied

Suppose every triple has at least two equally long longest sides. This is the
**ultrametric** condition. With $m=\binom n2$ and unrestricted finite nesting,
we have exact description costs for this entire family.

- Every full ultrametric Ordering takes **$m-1$ answers** in every realization.
- The corresponding individual sheet takes **$m-c$ answers** in its cheapest
  realization, where $c$ counts the disjoint bottom clusters defined below.

The second lower bound holds for every realization. The upper construction
chooses the separations between clusters. Drawings of the same sheet
[near a regular simplex](lines.md#the-same-answers-can-require-the-maximum) can
still require $m-1$ answers.

## The clusters can be read off the individual answers

At any threshold, group together all pairs whose difference is at most that
threshold. The tied longest side condition makes this relation transitive.
Increasing the threshold therefore builds a tree of clusters, starting at
individual Entities and ending with the entire universe. The children of a
cluster are the groups just before they merge. A **bottom cluster** is a cluster
of at least two Entities whose children are all individuals. These clusters are
disjoint.

For example, if AB and CD are both shorter than all four cross differences and
the cross differences are equal, the bottom clusters are AB and CD. Thus $c=2$,
and the individual answers cost four. Completing the Ordering always costs five.

The smallest cluster containing i and j consists of i, j and every k for which
$ik\leq ij$. This is visible on the individual sheet. Every nonsingleton cluster
arises this way. Thus we can recover the tree without comparing disjoint
differences.

Assign each difference to the smallest cluster containing its endpoints. The
differences assigned to a cluster are exactly the pairs between distinct
children. They all have the same squared length, called the cluster's height.
Equalities among these differences are forced by the individual sheet. Indeed
the graph joining every pair of Entities in different children is connected, so
any two of its edges can be linked by a sequence of edges sharing endpoints.

A parent's height strictly exceeds each nonsingleton child's height. This too is
an individual comparison. Choose two Entities in different children of the
smaller cluster and a third in another child of the parent. These within-cluster
equalities and parent-child comparisons determine the whole individual sheet,
since the clusters of two incident differences are on one branch of the tree.

## Why there is always room to perturb the heights

Every positive ultrametric has a positive definite Gram matrix with one Entity
as origin. Start at the smallest squared length, giving a regular simplex. For
each successive increase in squared length add that increment times the zero-one
vector with ones on pairs at or above the new level. The zero pairs together
with the diagonal form an equivalence relation. Represent each class by a point
of another regular simplex, giving a positive semidefinite Gram matrix for this
increment. Adding all these matrices to the first one preserves positive
definiteness.

This argument still works if some successive levels merge, provided every length
stays positive. In particular the first meeting of two levels is a valid
drawing.

Conversely, if some triple has a unique longest side, the corresponding zero-one
increment has squared lengths $0,0,1$ on a triple. Its Gram matrix fails
positive semidefiniteness. Start at the regular simplex with all other
increments small and positive and grow this increment until the first singular
matrix. All squared lengths remain positive, with their prescribed ranks. Thus a
full Ordering needs all $n-1$ affine dimensions exactly when it is ultrametric.

## The lower bounds

Each supplied answer tests a linear form in the $m$ individual squared lengths,
by expanding squared distances between marks.

For the full Ordering, suppose fewer than $m-1$ answers are supplied. There is a
nonzero change in the squared lengths that preserves all the tested values and
keeps one shortest squared length fixed. If it breaks a required tie, take a
sufficiently small step. The Gram matrix is positive definite, so the new
drawing exists. Otherwise the change is constant on each level. Some successive
gap changes since the shortest level stays fixed. Choose the sign that decreases
that gap and stop when the first gap vanishes. The lengths are still positive
and ultrametric. The supplied answers survive, but the Ordering changes. This
proves necessity, and $m-1$ neighbor comparisons always suffice.

For the individual sheet, preserve one squared length in each of the $c$ bottom
clusters in addition to the supplied values. Fewer than $m-c$ answers leave a
nonzero change. Again a change breaking a required tie works immediately.
Otherwise it changes only cluster heights. Some parent-child gap must change,
since each nonsingleton cluster has a fixed positive bottom height at or below
it. Choose a direction decreasing such a gap and stop at the first parent-child
equality. Heights of unrelated clusters may cross freely. The heights remain
positive and nondecreasing from child to parent, so they still give an
ultrametric. A required individual preference has become a tie.

## How to attain the individual bound

Let $r$ count all nonsingleton clusters. Use $m-r$ ties to equate the
differences assigned to each cluster. For every cluster P above the bottom,
choose one displacement $u_j$ representing the height of each nonsingleton child
j. Choose $v$ between two different children of P.

The vectors $u_j$ are pairwise perpendicular. Given $u_i=A-B$ and $u_j=C-D$, all
four cross distances between the two children are equal. Expanding
$AC^2+BD^2-AD^2-BC^2$ gives $-2u_i\cdot u_j=0$.

Supply one further answer at P,

$$
\|v\|>\left\|\sum_j u_j\right\|.
$$

This is
[one nested comparison](lines.md#a-question-can-test-any-rational-dot-product)
since the difference of the squares is a product of rational displacements.
Neither factor is identically zero. The coefficients of the sum of the $u_j$ add
to zero within each child, while those of $v$ do not. It forces P's height to
exceed the **sum** of its nonsingleton children's heights, hence each of them.
Choose positive heights from the bottom up to satisfy these strict inequalities.
The resulting ultrametric exists by the Gram construction above.

There are $r-c$ such comparisons, giving $(m-r)+(r-c)=m-c$ answers.
