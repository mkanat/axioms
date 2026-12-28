# Three simple decisions on five Entities

**Three simple Collection decisions can settle exactly 25 of the 30 individual
Similarity questions on five Entities.** No number of additional labels can
improve this, since [five labels suffice](enough.md). For example, give these
three answers from the [doubling construction](simple_growth.md).

1. A favors $(B,C)$ over $(A,B)$.
2. $(C,D)$ favors B over $(A,D)$.
3. $(C,E)$ favors D over $(A,E)$.

One realization places A, B, C, D, E at $0,1,-1,3,7$. The construction settles
everything except possibly B versus C at A, A or C versus D at B, and A or C
versus E at D. The upper bound below shows that all five exceptions really must
be open. It applies to all combinations of strict preferences and ties, without
any restriction on the dimension.

## Adding heights

Each question has two factors, the difference and sum of its displacement rows.
Its signed difference of squared distances is their dot product. Choose one
factor per question and set the three selected rows to zero on scalar heights.
Ignore translations, leaving four coordinates. Any resulting height column can
be appended to a drawing at any scale without changing the three given answers.

**To settle at least 25 answers, each of the eight selections must give a line,
and together these lines must span all four coordinates.**

## Independent selections

If a selection is dependent, its height space has dimension at least two. Put
the heights from a basis in separate columns. The five resulting points contain
a noncollinear triangle. Each remaining point forms another noncollinear
triangle with some two of the first three. On any such triangle we can prescribe
two scalar height differences independently by taking a linear combination of
the columns. Thus all three judgments can go either way by appending
sufficiently large heights, losing at least nine answers.

## If the lines fail to span

Write the initial selection as $u_i$ and the unused factors as $v_i$. Initially
hold all selections fixed. Release one fixed index $i$ whenever $v_i$ is nonzero
on some current line. Switching that line at $i$ gives a line with $u_i$
nonzero, adding one dimension. Inductively the lines span the kernel of all
still fixed rows, since this kernel also gains just one dimension per release.

If the lines fail to span, some nonempty group $J$ stays fixed, with both
factors of each member in the span of the $u_j$ for $j\in J$. It has size two or
three. Indeed no legal simple question has proportional factors. Three distinct
marks in coefficient space can be collinear only if they lie on a single
two-label edge of the simplex, which fails Participation. To see this, the
middle mark must contain the union of the endpoint supports.

### Moving a drawing along a line

Here is a general observation for $n=k+2$ labels. Let $t$ span the initial
selected line. Suppose we can make an auxiliary drawing $Y$ with the selected
rows outside $J$ zero, with the tests inside $J$ either zero or matching their
supplied signs, and with some fixed row nonzero. Then **at least $3k$ individual
questions are undecided**.

Indeed, for any vector $w$ we can replace each $Y_i$ by $Y_i+t_iw$. Both factors
inside $J$ annihilate $t$, and the selected zeros outside $J$ survive. Take a
coordinate column $y$ of $Y$ on which a fixed row is nonzero. The points
$(t_i,y_i)$ are not collinear since the same row annihilates both $t$ and the
constant column. There are at least $n-2$ noncollinear triples, by starting with
one triangle and adding one triple per remaining label.

On each such triple, if the three heights differ, either alternative can be
moved onto the judge by a choice of $w$. The other stays elsewhere by
noncollinearity. If two heights agree, those two points stay at a fixed positive
separation while the third moves freely relative to them. Again every judge can
be made to favor either alternative. Append a large copy of the auxiliary
drawing to the original realization to keep all labels distinct and retain all
supplied answers. Each triple gives three undecided questions.

### Applying the observation

If any fixed row is nonzero on the original drawing, prescribe the original
values on all fixed rows and zero on all other selected rows. Independence
allows this coordinate by coordinate. All factors inside $J$ have their original
values because they are combinations of the fixed rows. The observation now
excludes this case.

Otherwise all three marks in every question of $J$ coincide in the original
drawing. Their supports are disjoint, since a shared member would imply a
collision. Project the drawing onto a generic line keeping the five individual
positions distinct. The three participants must be the middle label and the two
pairs formed from the outside in. Thus every question in $J$ uses the same three
participants. Put their marks at the vertices of an equilateral triangle, giving
zero on every test in $J$. This is possible by disjointness. Prescribe the
resulting fixed rows and set all other selected rows to zero as above. Some
fixed row is nonzero since the marks differ, so the observation excludes this
last case too.

## How to disqualify a proposed inference

In the remaining cases the eight lines span all four coordinates. Write
$H_i(x)=(u_i x)(v_i x)$ for each supplied test on a scalar column $x$. The two
factors can be interchanged and rescaled freely in this argument. Consider an
individual test $f(x)=(d x)(c x)$.

First, if the lines exhibit both strict signs for $f$, that question is
undecided. To handle a line on which $f$ vanishes, we use the following stronger
observation.

**If the question is settled, then for one choice of sign and some real
coefficients we have**

$$
P=\pm f+\sum_i\lambda_i H_i\succeq0.
$$

