# How close can simple Collections come to the maximum?

Let $F(k)$ be the largest number of individual Similarity answers settled by
$k\ge1$ answers using only individuals and unnested pairs, starting with no
information. Assume at least $k+2$ labels are available. Write

$$
N(k)=3\binom{k+2}{3}=\frac{k(k+1)(k+2)}2.
$$

The [general upper bound](first.md) is $N(k)$ even with arbitrary nesting. With
simple Collections we get within **ten answers** of it for every $k$.

The [reversal formula](reversals.md) is exact but expensive. Here are bounds we
can evaluate directly.

$$
\begin{aligned}
D(k)&=\begin{cases}
2k-1 & 1\le k\le4,\\
8 & 5\le k\le6,\\
9 & 7\le k\le8,\\
10 & 9\le k\le12,\\
9 & 13\le k\le14,\\
7 & k\ge15,
\end{cases}\\
N(k)-D(k)&\le F(k)\le N(k).
\end{aligned}
$$

**The lower bound is exact for $1\le k\le8$.** For $k\ge9$ optimality is open.
By [adding several Entities together](nine.md) we can leave nine questions open
from thirteen decisions on and just seven from fifteen decisions on.

The first four maxima follow from [one and two decisions](first_two.md),
[three decisions](three_decisions.md) and [four decisions](four_decisions.md).
The [check for five through eight decisions](more_decisions.md) establishes the
next four maxima.

| Decisions | Achievable | $N(k)$ | Gap at most |
| --------: | ---------: | -----: | ----------: |
|         1 |          2 |      3 |           1 |
|         2 |          9 |     12 |           3 |
|         3 |         25 |     30 |           5 |
|         4 |         53 |     60 |           7 |
|         5 |         97 |    105 |           8 |
|         6 |        160 |    168 |           8 |
|         7 |        243 |    252 |           9 |
|         8 |        351 |    360 |           9 |
|         9 |        485 |    495 |          10 |
|        10 |        650 |    660 |          10 |
|        11 |        848 |    858 |          10 |
|        12 |      1,082 |  1,092 |          10 |
|        13 |      1,356 |  1,365 |           9 |
|        14 |      1,671 |  1,680 |           9 |
|        15 |      2,033 |  2,040 |           7 |
|        16 |      2,441 |  2,448 |           7 |
| 17 and up |   $N(k)-7$ | $N(k)$ |           7 |

The first break from $N(k)-(2k-1)$ occurs at **five**. That formula gives 96,
and five decisions can settle 97. One can achieve each of the first five maxima
[without changing any earlier answers](extend_optimum.md). Keeping those five
and adding one answer about an eighth Entity can get us to 159. Reaching 160
requires changing at least one earlier decision.

