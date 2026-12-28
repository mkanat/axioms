# Starting with two known individual answers

Take four Entities, start with **two different individual questions already
answered**, and allow arbitrary finite nesting from now on. We can choose the
remaining answers. How many more will force everything?

**For a full Ordering we need one more answer unless the two comparisons have a
common difference that is strictly shorter than both others or strictly longer
than both. In those cases we need two.**

For individual Similarity the rule has one exception. If the common difference
is strictly longer and the two shorter differences are disjoint, one more answer
suffices.

| What we already know, up to relabeling | More for individual answers | More for the Ordering |
| -------------------------------------- | --------------------------: | --------------------: |
| $AB<AC$ and $AB<AD$                    |                           2 |                     2 |
| $AB<AC$ and $AB<BC$                    |                           2 |                     2 |
| $AB<AC$ and $AB<BD$                    |                           2 |                     2 |
| $AB>AC$ and $AB>AD$                    |                           2 |                     2 |
| $AB>AC$ and $AB>BC$                    |                           2 |                     2 |
| $AB>AC$ and $AB>BD$                    |                           1 |                     2 |
| Every other case, including every tie  |                           1 |                     1 |

There are $\binom{12}2 3^2=594$ possible starts. Each special row occurs 12
times. Thus **534** starts allow a single further answer for individual
Similarity and **522** for the Ordering. The other starts require two.

For instance $AB<AC$ and $AB<AD$ connect exactly the same differences as $AB<AC$
and $AB=AD$. Yet the first start needs two more answers and the second needs
only one.

No start costs zero, by the ordinary five-comparison lower bound. We give the
lower bounds first. The constructions below show how to reach them.

## A useful test for the last answer

In the six exceptional rows the initial answers are strict. All questions,
including nested ones, test linear forms on the individual squared lengths.
Write the last test as

$$
F=\|U\|^2-\|V\|^2
$$

for two linear combinations of displacements. If the answer is strict, choose
its sign so that $F>0$. For a tie choose the sign so that $F$ is nonpositive at
the regular tetrahedron.