Indeed, orient $f$ so the settled answer is nonnegative. On every auxiliary
drawing giving zero on all three tests, $f$ must be nonnegative. Otherwise
appending a large copy gives a negative answer. In matrix terms,
$\langle f,G\rangle\ge0$ for every positive semidefinite $G$ orthogonal to the
span $L$ of the $H_i$, since we can factor $G$ into a drawing. Here the matrix
of a product of linear forms is its symmetric matrix, and the inner product is
the trace of the product.

The cone of positive semidefinite matrices plus $L$ is closed in this case.
There is a positive definite $G_0$ orthogonal to $L$, obtained by summing $tt^T$
over the spanning selected lines $t$. Thus in any convergent sequence $P_m+L_m$
with $P_m\succeq0$ and $L_m\in L$, the inner products $\langle P_m,G_0\rangle$
stay bounded. They bound the traces of the $P_m$ up to a fixed factor, so the
$P_m$ have a converging subsequence. This proves closure. If the oriented $f$
were outside the cone, separation would give a positive semidefinite $G$
orthogonal to $L$ with $\langle f,G\rangle<0$, a contradiction.

### Two tests using one line

Choose a selection $u_1,u_2,u_3$ and its line $t$. Call index $i$ active when
$v_i t\ne0$. Suppose $dt=0$ and $ct\ne0$, interchanging the individual factors
as needed. Since the selected rows span the annihilator of $t$,

$$
d=\sum_i d_i u_i.
$$

Choose columns $y_j$ with $u_j y_j=1$ and $u_i y_j=0$ for $i\ne j$. The verifier
uses arbitrary nonzero multiples of these columns. Absorb the orientation of $f$
into $c$.

1. **Every index with $d_i\ne0$ must be active.** Indeed $P(t)=0$ implies $Pt=0$
   by positive semidefiniteness. Equating the coefficients of the independent
   $u_i$ in the gradient gives $d_i(ct)+\lambda_i(v_i t)=0$ for every $i$.
2. **For every $i$ with $d_i\ne0$ and every active $j$ with $d_j=0$, we must
   have** $(c y_j)(v_i t)=(v_i y_j)(ct)$. The first calculation gives
   $\lambda_j=0$. Now $P(y_j)=0$, since $d y_j=0$ and only the term with index
   $j$ could contribute. Thus $P y_j=0$. Equating the coefficient of $u_i$ in
   this gradient gives $d_i(c y_j)+\lambda_i(v_i y_j)=0$. Eliminating
   $\lambda_i$ gives the stated identity.

A failed test excludes both orientations, so the individual question is
undecided. In particular, these deductions use no assumption that the actual
drawing lies on a line.

## Finite verification

Run [three_decisions.py](three_decisions.py) with Python 3.12 or later.

```sh
python3 ai/inference/collections/support/three_decisions.py
```

The verifier generates the participants as pairs with repetition allowed, so
$(A,A)$ in the code means the individual A. Each legal question uses three
distinct participants covering at least three labels. Use the difference of the
alternatives as the first factor and twice the judge minus both alternatives as
the other. Divide out common integer factors and orient the first nonzero entry
positively.

The first factors are 10 pair differences, 30 midpoint equations and 15
comparisons of disjoint pair sums. Dependent first rows are already excluded by
the independent selection argument. Permuting the five labels and reordering the
three questions preserves the count. Keep one representative of each independent
triple of first rows.

For each representative, first specify just the set of active indices. It cannot
be empty since then all switches give the same line. The two tests above now
check each proposed second factor separately, before combining choices. Also
compare the initial sign of each individual test with its sign after switching
just that factor. Use signed minors throughout to find the lines, with the first
label at zero.

Each stage drops a case when at least five **distinct** questions are undecided,
or when a selection is dependent. The counts are as follows.

| Stage                                                       | Remaining |
| ----------------------------------------------------------- | --------: |
| Independent first selections up to relabeling               |       279 |
| Completions using second factors passing the separate tests |     2,997 |
| After combining the three sets of witnesses                 |        12 |
| After checking opposite signs on all eight lines            |         1 |
| After applying the two tests on all eight lines             |         0 |

The last candidate illustrates the second test. Its factors, in label order A
through E, are

$$
\begin{aligned}
u_1&=(0,0,1,-2,1), & v_1&=(2,2,-1,-2,-1),\\
u_2&=(0,1,-2,0,1), & v_2&=(0,1,-2,2,-1),\\
u_3&=(1,0,1,0,-2), & v_3&=(1,0,-1,2,-2).
\end{aligned}
$$

Four individual questions already have opposite signs. Select $u_1,u_2,v_3$,
giving $t=(0,4,2,1,0)$. All indices are active. Consider B comparing A and E,
which is outside those four questions. Take $d=A-E=u_1+v_3$ and $c=A+E-2B$,
writing labels for the respective coordinate rows. For $i=1,j=2$ we can use
$y_2=(0,1,0,0,0)$. Then $c y_2=-2$, $v_1 t=4$, $v_1 y_2=2$ and $ct=-8$. The two
products are $-8$ and $-16$. Thus a fifth question is undecided, completing the
proof.
