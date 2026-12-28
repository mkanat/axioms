# How few individual judgments can force a phrase choice?

Let $X$ choose between $Y$ and $Z$. The three groups are disjoint and each is a
balanced binary tree of
[Collections](../../../../../../space/space_from_reason_alone.md#26-collections-of-collections).
Let $h$ be the number of individuals in $X$ and $k$ the number in each
alternative. Both are powers of two. At least one participant is a Collection.

Suppose
[we control the answers](../../../../../inference.md#we-control-the-answers). We
can give only ordinary Similarity judgments between **three individual
Entities**. What is the minimum number that forces our chosen answer for $X$ in
every drawing consistent with them?

| Size of $X$ |   Two individuals | Two pairs | Two groups of four | Two groups of eight |
| ----------: | ----------------: | --------: | -----------------: | ------------------: |
|           1 | Ordinary question |         4 |                 15 |                  61 |
|           2 |                 2 |         5 |                 17 |                  65 |
|           4 |                 4 |        10 |                 22 |                  74 |
|           8 |                 8 |        18 |                 44 |                  92 |

The minimum is the same for a left answer, a right answer or a tie. It is

$$
N(h,k)=hk+k(k-1)-
\begin{cases}
\lfloor h(k-1)/2\rfloor & h\leq k,\\
0 & h>k.
\end{cases}
$$

A particular model can require more answers, or its individual answers may
[leave the choice open](forcing.md#even-a-complete-ordering-can-leave-it-open).
Allowing Collection questions among the premises also changes the problem.

## The simplest proof for equal sizes

For three groups of $k$ individuals each, the
[comparison of the means](forcing.md#the-general-test) has $t=k^2+\binom{k}{2}$
terms on each side. All $2t$ distances are distinct. Every one must participate
in a chain to its partner, so each must appear in some premise. An individual
answer mentions only two distances. Hence we need at least $t$ answers.

Label the individuals $X_i,Y_i,Z_i$. Match the following distances.

- For $i\leq j$, match $X_iZ_j$ with $X_iY_j$.
- For $i>j$, match $X_iZ_j$ with $Z_iZ_j$ and $Y_iY_j$ with $X_iY_j$.

Every match shares an individual, and each distance occurs once. Set every
comparison to the desired strict direction, or make all of them ties. The
comparisons are consistent because the matches use disjoint distance variables.
The [drawing argument](forcing.md#why-a-failed-matching-proves-something)
realizes them. This proves $N(k,k)=k(3k-1)/2$.

## A lower bound for all the sizes

Write $u=\binom{k}{2}$. Multiply the difference of squared distances by $hk^2$.
This leaves $2hk$ **cross distances**, from $X$ to $Y$ or $Z$, of weight $k$
each. It also leaves $2u$ **internal distances**, within $Y$ or within $Z$, of
weight $h$ each.

Draw one vertex per distance variable and one link per supplied comparison.
Count the $c$ connected components containing terms of our expression. Let $a$
count any other vertices in these components. We need at least

$$
2hk+2u+a-c
$$

links to connect them. By the [matching test](forcing.md), each component must
have the same positive and negative weight. Partners cannot be in different
components.

Charge each component one unit for each extra vertex and half a unit for each
cross distance in it. There are $a+hk$ units available. Who can get less than
one unit?

- A component without cross distances or extra vertices cannot work. It would
  need internal distances in both $Y$ and $Z$ to balance the weights. These two
  sets have no common individual to make a link.
- A component with **one** cross distance and no extra vertices collects only
  half a unit. If its cross distance runs from $X$ to $Y$, all its internal
  distances must be in $Y$. Balancing the weights requires exactly $k/h$ of
  them. The same argument holds for $Z$.

Thus when $h>k$ we have $c\leq a+hk$. Otherwise there can be at most
$\lfloor uh/k\rfloor$ of the second kind on each side. Counting the half units
missing gives $c\leq a+hk+\lfloor uh/k\rfloor$. Substituting proves the lower
bound, even if we may use other individuals in the premises.

## Reaching the bound

Here is a construction for forcing $Y$. Reverse all strict answers for $Z$ or
tie every comparison for equality.

Start with $hk$ comparisons $X_iY_j<X_iZ_j$. Each internal distance in $Y$ needs
to exceed its counterpart in $Z$. The two distances are disjoint, but two links
suffice,

$$
Z_a Z_b < Y_a Z_b < Y_a Y_b .
$$

This takes $hk+2u$ answers. It settles the case $h>k$.

For $h\leq k$, put $q=k/h$. The saving comes from grouping $q$ internal
distances on each side. Suppose the $q$ pairs of indices form a connected graph
containing $j$. Use one $X_iY_j$ as a lower bound on all $q$ internal distances
in $Y$. A chain that branches can do this in $q$ links. First compare an
internal distance touching $j$, then keep comparing a new one to an earlier one
sharing an individual. Do the reverse in $Z$, using $X_iZ_j$ as an upper bound.
The cross distance has exactly $q$ times the weight of each internal one. These
$2q$ links replace the $2q$ internal links **and** the comparison between the
two cross distances. We save one answer per group.

All that remains is to form $\lfloor u/q\rfloor$ such groups without reusing any
distances.

- **For $h\geq2$**, arrange $k-1$ indices in a circle. From each index $j$ take
  its pairs with the next $(k-2)/2$ indices and with the one index outside the
  circle. This assigns every pair once. Split the $k/2$ pairs at $j$ into $h/2$
  groups of $q$, using a different $X_i$ for each group.
- **For $h=1$**, put $k=2s$. For each $j=0,\ldots,s-1$ take the path
  $j,j-1,j+1,j-2,j+2,\ldots,j-s$ modulo $k$. Each visits all indices.
  Neighboring sums modulo $k$ alternate between $2j-1$ and $2j$, so the paths
  share no edges. Their $s(k-1)$ edges exhaust the pairs. Give each of the first
  $s-1$ paths a different extra edge from the last path. Each resulting group is
  connected with exactly $k$ edges. Use $j$ as its attachment index. This gives
  $s-1=\lfloor u/k\rfloor$ groups.

Keep the initial comparisons for the remaining distances. The links within each
component form a tree, so none of the chosen answers conflict.
[`shortest`](forcing.py) constructs such a description.
[The tests](test_forcing.py) check all three target answers for every
combination of sizes up to eight, then remove each premise in turn and verify
that the conclusion becomes open.
