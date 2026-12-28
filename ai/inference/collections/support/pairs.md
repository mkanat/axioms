# What if every participant must be a pair?

Here even the judge has to be a pair of distinct individuals. There are no
singletons and no nesting. We can choose the universe. This is stricter than
[allowing individuals alongside pairs](../README.md).

**For the full Ordering and for the exact shape the minimum is $n-1$ for every
$n\ge3$ except four. Four Entities require four answers.** All the constructions
use ties only.

|     Entities | Individual Similarity | Full Ordering | Entire shape |
| -----------: | --------------------: | ------------: | -----------: |
|            3 |                     2 |             2 |            2 |
|            4 |                     4 |             4 |            4 |
| 5 through 10 |                 $n-1$ |         $n-1$ |        $n-1$ |
|     $n\ge11$ |        $n-2$ or $n-1$ |         $n-1$ |        $n-1$ |

## Why the Ordering takes at least $n-1$

Suppose $n-2$ answers force the Ordering. By the
[common mark argument](../archive/README.md#the-ordering-target-at-the-minimum)
they must all be ties, with the three marks in each question coinciding on a
line of distinct individual positions. Thus within each question the pairs are
disjoint.

But in a regular simplex every two disjoint pairs have their marks the same
distance apart. For example use distinct coordinate unit vectors for the
individual positions. This realizes every supplied tie. It ties all the
individual distances too, which disagrees with the line. That rules out $n-2$.

The lower bound for individual Similarity through ten follows from
[allowing even more questions](README.md#how-many-answers-do-simple-collections-save).
For four Entities we will improve it below.

## Starting with five

Give the following ties. The middle participant is the judge as usual.

$$
\begin{aligned}
(B,E)&\mathrel{-}(A,B)\mathrel{-}(C,D),\\
(A,E)&\mathrel{-}(A,C)\mathrel{-}(B,D),\\
(A,B)&\mathrel{-}(A,D)\mathrel{-}(B,E),\\
(B,C)&\mathrel{-}(A,E)\mathrel{-}(B,E).
\end{aligned}
$$

All four hold at $0,1,2,3,4$. To see what they force, subtract off the line from
A to E. Put $t=(E-A)/4$ and write

$$
b=B-A-t,\qquad c=C-A-2t,\qquad d=D-A-3t.
$$

For each tie use the squared distance to the right minus the squared distance to
the left, multiplying by four to clear the halves. Take the linear combination
with coefficients $1,2,2,-4$. Expanding gives

$$
0=\|b+c\|^2+\|b+d\|^2+\|c-d\|^2+
\|b\|^2+3\|c\|^2+\|d\|^2.
$$

Thus all three deviations are zero.

### Each additional Entity costs one more tie

Once A, B, C, D, E are equally spaced, give

$$
(C,D)\mathrel{-}(B,E)\mathrel{-}(A,F).
$$

The first two marks already coincide. The tie forces the third mark to coincide
with them. Thus $F=B+E-A$ continues the line one more step. Repeat using the
last five individuals. In all we have used $4+(n-5)=n-1$ answers.

## Three and four Entities

On three Entities two ties make the triangle of pair marks equilateral. Its
sides are half the corresponding individual distances, so this determines the
shape.

Four Entities behave differently. These four ties fix a particular planar shape.

$$
\begin{aligned}
(A,C)&\mathrel{-}(A,B)\mathrel{-}(A,D),\\
(B,C)&\mathrel{-}(A,B)\mathrel{-}(C,D),\\
(A,C)&\mathrel{-}(A,D)\mathrel{-}(B,C),\\
(B,C)&\mathrel{-}(A,D)\mathrel{-}(B,D).
\end{aligned}
$$

For example take $C=(0,0)$, $D=(\sqrt3,0)$, $A=(0,1)$ and $B=(\sqrt3/2,-1/2)$.

The first tie gives $BC^2=BD^2=r$. Put $x=AB^2$, $y=AC^2$, $z=AD^2$, $s=CD^2$.
The next three ties give, in order,

$$
z+2r=x+s,\qquad z=x+y,\qquad z=y+s.
$$

Thus $x=s$. Scale so $s=1$. Then $y=1-2r$ and $z=y+1$. Put the origin at C. The
last equation says $A\cdot D=0$. Equidistance of B from C and D gives
$B\cdot D=1/2$, so writing $h=B-D/2$ gives $\|h\|^2=r-1/4$. Finally $AB^2=1$
gives $2A\cdot h=-r$. Thus

$$
r^2\le4(1-2r)(r-1/4),\qquad (3r-1)^2\le0.
$$

This determines $r=1/3$, hence all six distances up to scale.

### Why three answers do not suffice on four Entities

Run [pairs.py](pairs.py) from the repository root.

```bash
python3 -m ai.inference.collections.support.pairs
```

The six pair marks give 27 distinct tests after identifying proportional
comparisons. It suffices to check sets of three distinct tests, since we could
always add more answers to a shorter description. Up to relabeling there are 148
triples. Try all 27 answer choices on each.

For 3,666 of the 3,996 cases the program exhibits two possible answers to some
individual question by finding both in a finite sample. It uses squared
distances from 1 to 6 with a positive semidefinite Gram matrix, and integer
drawings in the planar grid from $-3$ to $3$ with one point at the origin,
including all relabelings. Bit sets record which drawings give each answer.

The remaining 330 cases are impossible. In each case the program finds a
combination of the three comparison forms with coefficients $-1,0,1$. The
specified answers make every term nonpositive. The combined form is positive
semidefinite, checked by principal minors after fixing A at zero. It therefore
has nonnegative sum over the coordinate columns in any dimension. In 281 cases
at least one term would be strictly negative. In the other 49 cases twenty times
the combination is still positive semidefinite after subtracting an individual
squared distance. That distance would have to vanish. All checks use integer
arithmetic.