If we introduce
[one Entity at every step](extend_optimum.md#introducing-one-entity-at-every-step),
the exact maximum is $N(k)-\min\{2k-1,k+3,11\}$. At six, seven and eight
decisions the maxima under this restriction are 159, 242 and 349. From eight
onward a single sequence leaves the same eleven questions open.

A different sequence introduces two new Entities together at its fifth decision.
It leaves only ten questions open from nine decisions onward. At each step
$k\ge10$, one new Collection answer about a new Entity settles **all
$3\binom{k+1}{2}$ individual questions involving it and two earlier Entities**.
The same ten questions among the original eleven Entities remain open. For
example, the tenth decision settles 165 new questions.

To [beat 485](extend_optimum.md#eight-to-nine) with nine decisions on eleven
Entities, every Entity must occur in at least two decisions after cancellations.

## Six answers that settle 160 questions

1. A favors $(B,C)$ over $(A,B)$.
2. $(C,D)$ favors B over $(A,D)$.
3. $(C,E)$ favors D over $(A,E)$.
4. $(C,F)$ favors $(E,G)$ over $(A,F)$.
5. $(C,G)$ favors $(E,H)$ over $(A,G)$.
6. $(C,H)$ favors F over $(A,H)$.

One example puts C, A, B, D and E at $0,1,2,4,8$ and F, G and H at
$-16,-24,-32$. Notice that the fourth answer involves two new labels. If we put
C at zero, the last three answers say approximately that $F-G=E$, $G-H=E$ and
$H=2F$. Together they put F near $-2E$. The error in each of the three equations
has length less than $AC$.

Only eight judgments can remain open.

| Judge | Comparisons left open     |
| ----- | ------------------------- |
| A     | B versus C                |
| B     | A versus D and C versus D |
| D     | A versus E and C versus E |
| F     | A versus H and C versus H |
| G     | F versus H                |

The [calculation below](#how-to-certify-an-individual-answer) covers every
drawing of these eight Entities in any dimension.

## The doubling construction

Use A, C and $x_0=B,x_1,\ldots,x_{k-1}$. For the calculations set A at zero,
write $b,c$ for B and C and put $u=\|c\|$. Start by having A favor $(B,C)$ over
$(A,B)$. This says

$$
\|b+c\|<\|b\|,\qquad b\cdot c<-u^2/2.
$$

In particular $\|b\|>u/2$. For each new $x_{i+1}$, have the judge $(C,x_{i+1})$
favor $x_i$ over $(A,x_{i+1})$. Equivalently, writing $v_i=x_i-c$,

$$
v_{i+1}=2v_i+h_i,\qquad \|h_i\|<u.
$$

Indeed the judge is at distance $u/2$ from $(A,x_{i+1})$ and at distance
$\|h_i\|/2$ from $x_i$. The construction works with all $h_i=0$, for example on
the line $c=-1,b=1$. We will prove the implications for every allowed choice of
the errors, in any dimension.

To get a first uniform bound of 14 we will change the favored alternative to
$(x_i,x_{i-2})$ starting at $i=6$. This changes the recurrence to

$$
v_{i+1}=v_i+v_{i-2}+h_i,\qquad \|h_i\|<u.
$$

Both versions satisfy Participation. We can select C for the judge, A for the
other alternative and $x_i$ for the favored one.

### Why distant points stay in order

Call $g_i=x_{i+1}-x_i$ a gap. In either construction every gap is a positive
multiple of a vector within distance $u$ of $v_0$. Indeed let $a_0=1$ and use
the same recurrence as for $v_i$ with zero errors. By induction
$\|v_i-a_i v_0\|\le(a_i-1)u$. Each gap is either $v_i+h_i$ or $v_{i-2}+h_i$,
which gives the claim.

Now $\|v_0\|^2>\|b\|^2+2u^2>9u^2/4$. The ball around $v_0$ therefore subtends a
half-angle at the origin smaller than $45^\circ$. All gaps have positive dot
products with one another. They also have positive dot products with both $-c$
and $b$, since

$$
v_0\cdot(-c)>3u^2/2,\qquad
v_0\cdot b>\|b\|^2+u^2/2>u\|b\|.
$$

Together with $(-c)\cdot b>0$, this shows that all successive displacements in
the list

$$
C, A, x_0, x_1, \ldots, x_{k-1}
$$

have pairwise positive dot products. For each judge distances increase strictly
as we go farther on either side. We only need to compare an earlier label with a
later one. At A only C versus B can be unresolved. Indeed if $x_1$ exists then

$$
x_1\cdot b>2\|b\|^2+u^2/2-u\|b\|\ge u\|b\|,
$$

so $\|x_1\|>u$.

### At most two missed answers per extension

During doubling, $\|v_i\|>3u/2$ persists, since $\|v_{i+1}\|>2\|v_i\|-u$. For
$j<i$ the vector $x_i-x_j$ is a positive multiple of $v_j+e$ with $\|e\|<u$, by
expanding the doubling recurrence. The projection of $v_j$ onto this direction
has length at least $\sqrt{\|v_j\|^2-u^2}>u$. Projecting $v_i=(x_i-x_j)+v_j$
gives

$$
\|x_i-x_j\|<\|v_i\|-u<\|g_i\|.
$$

Thus $x_i$ favors every earlier $x_j$ over $x_{i+1}$. Moreover, when both steps
use doubling,

$$
\|x_{i+2}-x_i\|>3(\|v_i\|-u)>\|v_i\|.
$$

So every earlier point, even C, is closer than $x_{i+2}$. With doubling
throughout, only A and C versus $x_{i+1}$ at each $x_i$ are left open, besides
the one possible exception at A. This proves the bound $2k-1$.

### An elementary uniform bound of fourteen

Double through $x_6$, then use $g_i=v_{i-2}+h_i$ for $i\ge6$. With the change,
the next point will soon be farther away than the preceding point but closer
than the point two places back. The point two places ahead will be farther than
C.

Here are the details. We may continue the sequence with zero errors if necessary
and restrict the conclusions to the available labels. Write $V=v_4$. Doubling
gives $\|V\|>9u$. Starting at index 4 the same ball argument as before puts
every $g_j$ for $j\ge4$ in a positive multiple of the ball around $V$ of radius
$u$, with multiplier at least one. The same holds for sums of such gaps. Along
the unit direction of any such sum, $V$ has projection at least
$\sqrt{\|V\|^2-u^2}>8u$, so each $g_j$ for $j\ge4$ has projection greater than
$7u$.

Write $X\succ Y$ when $\|X\|>\|Y\|$. For $Y$ a nonempty sum of gaps from index 4
onward, it suffices that $X-Y$ has positive projection along $Y$. In particular
this holds if the difference is $V$ or a gap from index 4 onward, plus an error
of norm at most $7u$.

For $i\ge7$ these identities give the comparisons, with $e_r$ denoting any error
of norm less than $ru$ on each occurrence.

$$
\begin{aligned}
g_i-g_{i-1}&=g_{i-3}+e_2,\\
g_i+g_{i+1}-v_i&=g_{i-3}+e_3,\\
g_{i-2}+g_{i-1}-g_i&=g_{i-5}+e_4\qquad(i\ge9).
\end{aligned}
$$

They follow by replacing each changed gap by $v_{j-2}+h_j$ and using the
recurrence. For the second comparison $v_i$ itself is in a positive multiple of
the same ball, so the projection argument applies there too. Thus from $i=9$
onward every comparison at $x_i$ is decided.

For the transition, the following table gives the remaining comparisons. The
middle column lists the gaps to sum on each side of $\succ$. The last column
gives their vector difference, from the two recurrences.

| Judge | Comparison             | Difference  |
| ----- | ---------------------- | ----------- |
| $x_5$ | $g_5+g_6\succ v_5$     | $V+e_2$     |
| $x_6$ | $g_5\succ g_6$         | $V+e_3$     |
| $x_6$ | $g_6+g_7\succ g_5$     | $V+e_5$     |
| $x_6$ | $g_6+g_7+g_8\succ v_6$ | $V+v_5+e_3$ |
| $x_7$ | $g_5+g_6\succ g_7$     | $V+e_3$     |
| $x_8$ | $g_8\succ g_6+g_7$     | $V+e_5$     |
| $x_8$ | $g_5+g_6+g_7\succ g_8$ | $V+e_5$     |

At $x_6$ we also need $g_3+g_4+g_5\succ g_6+g_7$. Put $W=v_3$, $a=h_3$,
$b'=h_4$. Then $\|W\|>5u$. The two vectors are

$$
7W+4a+2b'+h_5,\qquad 6W+3a+b'+h_6+h_7.
$$

Putting $T=6W+3a+b'$ gives

$$
\|7W+4a+2b'\|-\|T\| \ge \|T\|/6-\|a\|/2-5\|b'\|/6>\|W\|-2u>3u.
$$

This absorbs all three remaining errors. Thus at $x_6$ only $x_8$ versus $x_4$
is left open. At $x_7$ the next point falls between the first and second
preceding distances, and at $x_8$ between the second and third. This leaves at
most one missed answer at A, two each at $x_0$ through $x_5$, and one at $x_6$,
for a total of 14.

## Improving the construction with simultaneous decisions

Keep the first decision, A favoring $(B,C)$ over $(A,B)$. Translate and rescale
so C is at zero and A is at the unit vector $e$. Write $v_0$ for B as before.
The first decision gives $v_0\cdot e>3/2$.

When we write $Z=X+Y+h$, the decision is that $(C,Z)$ favors $(X,Y)$ over
$(A,Z)$, using positions for labels. When $X=Y$ use the individual instead of a
pair. For $Z=X+Y-e+h$ interchange A and C. Each $h$ denotes a fresh error vector
of norm less than one, as follows by doubling the distances between the
midpoints. We can reverse the sign of any error without changing its bound.

Start with $d$ doublings $v_{j+1}=2v_j+h$ to get D, E and so on. For five
decisions take $d=3$ and finish with G at $v_2+v_3-e+h$.

For six through eight, place the next $p$ labels at $-w_0,\ldots,-w_{p-1}$ on
the other side of C. Use the following simultaneous conditions.

$$
w_{i+1}=w_i+v_{j_i}+h_i\quad (0\le i<p-1),\qquad
w_{p-1}=2w_0+h_*.
$$

The first kind of condition uses $-w_i=v_{j_i}+(-w_{i+1})+h_i$. The last
condition doubles the first negative position. Together they set
$w_0=\sum_i(v_{j_i}+h_i)-h_*$, so the positions are explicit.

| Decisions | $d$ | $p$ | Indices $j_i$ |
| --------- | --: | --: | ------------- |
| 6         |   2 |   3 | $2,2$         |
| 7         |   2 |   4 | $2,2,2$       |
| 8         |   3 |   4 | $2,3,2$       |

For these constructions take $v_0=2e$ and all errors zero to see consistency.

### A construction that continues from nine decisions

Start with three doublings to get D, E, F. Require five further decisions, each
expressed in the same notation as before.

$$
\begin{aligned}
F&=H+G-e+h,\\
I&=H+E+h,\\
J&=I+F+h,\\
K&=J+E+h,\\
H&=G+K+h.
\end{aligned}
$$

First compute the gaps $I-H,J-I,K-J$ and add them to get $K-H$. The last
equation gives $G=-(K-H)+h$. The first equation then gives $H$, and the gaps
give I, J, K. These nine decisions leave at most ten individual judgments open.
**We can keep adding one Entity and one decision without adding any more open
judgments.**

For a tenth decision take $G=L+J-e+h$ and for an eleventh take $L=M+K+h$. The
twelfth uses a different comparison. **$(I,J)$ favors $(M,N)$ over $(H,K)$.**
Notice that $I-H$ and $K-J$ are each within one of $E$. Consequently

$$
\|M+N-I-J\|<\|H+K-I-J\|<2.
$$

We may write $N=I+J-M+2h$. Treating this $h$ as independent, like the earlier
ones, enlarges the set of drawings to check.

For the next four decisions use

$$
N=O+M+h,\quad P=O+F+h,\quad Q=P+N+h,\quad R=Q+H+h.
$$

Now put $x_0=P,x_1=Q,x_2=R$ and repeat one instruction for $i\ge2$.

$$
x_{i+1}=x_i+x_{i-2}+h_i.
$$

Stop when we have $k$ decisions. For a realization on a line take $v_0=2e$ and
set every error to zero except the one in $I=H+E+h$, where we take $h=e/2$. This
makes the two alternatives in the twelfth decision distinct. From P onward all
positions are positive and strictly increasing. The verifier checks the earlier
labels and all the decisions through Z directly.

## How to certify an individual answer

Every displacement is an integer combination of $v_0,e,h_0,h_1,\ldots$. We will
compare the lengths of $X=r v_0+X'$ and $Y=s v_0+Y'$, where the primed parts
omit $v_0$. Change signs and exchange the displacements as needed so that
$r\ge s\ge0$.

If $r=s>0$, one easy case is when $X-Y$ is a positive multiple of $e$. Then $X$
is longer if the projection of $X+Y$ onto $e$ is positive. To certify that,
bound $v_0\cdot e$ below by $3/2$ and each error projection in absolute value by
one.

If $r>s$, put

$$
D=r^2-s^2,\qquad c=rX'-sY',\qquad d=rY'-sX'.
$$

By completing the square,

$$
D(\|X\|^2-\|Y\|^2)=\|D v_0+c\|^2-\|d\|^2.
$$

Use subscripts $e,i$ for coefficients of $e,h_i$ in $c,d$. We have
$\|D v_0+c\|>3D/2+c\cdot e$. Thus it suffices to check that for every unit
vector $z$,

$$
3D+2c_e\ge 2d_e q+2\sum_i\|c_i e-d_i z\|,
\qquad q=e\cdot z.
$$

Indeed this bounds $2(d\cdot z-c\cdot e)$ by $3D$. A quick sufficient test is to
replace each norm by $|c_i|+|d_i|$ and $d_e q$ by $|d_e|$.

For a sharper test choose positive rational numbers $w_i$ and use

$$
2\|c_i e-d_i z\|\le w_i+\frac{c_i^2+d_i^2-2c_i d_i q}{w_i}.
$$

The right side is affine in $q$, so it suffices to check the resulting bound at
$q=1$ and $q=-1$. The [verifier](simple_growth.py) tries the norms at $q=0$ and
$q=1$ rounded down to hundredths. It also tries $q=7/8$ and $q=3/4$ for the
[later constructions](nine.md). It skips zero terms and uses only valid positive
weights. All comparisons use exact rational arithmetic.

Run `python3 ai/inference/collections/support/simple_growth.py`. The output
gives the number of decisions, the number of judgments left unchecked, and those
judgments with the judge in the middle. Here are selected lines.

```text
5 8 CAB CBD ABD CDE ADE CEF AEF EFG
6 8 CAB CBD ABD CDE ADE CFH AFH FGH
7 9 CAB CBD ABD CDE ADE CFI AFI FGH GHI
8 9 CAB CBD ABD CDE ADE CEF AEF CGJ AGJ
9 10 CAB CBD ABD CDE ADE CEF AEF GEH GFI FHK
24 10 CAB CBD ABD CDE ADE CEF AEF GEH GFI FHK
```

This proves the bounds through twenty-four decisions. From nine onward the same
ten judgments are left unchecked. All ten have their judge between the other two
in the example on a line.

## Can the ten open questions really go either way?

Yes. This establishes the exact count **for this construction**. It leaves open
the possibility that a different construction could settle more.

Fix C and A, then vary B's height $t$ in the plane. Keep all the errors in the
construction fixed. **Every one of the ten open questions reverses between $t=5$
and $t=-30$.**

| Entity |        Position |
| ------ | --------------: |
| C      |         $(0,0)$ |
| A      |         $(9,0)$ |
| B      |        $(14,t)$ |
| D      |     $(20,2t-4)$ |
| E      |    $(32,4t-12)$ |
| F      |    $(56,8t-28)$ |
| G      | $(-128,48-16t)$ |
| H      |  $(199,24t-70)$ |
| I      |  $(239,28t-78)$ |
| J      | $(295,36t-106)$ |
| K      | $(327,40t-118)$ |

The first answer holds because $14>3\cdot9/2$. In the three doublings the error
is $(-8,-4)$. In the equations for $F=H+G-A+h$ and $I=H+E+h$ the errors are
$(-6,-6)$ and $(8,4)$. Each has length less than $AC=9$. The remaining errors
are zero. Thus every supplied decision holds throughout.

Write $XYZ$ for the question at Y comparing X with Z. For example,
$EF^2-EA^2=159-32t$. At $t=5$ E favors F by just one unit of squared distance.
At $t=159/32$ E gives a tie and below it E favors A. On a line E would always
favor A, since $F=2E+h$ with $\|h\|<\|A\|$ and $E>A>0$ gives $F-E>E-A$. The same
issue occurs at B and D.

In the order $CAB,CBD,ABD,CDE,ADE,CEF,AEF,GEH,GFI,FHK$, the values of
$YZ^2-XY^2$ at $t=5$ and $t=-30$ respectively are

$$
\begin{aligned}
&-31,\ -184,\ -13,\ -288,\ -9,\ -496,\ -1,\ 2453,\ 197,\ -4485,\\
&844,\ 96,\ 267,\ 272,\ 551,\ 624,\ 1119,\ -347,\ -211483,\ 2235.
\end{aligned}
$$

The drawings extend to every longer prefix with all later errors zero. The
twelfth decision holds strictly because $I-H-(K-J)=(8,4)$. The
[verifier](simple_growth.py) checks all the decisions through Z, the ten sign
reversals and distinctness of the horizontal coordinates. From P on, those
coordinates are positive and strictly increasing by the recurrence. Since the
distances vary continuously, a tie is also possible for each question.

## Why no further judgments are lost

It remains to prove that the repeatable instruction continues to work. There are
two issues. A new point on the right must see all earlier points in order, and
an earlier judge must be able to compare it with points on the left.

### Keeping the order

Through R the order in the example is

$$
M,L,G,C,A,B,D,E,F,H,I,J,K,N,O,P,Q,R.
$$

On either side of each judge distances increase strictly as we move through this
order away from that judge. Indeed the finite check settles all these
comparisons and the example gives their signs.

Put $t=\|F\|>5$, using the first three doublings. The following bounds come from
substituting the expressions for the positions and summing the absolute
coefficients of $e$ and the errors. The verifier checks these too.

| Position $y$ |     $a$ | Bound on $\|y-aF\|$ |
| ------------ | ------: | ------------------: |
| M            | $-11.5$ |              $26.5$ |
| P            |    $32$ |                $75$ |
| Q            |  $51.5$ |             $122.5$ |
| R            |  $54.5$ |             $130.5$ |

Write $a_i$ for the coefficients starting at P and put $a_{i+1}=a_i+a_{i-2}$ for
$i\ge2$. The last three bounds imply

$$
\|x_i-a_i F\|\le 2.5a_i-1.
$$

The recurrence preserves this bound. Thus $x_i$ and every new gap
$g_i=x_{i+1}-x_i=x_{i-2}+h_i$ for $i\ge2$ lie in positive multiples of the ball
of radius $2.5$ around $F$. The multipliers are $a_i$ and $a_{i-2}$
respectively. Along any direction in this cone, the projection of $F$ is at
least $\sqrt{t^2-2.5^2}$ by the angle of the tangent to the ball. So the
projection of a vector with multiplier $a$ is at least

$$
a\,b(t),\qquad b(t)=\sqrt{t^2-2.5^2}-2.5>1.8.
$$

In particular the new gaps have pairwise positive dot products.

Each new gap also has positive dot product with every successive displacement
$d$ in the list through R. To see this, for $y=P,Q,R$ the same finite
calculation as above verifies

$$
\|y+h+d\|>\|y+h-d\|\qquad(\|h\|\le1).
$$

The test permits a closed ball since the strict inequality comes from
$v_0\cdot e>3/2$. Taking $h$ opposite to $d$ gives $y\cdot d>\|d\|$. The
recurrence preserves this inequality and hence $g_i\cdot d>0$.

It follows by adding displacements that distances on either side of every judge
continue to increase. At an old judge, adding a new gap to a rightward
displacement increases its length. At a new judge, the squared distance
difference for any two earlier labels increases in favor of the one farther to
the right as the judge moves right.

### Comparing opposite sides

For $i\ge8$ substitute $g_j=x_{j-2}+h_j$. Denote an error of norm less than $r$
by $E_r$, separately at each occurrence.

$$
\begin{aligned}
g_i-g_{i-1}&=g_{i-3}+E_2,\\
g_{i-2}+g_{i-1}-g_i&=g_{i-5}+E_4,\\
g_i+g_{i+1}-x_i&=g_{i-3}+E_3.
\end{aligned}
$$

Project each difference along the vector being subtracted. In the first two
lines the right-hand gap has multiplier at least $32$, so its projection exceeds
the error. Hence at $x_i$ the next point on the right is farther than the
preceding point and nearer than the point two places back.

In the third line the multiplier is at least $51.5$. The projection exceeds

$$
51.5 b(t)-3>18t-3>11.5t+26.5\ge\|M\|.
$$

Here $t>5$ gives $b(t)>(\sqrt{3}-1)t/2>0.35t$. Thus $x_{i+2}$ is farther from
$x_i$ than even M is. This decides all remaining comparisons at $x_i$.

At $i=8$ this last comparison puts $x_{10}$ beyond M in distance. Moving the
judge left decreases its distance to M and increases its distance to $x_{10}$.
So at every earlier judge, $x_{10}$ and all subsequent points are farther than
every point on the left. The finite check reaches $x_{10}$, covering all earlier
comparisons. Every finite prefix inherits these conclusions, since the
recurrence can always be continued with zero errors.
