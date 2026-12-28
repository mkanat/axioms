# What the first two simple answers can tell us

A simple question uses only individual Entities and pairs of individuals. Start
with no information and allow four or more individuals. Count each settled
comparison, including any supplied directly.

| Decisions | Individual answers, simple | Individual answers, nested | Ordering comparisons, simple | Ordering comparisons, nested |
| --------: | -------------------------: | -------------------------: | ---------------------------: | ---------------------------: |
|         1 |                          2 |                          3 |                            2 |                            3 |
|         2 |                          9 |                         12 |                           11 |                           15 |

These are **exact maxima**. The two simple maxima in the second row require
different choices. The [unrestricted bounds](first.md) are attained by the same
midpoint construction. No additional labels can improve any entry in the table.

For any number $k$ of simple decisions, [exactly $k+2$ labels](enough.md)
suffice to attain the maximum number of individual answers. The
[construction](simple_growth.md) gives a lower bound for every $k$.

One simple answer can say $AB<AC/2$, by having A favor B over $(A,C)$. Then
$AB<AC$ and $AB<BC$ by the triangle inequality. Three settled comparisons would
require the entirety of a triple by the
[maximum case](first.md#when-is-the-maximum-reached). That requires
[two simple answers](README.md#how-many-answers-do-simple-collections-save).

## How two answers settle nine individual questions

1. A favors $(B,C)$ over $(A,B)$.
2. $(C,D)$ favors B over $(A,D)$.

For example A, B, C and D at $0,1,-1,3$ give these answers. Put A at zero and
write $b,c,d$ for B, C and D. The two statements mean

$$
\|b+c\|<\|b\|,\qquad d=2b-c+h,\quad\|h\|<\|c\|.
$$

Thus $2b\cdot c<-\|c\|^2$, so BC exceeds both AB and AC. Also
$CD\geq2BC-\|h\|>BC$. We have $d\cdot c<0$, so $CD>AD$.

Put $a=\|b\|$, $v=\|c\|$. Then

$$
d\cdot b>2a^2+v^2/2-av\geq \max(3a^2/2,av).
$$

This follows by completing the square separately for each bound. Consequently AD
exceeds AB, AC and BD. In particular CD exceeds BD. These settle two questions
at A, one at B, three at C and three at D.

## How two answers settle eleven Ordering comparisons

1. A favors B over $(A,C)$.
2. $(A,D)$ favors C over $(B,D)$.

Take A, B, C and D at $0,1,3,6$. These answers give $2\|b\|<\|c\|$ and $d=2c+h$
with $\|h\|<\|b\|$. They separate the six lengths into three groups, each
strictly shorter than every later group,

$$
\{AB\},\qquad \{AC,BC,CD\},\qquad \{AD,BD\}.
$$

Indeed the middle lengths are between half and one and a half times AC. AD
exceeds one and a half times AC. BD exceeds AC by the reverse triangle
inequality. It is also the length of the sum of $c-b$ and $c+h$. Each vector
makes an angle less than $30$ degrees with $c$, since the distance from $c$ to
either vector is less than $\|c\|/2$. Their dot product is positive, so the sum
is longer than either vector. Only four of the fifteen comparisons are within
groups.

## Why four labels suffice for the upper bounds

Use the [row space for the first decisions](first.md). We need only consider
dimension two. Choose two pivots. A settled comparison requires a support of
size three or four. If the rows use five or more labels, every four-label
support has at most one possible row up to scaling. Thus it can witness at most
two pairings. A triple can still give three answers.

In this situation there are at most two triple supports. Indeed three would
require either two triples using both pivots, or two triples using one pivot
each and a third using both. The former would make the nonpivot restrictions
span just two coordinate axes. In the latter, the two single-pivot rows have two
nonpivots each. Their combination can leave only one nonpivot if both rows used
the same two nonpivots. Either case leaves only four labels.

There are at most five supports in total, by the
[combined count](first.md#counting-every-comparison-in-an-ordering). Four or
fewer give at most $2\cdot3+2\cdot2=10$ comparisons. To reach five requires
three supports using both pivots. With at least five labels this requires three
two-coordinate supports on the nonpivots and no coordinate axes, by the same
count. Neither single-pivot row can use two nonpivots. It would give a fourth
two-coordinate support, since any fixed two-coordinate support here determines
its row up to scale. So all five supports are quartets, again giving at most
ten. In either case at most six individual answers are settled.

It remains to consider a row space using at most four labels. Its generic choice
keeps every label used in either factor of either question. If an outside label
cancels from both factors, all three participants have the same contribution
from it. For simple participants the only possibility is three pairs with the
same label in common. They compare the three remaining individuals directly,
after cancelling the common contribution. Thus all effective questions are
available on four labels.

## The finite check

Run the following from the repository root. The calculation uses integers and
the Python standard library.

```bash
python3 -m ai.inference.collections.support.first_two
```

The [verifier](first_two.py) checks all 18,915 pairs of the 195 distinct simple
tests, allowing every answer. A repeated test cannot help. For each question
choose one of its two linear factors to vanish on an added height coordinate, as
in the [extra-coordinate proof](../archive/README.md#adding-one-coordinate). Fix
A at height zero. Each choice of two rows gives their cross product as a
permissible height vector for B, C and D.

- In 1,680 pairs a choice is dependent. All heights in at least a
  two-dimensional space can be added. A comparison can be settled only if the
  two displacement forms on this space are dependent, since otherwise either
  preference is possible. Thus their span must contain the same fixed row, the
  common equation on heights. A row on two labels occurs inside just two triples
  and one disjoint pairing, giving at most seven comparisons. A row on three or
  four labels can occur only on those same labels.
- In 972 pairs all choices give the same line. The verifier checks that two
  entries coincide. Both factors of both questions vanish, so we can slide any
  three labels with two heights equal and one different until the third is
  arbitrarily close to either of the other two or arbitrarily far away. This
  frees all three comparisons on that triple. Every nonconstant four-label line
  with a repeated height has at least two such triples.
- In 16,095 pairs the four directions already exhibit opposite strict answers to
  enough questions. A large perpendicular copy reverses those comparisons
  regardless of the original drawing.
- For the remaining 168 pairs the code finds one additional drawing. Try height
  vectors with integer entries from $-4$ through 4. If two give pairs of test
  values that are negative multiples of one another, use them in perpendicular
  coordinates. Scale their squared contributions by positive integers to cancel
  both tests. This drawing too can be appended at arbitrary scale.

In the last two cases the program requires at least three individual questions
and four Ordering comparisons with opposite strict witnesses, with at least one
of those counts strictly exceeded. This proves both upper bounds and shows that
no two simple decisions attain both together.