**In either case $F$ must be strictly negative at the regular tetrahedron.**
Otherwise a small mixture of any successful drawing with a large regular
tetrahedron still satisfies all three answers and is arbitrarily close to
regular after rescaling. This contradicts the
[lower bound of five there](lines.md#the-same-answers-can-require-the-maximum).
A mixture takes the weighted average of the squared lengths by putting scaled
copies in perpendicular spaces.

It follows that we can disprove a proposed last answer using **auxiliary**
drawings. In them the original strict comparisons need only hold weakly,
$F\geq0$ suffices, and coincidences are allowed. If two such drawings give
opposite strict answers to any target question, the proposed answer fails.
Indeed mix each with a sufficiently small copy of the original successful
drawing. The initial comparisons become strict and all points are distinct. A
strict last answer survives. If the last answer was a tie and $F>0$, add enough
of the regular tetrahedron to bring $F$ to zero. This preserves the signs of
every individual length comparison, including disjoint ones.

## Why two extra answers can be necessary

### All three differences are on one triangle

If $AB$ is strictly shorter or longer than both $AC$ and $BC$, either of $AC,BC$
can be the shorter of those two. We can realize both cases on ABC. If D has a
nonzero coefficient in $V$, put D where $V=0$. Otherwise, if D has a nonzero
coefficient in $U$, put D sufficiently far away. In either case $F\geq0$ and the
opposite answers on ABC persist. If neither uses D, its position is completely
free.

### The common difference is shorter

Here the only known shorter difference is AB. The
[component bound](components.md) gives three components, AB, C and D. Thus at
least two more answers are necessary.

### The common difference is longer

Write $x=B-A$, $y=C-A$ and $z=D-A$ or $D-B$ as appropriate. Now
$\|x\|>\|y\|,\|z\|$, and these three displacements are independent choices. If
$F$ is independent of $x$, take $x$ arbitrarily large in either direction along
$y$. B compares the lengths of $x$ and $x-y$, so B's answer reverses.

Otherwise append a new perpendicular coordinate to the shorter of $y,z$. Make it
slightly longer than the other but still shorter than the original $x$. If they
tied, do this first to one and then to the other.

If $V$ uses $x$, choose the new coordinate of $x$ so the new coordinate of $V$
vanishes. Otherwise $U$ uses $x$ and we can choose a sufficiently large new
coordinate of $x$. In either case $F$ stays nonnegative, and $x$ can only get
longer. The initial inequalities hold. We have reversed the comparison or broken
its tie both ways.

The comparison just reversed belongs to the Ordering. It belongs to individual
Similarity exactly when $y,z$ share an endpoint, explaining the one exception.

## Constructions after two individual answers

A vector identity is one nested answer. Require the squared norm of its
difference to vanish. A comparison of the lengths of two displacements,
including rational multiples, is also
[one nested answer](lines.md#a-question-can-test-any-rational-dot-product).

For each case below the new answer is consistent with the starting facts. It
forces the full Ordering, except where the individual target is specified.

The following list gives all cases up to relabeling. We may also exchange the
order of the two known questions. To see completeness, a single individual
question compares two sides of a triangle. Choose one of the twelve questions,
then one of the other eleven, and independently give each of the three answers.
Sort the two sides of each comparison alphabetically, reversing its sign if
necessary. Sort the comparisons, then take the lexicographically first such pair
over the 24 relabelings with $<$ before $=$ before $>$. The representatives are

| Case | Starting answers | Case | Starting answers |
| ---: | ---------------- | ---: | ---------------- |
|    0 | $AB<AC, AB<AD$   |   16 | $AB<AC, AD=BD$   |
|    1 | $AB<AC, AB=AD$   |   17 | $AB<AC, AD>BD$   |
|    2 | $AB<AC, AB>AD$   |   18 | $AB<AC, AD<CD$   |
|    3 | $AB<AC, AB<BC$   |   19 | $AB<AC, AD=CD$   |
|    4 | $AB<AC, AB=BC$   |   20 | $AB<AC, AD>CD$   |
|    5 | $AB<AC, AB>BC$   |   21 | $AB<AC, BC=BD$   |
|    6 | $AB<AC, AB<BD$   |   22 | $AB<AC, BC=CD$   |
|    7 | $AB<AC, AB=BD$   |   23 | $AB<AC, BD<CD$   |
|    8 | $AB<AC, AB>BD$   |   24 | $AB<AC, BD=CD$   |
|    9 | $AB<AC, AC=AD$   |   25 | $AB<AC, BD>CD$   |
|   10 | $AB<AC, AC>AD$   |   26 | $AB=AC, AB=AD$   |
|   11 | $AB<AC, AC=BC$   |   27 | $AB=AC, AB=BC$   |
|   12 | $AB<AC, AC>BC$   |   28 | $AB=AC, AB=BD$   |
|   13 | $AB<AC, AC=CD$   |   29 | $AB=AC, AD=BD$   |
|   14 | $AB<AC, AC>CD$   |   30 | $AB=AC, BD=CD$   |
|   15 | $AB<AC, AD<BD$   |      |                  |

### A parallelogram settles fifteen cases

Force the two diagonals to share a midpoint. Let $x,y$ be the side lengths, $d$
a designated diagonal and $e$ the other diagonal. Then

$$
e^2=2(x^2+y^2)-d^2.
$$

In every row the starting facts settle how $x,y,d$ compare and give
$d\leq\max(x,y)$. Thus $e$ is strictly the longest difference. To realize each
row, assign consecutive distinct levels from $1,1.1,1.2$ to $x,y,d$ in the
specified order. These three lengths form a nondegenerate triangle. Completing
the parallelogram realizes the desired answers.

For the first group give $A+B=C+D$. Then $x=AD=BC$, $y=AC=BD$, $d=AB$ and
$e=CD$.

| Cases         | What the starting facts give |
| ------------- | ---------------------------- |
| 2, 5          | $x<d<y$                      |
| 9, 11, 16, 21 | $d<x=y$                      |
| 17            | $d<y<x$                      |

For the second group give $A+D=B+C$. Then $x=AB=CD$ and $y=AC=BD$.

| Cases  | $d$ | What the starting facts give |
| ------ | --- | ---------------------------- |
| 1, 19  | AD  | $d=x<y$                      |
| 4, 22  | BC  | $d=x<y$                      |
| 18     | AD  | $d<x<y$                      |
| 26, 29 | AD  | $d=x=y$                      |
| 27     | BC  | $d=x=y$                      |

### A midpoint settles five cases

**7 and 8.** Put A halfway between C and D. The facts give $BD\leq AB<AC=AD$,
with the first comparison already decided. Now

$$
BC^2=2(AB^2+AC^2)-BD^2
$$

gives $AC<BC<2AC=CD$. For example put A, C, D at $0,1,-1$ and B at $-1/2$ for
case 7 or $-3/4$ for case 8.

**13 and 28.** In case 13 put D halfway between A and B. From $AB<AC=CD$ we
obtain

$$
AD=BD<AB<AC=CD<BC
$$

since $BC^2=AC^2+AB^2/2$. In case 28 put C halfway between B and D. From
$AB=AC=BD$ we similarly obtain

$$
BC=CD<AB=AC=BD<AD.
$$

Both use the same construction. Put the endpoints at 0 and 2 and the midpoint
at 1. Place the remaining Entity on the perpendicular bisector of the first half
of this segment, at equal distances 3 from its ends for case 13 or 2 for
case 28.

**15.** Put C halfway between A and D. We know $AB<AC$ and $AD<BD$. The triangle
inequality gives $BC\leq AB+AC<AD$ and $BC\geq BD-CD>AC$. Thus

$$
AB<AC=CD<BC<AD<BD.
$$

A, B, C, D at $0,-1/2,1,2$ realize this.

### One length ratio

**20.** Give $BC=3AD$. Then $AB<AC$ implies $AC>3AD/2$, and $CD<AD$ implies
$AC<2AD$. Thus $AB\geq BC-AC>AD$ and $BD\geq BC-CD>2AD$, while
$BD\leq AB+AD<3AD$. We get

$$
CD<AD<AB<AC<BD<BC.
$$

A, B, C, D at $0,-5/4,7/4,1$ realize this.

**14, individual target.** Give $BD=2AC$. Since $AB,CD<AC$, the triangle
inequality and its reverse put AD and BC strictly between AC and BD. That
settles every individual question. Only the comparisons within the two disjoint
pairs of differences $\{AB,CD\}$ and $\{AD,BC\}$ can remain open. A, B, C, D at
$0,-1/2,1,3/2$ realize this.

### Two judges comparing the same alternatives

**23, 24, 25 and 30.** Write

$$
M=(B+C)/2,\quad x=(C-B)/2,\quad a=A-M,\quad d=D-M.
$$

Take $t=-1$ for case 23 and $t=1$ for the other three. The starting facts give
$x\cdot a\leq0$ and $t x\cdot d\geq0$. Supply one strict answer

$$
\|d-3t a+t x\|<\frac1{10}\|a\|.
$$

The square on the left expands to

$$
\|d-3t a\|^2+\|x\|^2+2t x\cdot d-6x\cdot a.
$$

Every term is nonnegative. In units where $\|a\|=1$, both $\|x\|$ and
$\|d-3t a\|$ are therefore below $0.1$. This puts BC below $0.2$, both AB and AC
between $0.9$ and $1.1$, and both BD and CD between $2.8$ and $3.2$. AD is
within $0.1$ of 4 in case 23 and within $0.1$ of 2 otherwise. The starting facts
already compare AB with AC and BD with CD.

For existence, take $M=0$, $x=(0,0.01)$, $a=(1,-0.01)$ and $d=(3t,0.01t)$.
Replace the second coordinate of a judge by zero exactly when that judge gave a
tie. The left side is at most $0.05$.

### Two more answers always suffice in the remaining cases

**0, 3, 6, 10, 12 and 14.** Place A, B, C, D at $0,1,4,3$ on a line. These
positions satisfy all six pairs of starting facts. Two vector identities
$4(B-A)=C-A$ and $4(D-A)=3(C-A)$ force the entire shape.
