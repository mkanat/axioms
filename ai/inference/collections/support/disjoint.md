# How many disjoint comparisons can a few answers settle?

Consider only comparisons of differences on four distinct individual Entities,
such as AB versus CD. Start without prior knowledge. Permit arbitrary finite
nesting and count every comparison settled, including any supplied directly.

For $n\geq4$ Entities the exact maxima are

| Answers supplied | $n=4$ | $n=5$ |                $n\geq6$ |
| ---------------: | ----: | ----: | ----------------------: |
|                0 |     0 |     0 |                       0 |
|                1 |     2 |     2 |                       2 |
|                2 |     3 |     5 |                       6 |
|         $k\geq3$ |     3 |    15 | $3\binom{\min(n,k+2)}4$ |

For fewer than four Entities there are no such comparisons.

From three answers onward the [equally spaced line](first.md) attains the bound.
The first two rows with positive counts work differently. A single answer can
settle two disjoint comparisons without settling any individual question. Two
answers can give twice the number of disjoint comparisons available on a
four-point line.

## How to attain the small cases

Each vector identity below costs one
[nested tie](lines.md#a-question-can-test-any-rational-dot-product) by requiring
the squared norm of the difference to vanish.

- **One answer.** Require $A+B=C+D$. Then $AC=BD$ and $AD=BC$.
- **Two answers on four labels.** Force four equally spaced points.
- **Two answers on five labels.** Require $C-B=B-A$ and $E-D=B-A$. Then DE
  equals AB and BC and is shorter than AC. Also $AD=BE$ and $BD=CE$. For example
  put A, B, C at $(0,0),(1,0),(2,0)$ and D, E at $(0,1),(1,1)$.
- **Two answers on six labels.** Make $B-A=D-C=F-E$. Each pair of these three
  segments gives two comparisons. For the first two segments we get $AB=CD$ and
  $AC=BD$. Three parallel copies of the same segment realize the construction.

Additional labels can be placed anywhere distinct.

## A counting problem about rows

Use the [common row space](first.md#counting-every-comparison-in-an-ordering)
$U$ of dimension $d\leq k$. Its rows have coefficient sum zero. Every forced
disjoint comparison between AB and CD requires a row of the form

$$
\alpha(e_A-e_B)+\beta(e_C-e_D)\in U,\qquad \alpha\beta\ne0.
$$

Call this a witness. Count a comparison only once even if it has several
witnesses. A single row up to scale can witness at most two of the three
pairings on its support, since the coefficients must be opposite in each pair.

For a geometric interpretation, associate to each label i the point $z_i=e_i+U$
in the quotient by $U$. Their affine dimension is $n-1-d$. The comparison has a
witness exactly when the two segments in these auxiliary points are parallel and
both nonzero, or both have length zero. Different labels can have the same
auxiliary point.

We first prove the bound of 15 for $d\leq3$, including the sharper small cases.
Then a counting argument extends it to every dimension.

## From dimension three to every larger dimension

Choose $d$ pivot columns, so a row is determined by its entries there. Let $N_j$
count witnessed comparisons using exactly $j$ pivot labels among their four
labels. Every witness uses a pivot. There are at most $3\binom d4$ comparisons
with four pivots.

**A fixed triple of pivots can contribute at most six comparisons with one
additional nonpivot.** The nonpivot points are affinely independent, since no
nonzero row can be supported on the nonpivots alone. The additional point must
be in the affine span of the three pivot points. When that span is a line or a
point, at most two nonpivots can occur, each contributing at most three
comparisons. When it is a plane, at most three can occur. In that case the pivot
points are affinely independent, so the dependence on the four labels is unique
up to scale. It gives at most two comparisons per nonpivot. Thus
$N_3\leq6\binom d3$.

For each triple of pivots, restrict $U$ to rows zero on all other pivots. This
is a space of dimension three with at most 15 witnessed comparisons. Summing
over the triples gives

$$
\binom{d-1}{2}N_1+(d-2)N_2+N_3\leq15\binom d3.
$$

Since $\binom{d-1}{2}\geq d-2$ for $d\geq3$, add $(d-3)N_3$ and use the bound on
$N_3$. We obtain

$$
N_1+N_2+N_3\leq \frac{15+6(d-3)}{d-2}\binom d3
=3\binom d2+6\binom d3.
$$

Adding $N_4$ gives $3\binom{d+2}4$ as claimed.

## Checking dimensions one, two and three

Replace $U$ by the span of all witnesses. Its dimension can only decrease, and
we lose no witnessed comparison. Denote the resulting dimension by $r$. Choose a
basis of witnesses, each with exactly four nonzero entries. Discard the zero
columns of this basis matrix. If there are $m$ remaining labels, then $m\leq4r$
and every witness is supported on those labels. For $r=0$ there is nothing to
count. For $r=1$ the single row gives at most two comparisons.

Group proportional columns of the basis matrix together. Regard each group as
one direction in $\mathbb R^r$ and call its multiplicity its weight. A nonzero
linear combination of the rows vanishes on exactly the columns orthogonal to the
vector of combining coefficients. For a witness the total weight of those
columns is $m-4$.

### Dimension two

Four labels give at most three comparisons. With five labels the auxiliary
points have affine dimension two and the planar count below gives at most five
comparisons. If $m\geq6$, a witness must vanish on one direction of weight
$m-4$. There are at most $\lfloor m/(m-4)\rfloor\leq3$ such directions. Each
determines its row up to scale, giving at most six comparisons in total.

### Dimension three

At most five labels give at most $3\binom54=15$ comparisons. Six labels give
auxiliary points of affine dimension two, handled below. Now take
$7\leq m\leq12$, and put $h=m-4$.

A witness vanishes on a plane through the origin containing weight exactly $h$.
If the vanishing columns include two distinct directions, they determine the
plane and hence the row up to scale. Let $L$ count such planes. Otherwise the
vanishing columns are a single direction of weight $h$. Let $P$ count these
directions. Each one determines the four labels in the support, so we need only
show $2L+3P\leq15$.

Let $M$ be the largest weight.

- **$M\geq h$.** A plane counted in $L$ cannot contain that direction. At most
  four labels remain, giving at most six planes. This suffices if $P\leq1$. If
  $P\geq2$, then $P=2$ and at most one label remains outside those two
  directions, giving no such plane.
- **$M=h-1$.** Fix a direction of weight $M$. The other labels have total weight
  five. Each counted plane through the fixed direction must include one more
  direction of weight one. If all five are distinct, there are at most five
  planes through the fixed direction and at most two other planes. Indeed two
  distinct planes containing at least three of the five directions must together
  contain all five, and a third plane can share at most one direction with each.
  If the other weights are $2,1,1,1$, there are at most three planes through the
  fixed direction. Of the others, at most three use the direction of weight two
  and at most one uses only the three singletons. In every remaining partition
  of five there are at most three distinct directions, so at most three planes
  avoiding the fixed direction and at most three through it. Thus $L\leq7$.
- **$M\leq h-2$.** Count unordered pairs of labels on distinct directions within
  each counted plane. Each pair determines just one plane. For $h=3$ each plane
  uses three pairs, giving at most $\binom72/3=7$ planes. For $4\leq h\leq8$
  each plane uses at least $2(h-2)$ pairs. The minimum occurs by concentrating
  the weight as much as possible, into $h-2$ and 2. Thus
  $L\leq\binom{h+4}2/(2(h-2))\leq7$.

This completes the dimension-three count subject to the planar cases.

## Five or six auxiliary points spanning a plane

We need at most five comparisons on five labels and at most fifteen on six.
First assume the points are distinct.

For one direction the points lie on parallel lines with occupancies
$m_1,m_2,\ldots$. The number of segments and the number of disjoint parallel
pairs in that direction are respectively

$$
e=\sum_i\binom{m_i}2,\qquad
q=3\sum_i\binom{m_i}4+
\sum_{i<j}\binom{m_i}2\binom{m_j}2.
$$

For five points, the partitions of five give $q\leq e/2$ except for $3+2$. For
six points, the partitions of six give $q\leq e$ except for $5+1$, $4+2$ and
$3+3$. A single line is excluded by the affine dimension. Summing over the
directions gives the claimed bounds unless one of these exceptions occurs.

In all exceptions there are just two lines. Parallel segments joining the lines
have identical displacements when oriented from the first line to the second.
They correspond to equal positive gaps measured along the two lines. Thus the
counts are

| Occupancies | Pairs on or along the lines | Additional pairs joining the lines, at most |
| ----------- | --------------------------: | ------------------------------------------: |
| $3+2$       |                           3 |                                           2 |
| $5+1$       |                          15 |                                           0 |
| $4+2$       |                           9 |                                           3 |
| $3+3$       |                           9 |                                           5 |

A fixed gap occurs at most $p-1$ times among $p$ points on a line. In the last
row each list of three gaps has multiplicities at most 2 and 1, so there are at
most $2^2+1^2=5$ matches.

### Repeated positions

A quartet of labels all at one position, or split two and two between two
positions, contributes three comparisons. Three labels at one position and a
fourth elsewhere contribute none. A quartet at three distinct positions
contributes two if those positions are collinear, zero otherwise. Four distinct
positions spanning a plane contribute at most two, and none if three are
collinear.

- With just three positions, they must be noncollinear. Only the quartets at one
  or two positions described above contribute. For five labels this gives at
  most three, and for six at most nine.
- With four positions, the multiplicities are $2,1,1,1$ for five labels, or
  $3,1,1,1$ or $2,2,1,1$ for six. If no three positions are collinear, the
  quartets of four distinct positions give at most twice the product of the
  multiplicities. Only $2,2,1,1$ gives three more from two pairs. If three
  positions are collinear, the quartets of four distinct positions give none.
  Only one triple of positions can be collinear. For $2,1,1,1$ it supplies at
  most one quartet, for $3,1,1,1$ at most three, and for $2,2,1,1$ at most four,
  each worth two. Again the last case can have three more from two pairs.
- With five positions and six labels, one position A is repeated. Quartets using
  at most one copy contribute at most twice the five-point bound, hence at most
  ten. Quartets using both require two other positions on a line through A. If
  no such line contains three other positions, at most two pairs of other
  positions work, adding at most four. Otherwise five labels lie on one line and
  the remaining label is off it. Only quartets within the line contribute,
  giving at most fifteen.

This proves the planar bounds even when some auxiliary positions coincide.

## When the disjoint maximum is attained

For $3\leq k\leq n-2$, attaining the disjoint maximum also forces all of those
settled comparisons onto the same $k+2$ labels.

At $k=3$, we need dimension three, since dimension two gives at most six. In the
weighted count with $m\geq7$, equality at 15 would require a direction of weight
$h$ and six counted planes on the remaining four labels. There would have to be
four distinct remaining directions, with each pair defining a different plane.
Each such plane would then contain only weight two, less than $h$.

With six auxiliary points, the repeated-position count can reach 15 only when
five labels lie on a line. In that case every witness is supported on those five
labels. For six distinct points the same conclusion follows unless every
direction has $q=e$. The partitions show this would require three parallel pairs
in every direction. Thus every point sees the same set of five slopes. Orient
the axes so all horizontal coordinates are distinct. Let A and B be the two
leftmost points, A first. For every other point C, the slope of AC lies strictly
between the slopes of AB and BC, because there is no collinear triple. So the
sum of absolute differences from the slope of AB is smaller among the slopes at
A than among those at B. This contradicts identical sets. Hence the witnesses
are confined to five labels, as claimed.

Now suppose $k\geq4$. Equality requires $d=k$, all three pairings on every
quartet of pivots, and all six possible comparisons per triple of pivots with
one nonpivot. All the pivot points must lie on a line. Indeed any quartet
spanning at least a plane has at most one affine dependence up to scale, giving
at most two pairings. The pivots cannot all coincide, as then a triple could use
at most one nonpivot point and contribute at most three comparisons.

Take a pivot triple containing two different points. To attain six, two
nonpivots must lie on that same line. Hence every pivot is an affine combination
of these two nonpivots. The corresponding relations, one per pivot, are
independent in $U$ and form a basis. All witnesses therefore use just these
$k+2$ labels. Equality requires every disjoint comparison among them to be
settled.
