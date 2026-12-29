# Simplifying Similarity questions

Suppose we know that $(A,B)$ favors C over D. Now someone introduces a new
Entity T and asks us a question.

**Is $((T,A),(B,T))$ more similar to $(T,C)$ or to $(D,T)$?**

We can answer without knowing anything about T.

T contributes half to the subject, and A and B each contribute a quarter. By
[Uniqueness of Collections](../../../space/space_from_reason_alone.md#31-uniqueness-of-collections),
we can write the subject as $(T,(A,B))$. Now we can see what happened to our
original question. We paired each of its three participants with T. That cuts
both differences in half. So the subject favors **$(T,C)$**.

## How can we spot the same question in another form?

We might have to look through many levels of nesting to find a convenient way to
regroup a Collection. We can skip that search entirely.

Write down each Entity's
[total contribution](../../../space/formalized.md#3-finite-expressions-and-contributions)
to each participant. Start with one whole share. At each branch divide the share
equally between the two members. Add up the shares of each Entity wherever it
occurs.

| Participant                |  A |  B |  C |  D |  T |
| -------------------------- | -: | -: | -: | -: | -: |
| Subject $((T,A),(B,T))$    |  ¼ |  ¼ |  0 |  0 |  ½ |
| First alternative $(T,C)$  |  0 |  0 |  ½ |  0 |  ½ |
| Second alternative $(D,T)$ |  0 |  0 |  0 |  ½ |  ½ |

Subtract each alternative's row from the subject's row.

| Difference |  A |  B |  C |  D |  T |
| ---------- | -: | -: | -: | -: | -: |
| First      |  ¼ |  ¼ | −½ |  0 |  0 |
| Second     |  ¼ |  ¼ |  0 | −½ |  0 |

T disappears from both rows. Double both rows and we get exactly the differences
we would have written down for $(A,B)$ comparing C with D.

**Common scale rule.** Two permissible Similarity questions have the same answer
in every Universe if we can turn one pair of difference rows into the other by
multiplying both rows by the same positive number. We may also reverse all the
signs in either row, since the distance from X to Y is the same as the distance
from Y to X.

To check this for any finite nesting, clear the denominators in both rows
together. Divide all the entries by their greatest common divisor and make the
first nonzero entry in each row positive. Use the same Entity order for both
questions. If the resulting tables agree, the answers agree, including ties. If
the tables differ, we may still be able to infer the answer by
[other means](deduction.md).

## Why does this work?

By the
[Euclidean Representation Theorem](../../../space/space_from_reason_alone.md#371-the-euclidean-representation-theorem),
each Collection lies halfway between its members. So if Entity $i$ is at $p_i$
and contributes $P_i$ to participant $P$, the mark for $P$ is $\sum_i P_i p_i$.
Its distance to $X$ is

$$
PX = \left\lVert \sum_i (P_i-X_i)p_i \right\rVert.
$$

The coefficients inside the norm are exactly our first difference row.
Multiplying the row by a number multiplies the distance by that number's
absolute value. Scaling both distances equally preserves their comparison in
every drawing. We never need to know the positions $p_i$.

## Why use the same scale for both rows?

Suppose A favors B over C. Does A also favor B over $(A,C)$? Put A at 0 and C at
4 on a line. We can put B at 1, 2 or 3. In all three cases A favors B over C,
but the new question has three different answers.

The new question compares $AB$ with $AC/2$. If we simplified each row
separately, we'd lose the very information we were asking for.
