# What does one known Collection answer save?

Suppose one answer is given. We want to choose as few **additional** answers as
possible. We can choose the universe and use arbitrary nesting from here on.
Only the first question is required to be simple. Its participants can be
individuals or pairs of individuals.

**The one answer either saves one decision or saves nothing.** That is, we need
either $n-3$ or $n-2$ more. There are two ways to earn the saving.

1. **All three marks can coincide.** The answer must be a tie, the three
   supports must be pairwise disjoint and there can be at most one individual
   among the participants. This saves one decision even for the entire shape.
2. **The judge and the favored alternative are disjoint pairs.** The third
   participant can be anything except an individual belonging to the favored
   pair. On a tie we can use either alternative as the favored one. This saves
   one decision for the individual Similarity answers.

For the full Ordering or the exact shape only the first rule counts. For the
individual answers either rule suffices.

For example, suppose $(A,B)$ favors $(C,D)$ over A. One more answer can force
all twelve individual answers, but two more are needed for the Ordering. If we
replace A by C, even the individual answers take two more.

Among four Entities there are [195 distinct simple tests](../decisions.md),
giving 585 possible starting answers. Exactly **36** of those answers allow one
more to force the individual answers. None allow one more to force the Ordering.

## Why a strict answer has to go the right way

Here is an observation that also applies when **all** the questions use
arbitrary nesting. Suppose $n-2$ answers force the individual answers. Write
$P,Q,R$ for the judge and the two alternatives in a particular question. Use the
orientation of the
[positive definite combination](../archive/eight.md#what-happens-if-we-bring-the-endpoints-together),
so its form is

$$
H(X)=\|aX\|^2-\|bX\|^2,\qquad a=P-Q,\quad b=P-R.
$$

Use the same units for all the contributions. The argument in that section only
needs two linear factors per question.

**Every strict answer favors Q.** On the space $W$ of heights with both
endpoints at zero, set one factor of each of the other $n-3$ questions to zero.
This leaves a nonzero height vector. On it only $H$ can contribute to the
positive definite combination, so $H>0$. If the supplied answer were positive we
could append a large multiple of these heights to any drawing. All answers would
survive, but the first endpoint would favor the last endpoint over an interior
point. This contradicts the common order.

### A question whose two factors vanish on every selected line

Consider the [closed subsystem](../archive/eight.md#which-equations-can-vary) J
left when we have freed as many parameters as possible. Its two arms per
question vanish on every selected line. Conversely if both arms vanish on every
such line then the question belongs to J, since the lines span all the other
coordinates.

**Every question in J must have all three marks coincident in every drawing
giving the supplied answers.** To see this, start with such a drawing $X$. For
every question outside J choose one factor. Make a second drawing $Y$ in which
all the chosen factors vanish and both arms of each question in J have exactly
their values on $X$. In addition make the two endpoints of $Y$ coincide.

This is possible one coordinate at a time. On $W$ the equations setting the
chosen factors outside J and prescribing the positive arms $a_j$ inside J form
an invertible system by
[interpolation](../archive/eight.md#interpolating-between-the-two-factors). Each
$b_j$ inside J is a linear combination of the $a_j$ there, so it takes its
prescribed value as well.

Appending a multiple of $Y$ preserves all supplied answers. Again both endpoints
coincide in $Y$, so $Y$ must be constant. This proves the claim. In particular a
question in J must be a tie.

## Why these are the only two ways

Now specialize just the known question to simple participants. If it is in J,
the first rule follows. Two distinct simple participants cannot have both a
shared label and a shared mark, since subtracting the common contribution would
identify two individuals. Two individuals cannot have coincident marks either.

Otherwise at the
[center](../archive/eight.md#interpolating-between-the-two-factors) P and Q
still have equal marks. Neither can be a singleton. A midpoint relation at the
center holds on every selected line, by the common order and agreement of all
individual preferences. This would make $a$ and hence $b$ vanish on all of them.
Thus P and Q must be disjoint pairs. For a full Ordering even this is
impossible. The coincidence of two pair marks gives equal disjoint lengths on
the ordered line, so the
[same argument](../archive/README.md#the-ordering-target-at-the-minimum) applies
to them.

For the individual target, write $P=(A,B)$ and $Q=(C,D)$. Could R be C? There
are two selected lines, differing only at this question, on which its two
factors vanish in turn, with the other factor nonzero. Indeed start at any
selection where the two arms do not both vanish and switch this row.
Independence of every row selection ensures the two lines are different.

On the first we have $C=D$. On the second $2A+2B=3C+D$ with $C\ne D$. Therefore
the midpoint of A and B is strictly between C and D on the second line. On the
first line their common position would have to be the midpoint to respect both
weak inequalities. Here we use the signs of $2C-A-B$ and $2D-A-B$, which are
consistent across selected lines by the common order and the midpoint
comparisons. This would make both factors vanish on the first line, a
contradiction. The same applies to R equal to D. That proves necessity.

## How the first rule saves a decision

Choose distinct integer positions on a line with all three marks at zero. Use
different pairs of opposite integers for the pair participants and put the
singleton, if any, at zero. Put any further individuals at fresh positions.

Write $U=P-Q$ and $V=P-R$ for the two displacements. The supplied tie says
$\|U\|^2=\|V\|^2$. Use one further answer to say $\|U\|^2=4\|V\|^2$. This is
[one nested question](lines.md#a-question-can-test-any-rational-dot-product).
Thus both displacements vanish. These are two independent vector equations.
Complete them with $n-4$ more equations specifying the chosen line, as in the
[connection argument](../README.md#are-we-still-just-connecting-the-differences).
We have used $n-3$ additional answers.

## How the second rule saves a decision

Write $P=(A,B)$ and $Q=(C,D)$. In the table list the coordinates in alphabetical
order, with E and F standing for fresh labels. These six possibilities exhaust
the allowed third participants up to swapping the members of each pair.

| R       | First line $x$       | Second line $y$      |
| ------- | -------------------- | -------------------- |
| A       | $(1,2,0,2)$          | $(0,1,0,2)$          |
| $(A,C)$ | $(0,11,10,0)$        | $(0,11,10,2)$        |
| E       | $(1,4,0,4,2)$        | $(0,2,0,4,0)$        |
| $(A,E)$ | $(0,24,7,16,23)$     | $(0,24,7,18,23)$     |
| $(C,E)$ | $(0,24,7,16,16)$     | $(0,24,7,18,16)$     |
| $(E,F)$ | $(0,24,7,16,-25,48)$ | $(0,24,7,18,-25,48)$ |

The two lines have compatible left-to-right orders. No two labels coincide on
both. No individual comparison has opposite strict answers. Moreover, if one
line has all entries distinct, it gives a strict answer to every comparison that
is strict on the other line. These facts follow by comparing coordinates in the
table. Extend the lines as needed by adding individuals far to the right of all
previous ones, each new gap larger than the entire previous span. The four
properties persist.

In every row $ax=bx>0$ and $ay=-by<0$. In particular the two lines and the
constant column are independent. Use $n-3$ nested answers to force the positions
to have the form

$$
X_j=O+x_j U+y_j V.
$$

Each answer sets one rational linear combination of positions to zero, using a
basis of the rows annihilating those three columns. Substituting into $H$ gives
$H(X)=-4(bx)(by)\,U\cdot V$. The known answer therefore means $U\cdot V>0$ for a
preference for Q or $U\cdot V=0$ for a tie. Both are possible. Take equal
nonzero vectors for the preference and perpendicular nonzero vectors for the
tie.

The squared distance between two labels is

$$
s^2\|U\|^2+t^2\|V\|^2+2st\,U\cdot V,
$$

where $s,t$ are their nonnegative distances along the two lines. Because the
orders are compatible, the two differences have the same sign whenever both are
nonzero. Because the preferences are compatible, at each individual comparison
the two lengths on one side are both weakly larger than those on the other, or
both weakly smaller. Thus with both vectors nonzero the strict answers are the
union of the two lines' strict answers. If one vector vanishes, the remaining
line must have distinct entries and already gives that same union. This forces
every individual answer.

## Why one known answer can never cost us extra

The general lower bound is $n-2$ answers in total. If neither saving applies, we
have ruled out $n-3$ further answers. Here is why $n-2$ further answers always
suffice, even for the exact shape and even for one initial answer using
arbitrary nesting.

For a strict answer, some coordinate of a realizing drawing already gives that
strict sign. Perturb it slightly to get distinct rational coordinates and
[describe the line](lines.md). For a tie of proportional factors apply the
[vector equation count](../README.md#are-we-still-just-connecting-the-differences).

For a tie of independent factors $u,v$, choose rational columns $x,y$ with

$$
(ux,vx)=(1,0),\qquad (uy,vy)=(0,1).
$$

We can choose the coordinate pairs $(x_j,y_j)$ all distinct. Each individual
difference either acts nontrivially on the common kernel of $u,v$, or is a
nonzero combination of them. Thus no collision is inevitable and we can avoid
finitely many proper affine subspaces.

As above, use $n-3$ answers to give the form $X_j=O+x_jU+y_jV$. This makes
$uX=U$ and $vX=V$. The original tie makes these vectors perpendicular. One last
nested tie makes their lengths equal, fixing the whole shape.

## Checking the examples

Run [one_known.py](one_known.py) from the repository root.

```bash
python3 -m ai.inference.collections.support.one_known
```

The check verifies both lines of each construction and counts the answers that
earn the saving, identifying tests that differ only by scale or reversal.

| Entities | Starting answers | Save one for individual answers | Save one for Ordering or shape |
| -------: | ---------------: | ------------------------------: | -----------------------------: |
|        3 |               72 |                               0 |                              0 |
|        4 |              585 |                              36 |                              0 |
|        5 |            2,610 |                             465 |                             45 |
|        6 |            8,460 |                           2,385 |                            315 |

For general $n$ the two counts of answers that save one are

$$
36\binom n4+285\binom n5+135\binom n6
\quad\text{and}\quad
45\binom n5+45\binom n6.
$$

Indeed a label drops out of the product of the two linear factors exactly when
its contribution is the same in all three participants. In a saving question
every label present matters, since at least two of the participants are
disjoint. Thus each such answer has a unique support of size four, five or six.
Subtracting the smaller supports from each row of the table gives the
coefficients.
