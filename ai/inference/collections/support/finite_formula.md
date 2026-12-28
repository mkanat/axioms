# A finite formula for the first k simple decisions

The formula here uses only integer arithmetic and signs. The
[reversal formula](reversals.md) lets us omit the search over assignments of
answers. Both are expensive. The [bounds](simple_growth.md) are more useful for
estimates. A simple expression for the exact maximum remains open.

## A dimension shortcut

To test any $h$ answers, even with nesting, take the largest $r$ with
$r(r+1)/2\le h+1$. For each individual pair separately ask for a drawing in at
most $r$ dimensions satisfying all answers and separating that pair. Allow all
other collisions in that test. **The answers are consistent exactly when every
pair passes.** In particular, testing a candidate answer after three given
answers requires only planar drawings in the separate tests, since $h=4$. A
drawing separating several pairs serves for all of them.

Indeed, combine the drawings in perpendicular coordinate spaces. Signed
differences of squared distances add, so all answers survive and every
individual pair is separated.

Conversely start with a realization $X$ of column rank $d$, with the first
individual at zero. The $h$ signed differences and one chosen squared distance
are linear in $XX^T$. If $d>r$, some nonzero symmetric $d$ by $d$ matrix $S$
makes these $h+1$ forms vanish on $XSX^T$, by dimension. Scale and orient $S$ so
its largest absolute eigenvalue is one and $-1$ is an eigenvalue. Now
$X(I+S)X^T$ is positive semidefinite of lower rank and preserves all required
values. Factor and repeat.

## The formula

Use [exactly $n=k+2$ labels](enough.md). Form all questions with three distinct
participants, each an individual or pair, covering at least three labels. Count
reversed alternatives only once. Let $L$ run through all choices of $k$
different questions with all $3^k$ assignments of answers. Let $J$ be the
$3\binom n3$ individual questions.

Use the bit $a(L)$ below, one for consistency and zero otherwise. Put

$$
c_j(L)=\sum_{s=-1}^1 a(L\cup\{(j,s)\}),\qquad p(c)=c(2-c)(3-c)/2.
$$

Then

$$
\boxed{F(k)=\deg_z\sum_L z^{\sum_{j\in J}p(c_j(L))}.}
$$

Indeed $p$ is one at $1$ and zero at $0,2,3$, so an inconsistent list scores
zero, and any other list scores exactly the questions with one possible answer.
The highest power survives since there is no cancellation. Shorter lists can
always be extended by true answers in a realization. The
[construction](simple_growth.md) lets us discard any list as soon as 11
individual questions are undecided.

## Evaluating the bit with finite arithmetic

One can use the [ordinary consistency test](../decisions.md). Here is an
alternative to specify the formula completely without a solver.

For each pair test above use $r$ coordinates per point and fix the first point
at zero. Expand all marks as averages, clearing denominators. Write each tie as
$E=0$ and each strict requirement as $D>0$, including the chosen pair's positive
squared distance. Scaling makes all positive quantities at least one. Introduce
one slack variable per strict test. The pair passes exactly when the following
quartic has a real zero.

$$
P=\sum E^2+\sum_D (D-1-y_D^2)^2.
$$

Take the product of the pair pass bits to obtain $a(L)$.

Let $x$ collect all $m$ variables including the slacks. Put

$$
R=P+t\sum_i x_i^6,\qquad f=Bt-R.
$$

Use rational functions of $B,t$. For each polynomial take the sign of its lowest
nonzero coefficient in $t$, using the leading coefficient in $B$ there. An
identically zero polynomial gives zero. Apply this to numerator and denominator
separately. For finitely many tests this agrees with taking any sufficiently
large fixed positive $B$ and then sufficiently small positive $t$.

Index matrices by the $5^m$ monomials with each exponent at most four. Compute
$M_g$, multiplication by $g$ on this basis, using the reductions

$$
x_i^5\longmapsto -\frac{1}{6t}\frac{\partial P}{\partial x_i}.
$$

These impose the critical point equations of $R$. Each rule lowers degree. When
two rules apply to the same monomial the results agree after replacing both
original factors, which use different variables. Induction on degree gives a
unique remainder. Every polynomial multiple of a critical point equation
therefore reduces to zero.

For basis monomials $u,v$ form the symmetric matrix
$H(g)_{uv}=\operatorname{tr}(M_{guv})$. Write $\sigma$ for the number of
positive squares minus the number of negative squares in diagonalization by
congruence. This uses rational arithmetic and the sign rule above. If every
diagonal entry vanishes, a nonzero off-diagonal entry gives a pivot by adding
its two basis vectors. The pair pass bit is

$$
\boxed{\mathbf{1}\{\sigma(H(f^2))+\sigma(H(f))>0\}.}
$$

### Why this works

For real $B,t$ with $t>0$, the signature of $H(g)$ sums the signs of $g$ over
the distinct real critical points of $R$.

Indeed the multiplication matrices commute and hence triangularize
simultaneously over the complex numbers. Take a common eigenvector by
successively restricting to eigenspaces and repeat on the quotient. Each
diagonal position gives a tuple of entries for multiplication by the variables.
Those tuples satisfy the critical point equations. Every solution occurs, since
evaluation there is a common left eigenvector and a linear combination of the
variables could separate any missing solution from the finite list of tuples.

Thus the quadratic form on a polynomial $q$ is a sum of $g(a)q(a)^2$ over the
tuples $a$, with positive multiplicities. Values at the distinct tuples are
independent subject to complex conjugation. Interpolate in a real linear
combination of variables separating the tuples, then reduce to the basis. Each
real point contributes the sign of $g(a)$. Conjugate nonreal points together
contribute zero since the real part of a nonzero complex multiple of a complex
square has one positive and one negative direction.

The sum of the two signatures therefore counts twice the real critical points
with $R<Bt$. For positive $t$, $R$ tends to infinity at infinity and attains its
minimum at a critical point. If $P$ has a zero $x_*$, choose
$B>\sum_i x_{*,i}^6$ and the minimum is below $Bt$. Conversely, if the bit is
one, fix a sufficiently large $B$. As $t$ decreases to zero, the minimizing
points satisfy

$$
\sum_i x_i^6<B,\qquad 0\le P(x)<Bt.
$$

They have a convergent subsequence whose limit is a real zero of $P$. The fixed
bound matters because a polynomial can approach zero at infinity without ever
vanishing.
