# Inferring answers from Collections

Start with a question we want to answer and a consistent list of known answers.
We can use the following steps with any finite nesting. We assume distinct
individuals and no limit on the dimension of a drawing.

## What to try first

1. **Remove irrelevant questions.** Count the independent displacements in the
   questions, including the target. The [independence test](independence.md)
   shows when a whole group can be ignored. In particular, if two questions each
   use two independent displacements and their spans differ, neither answer
   alone can restrict the other.
2. **Look for coincident marks.** If two judges tie the same alternatives, every
   mark on the line through those distinct judges ties them too. If that
   includes one of the alternatives, the two marks coincide. We can substitute
   one for the other everywhere.
3. **Use the ties first.** Only the known ties are needed to force a tie. They
   can also force an entire displacement to vanish, as in the example below.
   Substitute these equations before comparing lengths.
4. **Check which answers remain.** If both strict preferences are possible, the
   tie is possible too. When we can exclude one preference, check whether
   equality survives. A weak comparison alone may leave two possible answers.

## An example where the difference matters

Suppose A is equally similar to B and $(A,C)$. Then $AC=2AB$. Since
$AC\le AB+BC$, we know $AB\le BC$. **B can favor A or tie, but cannot favor C.**
Placing A, B and C at $0,1,2$ gives the tie. Placing them at $0,1,-2$ makes B
favor A.

What would a tie at B tell us? Let $M=(A,C)$. For any drawing,

$$
4BM^2=2AB^2+2BC^2-AC^2.
$$

Substitute what we know and we get $4BM^2=2(BC^2-AB^2)$. So the tie would give
$BM=0$. We could now replace B by $(A,C)$ in **every** question, even one
involving other individuals.

For example, if D also ties A with C, the same identity gives $BD^2=AD^2-AB^2$.
Since A and B are distinct, D must favor B over A and over C. We never needed to
know a numerical distance.

## A general way to prove or disprove an inference

Try adding each possible answer to the target in turn. Convert ties into
equations $E_i=0$ and strict preferences into inequalities $S_j>0$, using
differences of squared distances. Include $AB^2>0$ for every pair of distinct
individuals. Expand Collection marks as averages.

There are two useful ways to combine these statements.

- If a linear combination of the equations gives a sum of squared displacements
  equal to zero, each displacement vanishes. Substitute the resulting vector
  equations and repeat while this removes any variables.
- If a positive sum of strict inequalities, after adding any multiples of the
  equations, says that a sum of squared displacements is negative, the proposed
  answer is impossible. The sum of squares may be empty.

In the example the extra tie at B gives the first kind of deduction. Having B
favor C would give the second.

These rules suffice if we consider all real coefficients. For a direct way to
test feasibility and produce a drawing when an answer is possible, see
[the Gram matrix test](decisions.md#how-to-decide-whether-an-answer-is-possible).

### Why the two rules suffice

Fix one individual at zero. On the remaining scalar coordinates represent each
expression by its symmetric matrix. On a drawing with Gram matrix $G$ the
expression has value $\langle E,G\rangle=\operatorname{tr}(EG)$. Every positive
semidefinite matrix represents a sum of squares, and every positive semidefinite
$G$ comes from a drawing by factoring it.

After the substitutions, let $L$ be the span of the equation matrices. It
contains no nonzero positive semidefinite matrix. Thus $L^\perp$ contains a
positive definite matrix $G_0$. Indeed, if it missed the open positive definite
cone, separation would give a nonzero matrix in $L$ nonnegative on that cone,
hence positive semidefinite.

Suppose there is no drawing satisfying the strict inequalities. Then the
subspace

$$
\left\{\big(G,(\langle S_j,G\rangle)_j\big):G\in L^\perp\right\}
$$

misses the open cone of positive definite matrices paired with strictly positive
lists. Separating again gives $P\succeq0$ and coefficients $b_j\ge0$, not all
zero together, with

$$
P+\sum_j b_j S_j\in L.
$$

At least one coefficient is positive, since otherwise $P$ would be a nonzero
positive semidefinite matrix in $L$. This is precisely the second contradiction.
Conversely any such contradiction excludes a drawing. The use of the open cone
loses no feasible case, since adding a small positive multiple of $G_0$
preserves all the equations and strict signs.

## Choosing another question

- If the known answers equate directed steps or give their ratios, use the
  [connection rule](README.md#are-we-still-just-connecting-the-differences).
  Join two different components. With $c$ components, $c-1$ more such links
  suffice and are necessary when we can choose the universe.
- If we have a drawing and a list of questions we can ask, look for
  [another drawing that changes the target](decisions.md#finding-a-shortest-description).
  At least one question that distinguishes the two must be included.
- If we are discovering an unknown universe, the next question can depend on
  earlier answers. See the [four-Entity strategy](support/adaptive.md). The
  [four-Entity starting cases](../notes/collections.md#how-much-existing-knowledge-saves-on-four-entities)
  address the separate problem of choosing a short set of true answers.
