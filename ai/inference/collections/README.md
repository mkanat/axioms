# Inference with Collections

How much can we learn from a few decisions? The answer depends on what we want
to know and which choices we get to make.

**[Practical guide to inferring answers from Collections](deduction.md)** gives
the rules, a worked example and ways to choose another question.

To work out a particular inference, first check
[which questions can matter](independence.md). For example, let $M=(A,C)$. If D
ties B with M and $(B,D)$ also ties B with M, then B is the midpoint of AC.
Either answer alone leaves all three of B's answers about A and C open. The
proof gives a general way to discard irrelevant questions by counting
independent displacements.

## Are we still just connecting the differences?

Compare these two ways to connect three successive steps among A, B, C and D.

1. Give $AB=BC$ and $BC=CD$. This connects the three **lengths**. They could be
   three sides of a square, or three equal steps along a straight line. In the
   square $AD=AB$. On the line $AD=3AB$.
2. Put B halfway between A and C, and C halfway between B and D. Each of those
   facts can be given by
   [one nested tie](../notes/collections.md#one-answer-can-put-an-entity-exactly-halfway-between-two-others).
   Now the three steps have the same **length and direction**. Every other
   displacement is a sum of these steps, so we know the whole shape.

For direct comparisons there are $\binom n2$ lengths to connect. A chain in rank
order uses $\binom n2-1$ answers. With nesting we can choose a path through the
$n$ individuals and use just $n-1$ directed steps to describe all the
displacements. Equating consecutive steps on that path takes $n-2$ answers. This
explains the construction.

In fact the connection rule is exact for a whole family of descriptions. Write
$s_i=X_{i+1}-X_i$. Suppose every answer specifies $s_i=c\,s_j$ with a known
positive rational $c$. A
[single nested tie](support/lines.md#a-question-can-test-any-rational-dot-product)
can set the squared length of $s_i-c\,s_j$ to zero. Draw one link between the
two steps for each such answer. Assuming consistency, all individual answers are
forced **if and only if this graph is connected**.

If connected, the ratios along paths fix every step as a positive multiple of
the first. If disconnected, some two consecutive steps belong to different
components. Place all steps along the same line pointing forward and scale their
components independently. The points stay distinct. Their shared individual can
be made to favor either neighbor. This explains why a tree of $n-2$ links works
even with unequal steps.

There is a corresponding count if we already know some vector equations. Suppose
all the initial facts say that rational linear combinations of steps vanish. If
they have rank $r$, the smallest possible number of additional decisions is
**$n-2-r$**. For the graph above with $c$ components this is $c-1$.

Here we may choose any universe satisfying the initial facts. To see why the
count works, solve the equations for scalar steps. Their solution space has
dimension $n-1-r$. It contains a rational choice giving distinct points. Indeed
each collision would require one particular sum of consecutive steps to be zero.
Consistency means that none of these sums vanishes identically, and finitely
many proper subspaces cannot cover a rational vector space. Choose that line and
add enough independent rational equations to leave just its direction. One
nested tie supplies each equation. Every coordinate of any compatible drawing
must now follow the chosen line.

The lower bound uses independence. Give the $n-1$ steps arbitrary extra heights
in a new direction. Each supplied answer can be protected by a single linear
equation making its two alternatives gain the same height. Keep the $r$ initial
equations as well. With fewer than $n-2$ equations in total there are at least
two independent choices left. Relative to A, we can vary the heights of two
other individuals independently, making A favor either. This argument works even
when a question involves every individual.

An ordinary comparison gives a different result. Even after being told **one
direct comparison**, strict or tied, the best possible number of additional
nested answers is still $n-2$. A direct comparison cannot be part of any
successful set of $n-2$ answers, by the
[single-switch proof](archive/README.md#changing-one-factor-cannot-change-the-line).
That part of the proof allows arbitrary nesting in every other question. For
sufficiency, arrange the labels on an equally spaced line giving the specified
answer and describe the line. The comparison can restrict which lines we choose
without reducing the number of answers needed.

## Further reading

- [Testing an inference and finding a shortest description](decisions.md)
- [Results by question type and number of Entities](support/README.md#results-and-methods)
- [Proofs and searches for the minimum with simple pairs](archive/README.md)
