# Simple Collections on nine and ten Entities

Nine Entities need eight simple answers and ten need nine, even for just the
individual Similarity answers. By the
[reduction to two cases](eight.md#reducing-the-search-to-two-cases), a
successful description with $n-2$ answers must either let all the coordinates
vary in the interpolation argument or contain a closed subsystem. The following
two finite checks exclude both possibilities. The
[construction](../support/README.md#how-many-answers-do-simple-collections-save)
with $n-1$ answers forces all three targets.

## When every coordinate can vary

[active.cpp](active.cpp) checks the case where every parameter can be freed. It
uses the same interpolation test as the Python program.

```bash
for n in 9 10
do
  g++ -std=c++17 -O3 -DLABELS=$n -fsanitize=signed-integer-overflow -fno-sanitize-recover=all ai/inference/collections/archive/active.cpp -o /tmp/active
  /tmp/active
done
```

To enumerate possible centers, list the $\binom n4$ outer-pair versus inner-pair
equations in lexicographic order. For any valid center we can build its span by
taking all the equations true at that center in this order and accepting each
that increases the rank. The resulting greedy basis is one of the branches in
the program.

The search keeps a matrix $X$ and a positive denominator $D$ so that every
solution of the current equations has the form $Xg/D$, where $g$ consists of the
remaining free gaps. Initially the rows of $X$ take prefix sums of all the gaps.
To impose $u g=0$, choose a nonzero $u_j$ and change the sign of $u$ if needed
to make $u_j>0$. Eliminate $g_j$. The new denominator is $u_j$ and the remaining
columns become

$$
X'_h=(u_j X_h-u_h X_j)/D.
$$

Here $X_h$ denotes a column. The program checks exact divisibility. We can
discard a branch in any of the following circumstances.

- An imposed equation would require a nonzero row with only one sign to
  annihilate positive gaps, or the new matrix would make some successive
  difference nonpositive for every choice of positive gaps.
- A midpoint equality holds on every column. It would persist to the center.
- The most recently added equation makes an earlier equation true on all columns
  when it was not already true. A greedy basis for any center in this branch
  would have included that earlier equation first.

The code tests a linear combination of the columns to skip impossible identities
quickly. It checks all the columns before concluding an identity holds. With one
free gap remaining, the single column determines the center up to scale. We then
return to **all** the equations true there and try every choice of $n-2$
independent ones for the positive arms.

For the switch test use a square matrix $R$ with rows fixing the two endpoints
and the chosen equations between them. Store $s=|\det R|$ and the columns $C_j$
of $s R^{-1}$. If row i changes by $b$, the determinant ratio is $d/s$ with
$d=s+b C_i$. For a switch we require $d>0$ and the new columns are

$$
C'_j=\frac{d C_j-(b C_j)C_i}{s}.
$$

This follows by multiplication by the new matrix. The last column gives the
ordered line up to a positive factor. The code also uses this update to build
the initial basis from coordinate rows. In this stage it may swap unused rows to
obtain a nonzero pivot, and reverses the common sign of $d$ and the new columns
if $d<0$.

The code checks the range of the projected coordinates and all divisions. Each
switched row has Euclidean norm at most $2+\sqrt6<5$. The remaining rows are
unit coordinate rows or unswitched rows of norm two. Thus determinants and
cofactors have absolute value at most $5^8$.

Expected output

```text
Candidate spans by rank 1 120 4240 53801 223211 236262 43611 264
264 midpoint-free centers
Prefixes 1644 9127 3465 736 132 0 0 0
Candidate spans by rank 1 203 13315 359895 4089806 17461193 22818694 5942096 32722
32722 midpoint-free centers
Prefixes 352130 1615980 893781 313719 35427 3964 0 0 0
```

The prefix counts start with the number of independent choices of positive arms.
Each subsequent count imposes one more question and checks all switches on that
prefix, keeping the remaining parameters at zero.

## Testing the closed subsystem

Here is a separate test for every rank $r$ from 2 to $n-2$. Write $A_i=Q_i-P_i$
and $B_i=R_i-P_i$ for the two arms, with the choices of positive term fixed by
the positive definite combination. Each participant denotes twice its added
coordinate. All $A_i,B_i$ lie in one space of rows of dimension $r$, where the
$A_i$ are a basis. Its kernel contains a strictly increasing labeling. There
must be positive weights $w_i$ such that, for every $x$ outside the kernel,

$$
\sum_i w_i ((A_i x)^2-(B_i x)^2)>0.
$$

The test in [common.cpp](common.cpp) uses the following consequences.

### Which questions can belong to a subsystem?

Group together the participants whose marks agree throughout the kernel. Only
groups with at least three members can contribute a question. Within each group
the supports are disjoint, with pairs nested from the outside in and at most one
singleton.

**A group of $h$ members contributes at most $h-2$ questions.** Its contrasts
span $h-1$ dimensions. If we used $h-1$ questions from the group, their $A_i$
would already span every contrast there. Assign these $A_i$ the displacements
obtained by placing the $h$ marks at the vertices of a regular simplex. Assign
zero to the other $A_i$. Independence lets us solve for $x$ in each coordinate.
Summed over coordinates, each term from the group gives zero and all the
remaining terms are nonpositive. This contradicts positivity.

Every individual used in a group of at least three must occur in some Q.
Otherwise setting just that individual's coordinate to 1 produces a vector
outside the kernel on which every term is nonpositive. Some Q must also be a
singleton. The trace of the combination on all label coordinates is positive,
and the trace of each term before weighting is $\|Q_i\|^2-\|R_i\|^2$ by
disjointness.

### A contraction and a denominator

Choose $r$ independent coordinates complementary to the kernel and write $A,B$
for the resulting square matrices. Set $T=BA^{-1}$. In the coordinates $y=Ax$,
positivity means

$$
\sum_i w_i (Ty)_i^2 < \sum_i w_i y_i^2\qquad (y\ne0).
$$

For $W=\operatorname{diag}(w)$ the matrix $W^{1/2}T W^{-1/2}$ strictly decreases
ordinary lengths. So does every principal submatrix, by extending an input by
zeros and then discarding the omitted outputs. The rows and columns of these
matrices all have length less than 1.

Use successive gaps, choosing the $r$ eliminated gaps as complementary
coordinates. Let $D$ be the least common denominator of all the individual
coordinates as functions of the remaining free gaps, with the first individual
at zero. This $D$ divides the determinant of every basis of integer arm rows in
the same span, restricted to the eliminated gaps. Indeed, solving the equations
of that basis for the eliminated gaps by Cramer's rule uses only its determinant
as denominator. Adding the gaps gives the individual coordinates.

Set $d=|\det A|/D$. Every minor of $T$ is an integer multiple of $1/d$. To see
this, replace the corresponding rows of $A$ by rows of $B$ and multiply on the
right by $A^{-1}$. The ratio of determinants is the minor up to sign. The new
numerator is either zero or divisible by $D$.

The [integer obstruction](lattice.md) proves **$d\ge4$** in every size. For nine
and ten individuals the code only uses $d\ge3$. This checks the cases with $d=3$
independently of the stronger result.

### Testing the remaining possibilities

The program constructs candidate kernels as in the first case, adding both
equations of one triple of coincident marks at a time. It uses the same greedy
rule for newly implied earlier triples. It discards a branch if two labels must
coincide. With two free gaps it also intersects the open intervals of allowable
ratios of the two gaps to test strict order. A kernel is determined by its
implied triples because those triples include its generators. We can therefore
test just one of a reflected pair by comparing the lists of implied triples.
Both branches are still extended.

For each eligible kernel choose an unordered set of $r$ positive arms,
respecting the limit per group and testing independence by elimination. The last
two rows are tested together by a two-by-two determinant on the two remaining
columns. This determinant has magnitude equal to the current pivot scale times
$|\det A|$, by the same elimination formula used for the gaps. Apply the
denominator restriction. For every remaining basis try both choices of judge on
each arm and every third mark in its group. Signs of rows do not change their
squares, so we can keep the orientation of $A$ fixed and adjust the signs of $B$
accordingly.

The scaled row and column length bounds have several useful consequences.

- For every i, $|T_{ii}|<1$ and $\sum_j |T_{ij} T_{ji}|<1$. The latter follows
  by Cauchy-Schwarz on the scaled row and column, since the scaling factors
  cancel in each product.
- Every principal submatrix of $T$ has an ordinary row and column of length less
  than 1. Take a row of maximum weight and a column of minimum weight in that
  submatrix. The code repeatedly removes such a row and the column of the same
  index, checking that it can empty the matrix. It repeats with the transpose.
- For every diagonal sign matrix $S$, the determinants of $I+ST$ and of all its
  principal submatrices must be positive. The matrices $I+tST$ stay invertible
  for $0\leq t\leq1$ by contraction. For a two-by-two test the code uses the
  smaller determinant over the two sign choices for which
  $S_{ii}S_{jj}T_{ij}T_{ji}$ is positive. The other two choices are positive by
  the diagonal bounds.
- Every diagonal entry of every positive power of $ST$ has absolute value
  below 1. The code tests powers through 11 on the survivors.

The computation uses integers throughout. Minors of the arm matrices are bounded
by $2^r$. Each row is a sum of two interval differences in gap coordinates. A
matrix of individual interval differences has minors $0,1,-1$, since in any
chosen columns the nonzero entries of each row are consecutive and of one sign.
Taking column differences reduces to incidence rows. The bound follows by
multilinearity. The same argument gives $4^r$ for signed sums of two arms.

The code stores $dT$ up to a common sign. In elimination of a signed matrix
$d(I+ST)$ the first divisor is $d$, so every intermediate entry is $d$ times a
minor of $I+ST$. These are integers by the row replacement argument applied to
$A+SB$, and have magnitude at most $4^r$. The power test uses 128-bit integers,
since $(r 2^r)^{11}\leq2^{121}$ here.

Run the following, omitting `-fopenmp` for a serial search.

```bash
for n in 9 10
do
  g++ -std=c++17 -O3 -DLABELS=$n -fopenmp -fsanitize=signed-integer-overflow -fno-sanitize-recover=all ai/inference/collections/archive/common.cpp -o /tmp/check-closed
  OMP_NUM_THREADS=6 /tmp/check-closed
done
```

Expected output for nine and ten individuals

```text
rank kernels eligible bases retained options matrices peeled powers unresolved
2 210 0 0 0 0 0 0 0 0
3 45 0 0 0 0 0 0 0 0
4 11633 0 0 0 0 0 0 0 0
5 17761 102 34164 216 216 0 0 0 0
6 47115 604 2070266 18161 14764 1635 1521 0 0
7 11681 555 50406560 797665 539498 187543 163508 4 0
rank kernels eligible bases retained options matrices peeled powers unresolved
2 462 0 0 0 0 0 0 0 0
3 165 0 0 0 0 0 0 0 0
4 60861 0 0 0 0 0 0 0 0
5 140200 450 122160 660 660 0 0 0 0
6 1339241 5271 12712921 99055 80425 8175 7605 0 0
7 1068271 19828 597387890 7256454 4937036 1336520 1172098 20 0
8 396872 13905 12781301925 281117683 159175095 111780051 82894706 700 0
```

The first two counts are generated kernels and those retained after reflection,
grouping and the trace requirement. The next counts are independent positive-arm
bases, bases retained after the denominator test, and those still having enough
possible choices of alternatives. The remaining columns count completed
matrices, survivors of the row and column removals, survivors of the determinant
tests and survivors of the power tests.
