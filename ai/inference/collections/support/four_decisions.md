# Four simple decisions on six Entities

**The maximum is 53 individual answers.** With six Entities there are 60
individual questions. The [construction](simple_growth.md) leaves at most seven
unanswered. For example, start with the [three decisions](three_decisions.md) on
A through E and have $(C,F)$ favor E over $(A,F)$. The positions $0,1,-1,3,7,15$
work. The seven open judgments are the five from the three-decision example plus
A versus F and C versus F at E.

Here is why every choice leaves at least seven open. By the
[label bound](enough.md), using more Entities cannot improve the result.

## Why the sixteen lines must span

Use the [height argument](three_decisions.md#adding-heights) with four
questions. A dependent selection immediately loses at least twelve individual
answers. If the sixteen lines fail to span the five coordinates modulo
translation, the same
[release argument](three_decisions.md#if-the-lines-fail-to-span) gives a
nonempty group $J$ with $r$ independent selected rows, where $r=|J|$, and all
its factors in their span.

By the [motion along a line](three_decisions.md#moving-a-drawing-along-a-line),
we lose at least twelve answers if any of these fixed rows is nonzero in the
actual drawing. Thus the three marks in each question in $J$ coincide. The same
argument applies if we can give the $r$ rows nonzero values collectively while
making all $r$ questions ties. We can set the other selected rows to zero by
independence.

Suppose this is impossible. Write each test in $J$ as a quadratic form on the
$r$ coordinates given by the selected rows. The span of the tests must contain a
positive definite form. Indeed, otherwise separating this span from the open
positive definite cone gives a nonzero positive semidefinite matrix orthogonal
to all the tests. Factoring it gives a nonzero assignment making them all ties.

Orient the alternatives so this definite form is

$$
\sum_{i\in J} w_i \big((A_i x)^2-(B_i x)^2\big),
\qquad w_i\ge0,
$$

where $A_i,B_i$ are the displacements from the judge to the two alternatives.
The $A_i$ must form a basis, since any nonzero coordinate vector annihilating
them makes this sum nonpositive.

## Counting possible centers

Project the actual positions onto a generic line preserving distinct
individuals. Each question in $J$ has three coincident marks. Call the common
mark its center. At any center different participants have disjoint supports,
since a shared member would identify individuals. With six labels there can be
at most three participants at a center. Each center used therefore has exactly
three.

**A center can supply at most one question in $J$.** Two positive arms there
would already span the two-dimensional space of displacements among its three
marks. Give these arms the values obtained from an equilateral triangle and
assign zero to all other positive arms. This is possible coordinate by
coordinate because they form a basis. Summing the definite form over the
coordinates now gives zero from that center and nonpositive terms from
everywhere else. This is impossible.

**Two distinct centers require $r\ge4$.** For each center, the two arms of its
question span a space of dimension two. Every row in this space has coefficients
symmetric under reflection about that center. Extend coefficients by zero at
unused positions on the line. A row in both spaces would be invariant under the
composition of the two reflections, a nonzero translation. A nonzero row of
finite support cannot have this property. Thus the two spaces intersect only at
zero.

Finally there are at most three possible centers. For two pairs and a singleton
the singleton must have two labels on either side, making it the third or fourth
label. For three pairs the extreme labels must be paired, giving just one
possible center. Consequently $r\le3$, although $r\ge2$ already requires two
distinct centers and hence $r\ge4$. This contradiction proves the spanning
condition.

## Checking the independent cases

The [two tests on a line](three_decisions.md#two-tests-using-one-line) use only
independence of a selection and the spanning condition. Their proof applies to
four questions unchanged. The exact integer verifier
[four_decisions.cpp](four_decisions.cpp) uses the same steps as for three
decisions, stopping each case as soon as seven judgments are known to be
undecided.

```sh
g++ -std=c++20 -O3 -fsanitize=undefined -fno-sanitize-recover=all ai/inference/collections/support/four_decisions.cpp -o /tmp/four-decisions
/tmp/four-decisions
```

The first factors comprise 15 pair differences, 60 midpoint equations and 45
comparisons of pair sums. Give them a fixed order. Keep only a sorted list that
is lexicographically least under permutations of the labels. Every prefix must
itself be least, since any smaller relabeling of the prefix would also make the
sorted full list smaller. This lets us apply symmetry before extending a prefix.

| Stage                                         | Three decisions | Four decisions |
| --------------------------------------------- | --------------: | -------------: |
| Independent first selections up to relabeling |             279 |         12,173 |
| Completions after combining individual tests  |              12 |            666 |
| After all line signs                          |               1 |             15 |
| After checking the two tests on every line    |               0 |              3 |
| After excluding a common vanishing row        |               0 |              0 |

In each of the last three cases one of the initial rows vanishes on all sixteen
lines. This alone contradicts spanning. The three-decision column reproduces the
separate Python proof and can be checked by adding `-DDECISIONS=3` to the
compiler command.

All row entries have absolute value at most four. The signed minors are bounded
by $4!\,4^4=6144$ by the determinant expansion. Dot products with a minor column
thus have magnitude at most $6\cdot4\cdot6144$. The comparisons of products of
two such dot products fit in signed 64-bit arithmetic. Each set of individual
judgments needs just 60 bits.
