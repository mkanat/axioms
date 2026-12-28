# When can we count every known answer toward the minimum?

Suppose we already know $h$ answers and can use arbitrary nesting for the
remaining ones. We can choose any realization of the given facts. We want to
give only $n-2-h$ more answers, so that **every answer counts** toward the
absolute minimum. Assume $0\le h\le n-2$.

There is an exact test in both of these settings.

- The given answers are simple and the goal is the full Ordering.
- The given answers can use arbitrary nesting and the goal is the exact shape.

Write $H_i$ for the difference of the two squared distances of question i,
viewed as a quadratic form on scalar positions. The two tests below must
**both** pass.

1. The given answers are ties. There is a line with distinct individual
   positions on which the three marks of each given question coincide.
2. Some linear combination of the $H_i$ is positive definite on an
   $h$-dimensional subspace. Equivalently, some combination has $h$ positive
   eigenvalues, counted with multiplicity.

The first test is ordinary linear algebra. Set both arms of every question to
zero. The solution space must not force any two labels to coincide. The second
asks how many independent directions can be controlled by the known answers.
Each question can contribute at most one positive direction, since either sign
of its form is a square minus a square.

The conclusion in either setting is stronger than forcing an Ordering. Whenever
the tests pass we can use the remaining answers to fix the entire shape. The
tests decide whether we can achieve the absolute minimum. When they fail, the
exact additional cost may depend on other information.

## The connection rule as a special case

For a known vector equation $u_i X=0$ given as a nested tie, the form can be
taken to be $(u_i x)^2$. The second test now says exactly that the rows are
independent. For consistent ratios of directed steps, this means the known links
contain no cycle. A redundant link consumes an answer without saving a new one.
The [connection rule](../README.md#are-we-still-just-connecting-the-differences)
counts the remaining links even in the presence of such redundancy.

For an example involving no repeated question, take three disjoint pairs P, Q, R
on six individuals. Have P tie Q with R, and Q tie P with R. The marks can
coincide. But the two answers together just say the triangle of marks is
equilateral, possibly collapsed. In the two coordinates $P-R$ and $Q-R$ each
form vanishes on average on the two coordinates of an equilateral triangle of
positive side. Hence no combination is positive definite in those two
coordinates. The second test fails. One of the ties by itself passes both tests.

## Necessity

If we achieve the minimum for a full Ordering, the
[argument for a single simple answer](one_known.md#why-these-are-the-only-two-ways)
applies to each of the known answers. The same center line works for all of
them. For the exact shape the
[common direction argument](../archive/README.md#a-criterion-for-the-stronger-target-in-any-size)
gives the first test for any nesting. Each selected line must give that shape,
so both factors of every question vanish on it.

There is a
[positive definite combination](../archive/eight.md#what-happens-if-we-bring-the-endpoints-together)
of all $n-2$ forms on the $n-2$ dimensional space with endpoints fixed at zero.
Set one factor of each **additional** question to zero on that space. At least
$h$ dimensions remain, and only the given forms contribute there. This proves
the second test.

## Sufficiency

Choose a rational column $z$ passing the first test. The linear system has
rational coefficients, and distinctness holds on an open subset of its solution
space. Let $H$ be a combination from the second test. Choose an $h$-dimensional
space $U$ spanned by rational columns on which $H$ is positive definite. We can
approximate any basis closely enough to preserve positive definiteness.

The constant column and $z$ are in the kernel of every given form. Thus together
with $U$ they span a space of dimension $h+2$. Require every coordinate of the
unknown drawing to lie in that space. This takes $n-2-h$ rational vector
equations, each supplied by
[one nested tie](lines.md#a-question-can-test-any-rational-dot-product).

The given ties imply that the sum of $H$ over the coordinate columns is zero.
Each term is nonnegative, and strictly positive if the column has a nonzero
component in $U$ in this direct sum. Thus every coordinate lies in the span of
the constant column and $z$. This fixes the chosen line up to similarity.

## Testing the second condition

For small inputs we can search for the coefficients of $H$ and $h$ independent
columns in a matrix $Y$ such that $Y^THY$ has positive leading principal minors.
This is a finite system of strict polynomial inequalities. To certify success it
suffices to give rational coefficients and columns and check those minors.
Failure to find them on a particular grid does not establish impossibility.
