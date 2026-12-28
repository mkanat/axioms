# Which Collection answers can matter?

Let $M=(A,C)$. We are trying to find out whether B favors A, favors C or ties
them. Suppose we know these two answers.

1. D is equally similar to B and M.
2. $(B,D)$ is equally similar to B and M.

**Either answer alone leaves all three possibilities open. Together they settle
every individual question about A, B and C.**

If B and M were different, D and the midpoint of BD would both lie on the
perpendicular bisector of BM. The line through them contains B. That would put B
on the perpendicular bisector too, which is impossible. So B is the midpoint of
AC. B ties A with C, and both A and C favor B.

This argument works whenever two distinct judges tie the same two marks and one
of the marks lies on the line through the judges. More generally, if that mark
is an affine combination of any number of such judges, the marks coincide.

Why does neither answer tell us anything about B's choice on its own? There is a
general way to see this before we even know the answers.

## Count the independent displacements

Write down the questions we have answered **and the question we want to
answer**. Each contributes the two displacements from its judge to its
alternatives. Count independence using the coefficients of the individual
positions, before assigning positions. For instance $M-B$ stands for the row
$(1/2,-1,1/2,0)$ in the order A, B, C, D.

**If every nonempty group of $h$ questions uses at least $h+1$ independent
displacements, all combinations of answers are possible.** This works for
arbitrary finite nesting, with no bound on dimension.

For our example write

$$
x=M-B,\qquad y=D-B,\qquad z=C-A.
$$

These are three independent rows. The two displacements of each question span
the following spaces.

| Question                  | Space spanned |
| ------------------------- | ------------- |
| D compares B with M       | $x,y$         |
| $(B,D)$ compares B with M | $x,y$         |
| B compares A with C       | $x,z$         |

Either given question together with the target passes the test. Each question by
itself uses two independent displacements and the two together use three. Thus
every answer to either given question allows every answer to the target.
Including both given questions changes this count.

Counting can rule out an inference. Passing the point where an inference becomes
possible still leaves us to work out what the answers imply. In the example, the
two ties do that work.

## Removing some questions while keeping others

Choose questions to keep. For every nonempty group of $h$ questions we propose
to discard, check that its displacements add at least $h+1$ new dimensions to
the span of **all** the kept displacements.

If this holds, **any realization of the kept questions can be extended to give
any desired answers to the discarded ones**. All kept displacements are
preserved. In particular, if we keep the target, the discarded facts cannot
affect which of its answers are possible. If we can discard the target itself,
all three answers are possible given consistent facts.

For example, keep any questions involving just A, B and C. Suppose that we also
know how D compares $(A,B)$ with E, and how E compares $(B,C)$ with F. Each
question adds two new dimensions on its own. Together they add at least three,
as we can see from just the coefficients of D, E and F. Both answers can be
ignored for any question among A, B and C.

To find a valid split, let $r(S)$ be the dimension spanned by a set $S$ of
questions. Keep a largest set maximizing $|S|-r(S)$, with the empty set allowed.
Every nonempty group outside it passes the test. Otherwise adding the group
would improve the maximum or give a larger maximizer. Sometimes we can draw
further conclusions about relevance from the particular answers.

## Why the test works

For the two displacement rows $a,b$ of any question its signed difference of
squared lengths on a drawing $X$ is

$$
\|aX\|^2-\|bX\|^2=((a-b)X)\cdot((a+b)X).
$$

The two rows $a-b,a+b$ span the same space as $a,b$. Call them the factors.
Append one extra height to every individual. The change in the signed difference
is the product of the two factors on this height column.

Pick one discarded question. We will change its signed difference by **any real
amount**, leaving all other signed differences unchanged.

1. Require zero heights on the kept displacement rows. The two factors of the
   chosen question are independent modulo those rows.
2. Set aside both those factors too. Every group of $h$ other discarded
   questions still has rank at least $h$ modulo everything set aside. Indeed,
   together with the chosen question it added at least $h+2$ dimensions to the
   kept span, and we have set aside just two more.
3. By the [selection argument](support/first.md#the-selection-argument), choose
   one factor from each of those other questions independently modulo the rows
   set aside. Require zero heights on these selected factors.
4. We can now prescribe heights 1 and $t$ on the chosen question's two factors
   by solving independent linear equations. This changes its signed difference
   by $t$.

Repeat in a fresh perpendicular direction for each discarded question. Distinct
individuals stay distinct. If we kept no questions, start from any drawing of
distinct individuals.

## What this says about a shortest explanation

Suppose $k$ given answers exclude even one possible answer to a target, and none
can be omitted. Then the $k$ questions and the target together use **at most
$k+1$ independent displacements**. Otherwise the maximizing set above is proper,
so we can discard a given question or change the target at will. Both are
impossible.

In particular, when one question uses two independent displacements, it can
restrict another such question only if their two spans are identical. This
explains why one ordinary individual answer leaves every question on a different
triple open. A nested tie that directly sets a displacement to zero uses just
one dimension and can have broader consequences.
