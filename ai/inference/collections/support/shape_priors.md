# The exact shape after up to three individual answers

For four Entities we can always choose at most two further nested answers to
force the whole shape, up to similarity, in some realization. This follows from
the
[three-answer construction](three_known.md#what-if-we-want-the-entire-shape).
With two given answers, choose an auxiliary third comparison involving an unused
length and make that comparison strict. This is possible by assigning ranks near
a regular tetrahedron. The construction for three answers uses only the ties to
fix the shape, so its two nested answers still work when we discard the
auxiliary comparison. With zero or one given answer, a rational line suffices
directly.

**With two or three given answers, one more forces the shape exactly when we
have two ties with different pairs of alternatives, except when the three ties
simply say $AB=AC=BD=CD$ up to relabeling.** For example $AB=AC$ and $BD=CD$
have the same pair of alternatives, B and C, so those two ties still require two
more answers.

Thus 60 of the 594 two-answer starts and 1,360 of the 5,828 consistent
three-answer starts allow one more answer to determine the entire shape. No
start here determines the shape by itself, since five direct answers are needed
even for the full Ordering.

| Given answers | Given ties | One more | Two more |
| ------------: | ---------: | -------: | -------: |
|             0 |          0 |        0 |        1 |
|             1 |          0 |        0 |       24 |
|             1 |          1 |        0 |       12 |
|             2 |          0 |        0 |      264 |
|             2 |          1 |        0 |      264 |
|             2 |          2 |       60 |        6 |
|             3 |          0 |        0 |    1,744 |
|             3 |          1 |        0 |    2,592 |
|             3 |          2 |    1,152 |      120 |
|             3 |          3 |      208 |       12 |

## Why one can fail

If all the given ties use the same pair of alternatives, collapse those two
Entities together in an auxiliary line drawing. With no ties choose any pair. If
the proposed final answer is a tie $u\cdot v=0$, impose $u=0$ as well. A
nonconstant line drawing exists since we have imposed at most two homogeneous
equations on three coordinates after translation. Add a small perpendicular copy
of this drawing to the original successful one. All ties survive and so do all
strict answers by continuity. The collapsed length stays the same while some
other length increases. This proves that the shape was not fixed.

For $AB=AC=BD=CD$, take $x=(D-A)/2$, $y=(C-B)/2$ and $z=(A+D-B-C)/2$. The given
ties say precisely that $x,y,z$ are pairwise perpendicular. We may freely choose
their squared lengths $p,q,r$ with $p,q>0$ and $r\geq0$. Normalize $p+q=1$. Any
one further answer imposes a single affine comparison on the strip $0<p<1$,
$r\geq0$. No line or open half-plane can meet this strip in a single point. Thus
one more answer cannot fix the shape.

## Why one suffices in every other case

The [verifier](shape_priors.py) uses just two possible vector equations up to
relabeling,

$$
2A+B=C+2D,\qquad 2A=C+D.
$$

Each is a single nested tie. Use the
[two-vector description](three_known.md#checking-one-vector-equation) for each
equation. The normalized Gram matrix has two free coordinates. The verifier
requires feasibility and checks that two of the given ties have linearly
independent normals in these coordinates. Then the two ties determine this
matrix, which determines the full shape.

Run `python3 -m ai.inference.collections.support.shape_priors` from the
repository root. Only the Python standard library is needed.
