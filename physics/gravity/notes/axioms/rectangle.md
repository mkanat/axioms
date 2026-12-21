# What can we ask after adding a mark?

> **[Axiomatic derivations](README.md)** · A rectangle and a comparison of
> intervals use only existing participants in the specified drawings.

Keep two existing points $A,B$ fixed. Call successive marks on the time ruler
$P,T$ and write $h=PT$. A Collection $(X,Y)$ acts at the midpoint in a
[drawing of the answers](../../../../space/formalized.md). The present tells us
which participants are available.

## The new question

With $P$ as the last mark, we could already form $(P,A)$ and $(P,B)$. Now we can
also form $(T,A)$ and $(T,B)$.

Use the arrangement from
[Section 9 of Gravity from Similarity](../../../gravity_from_similarity.md#91-how-to-keep-a-position),
where the time ruler is perpendicular to the space in which the bodies move.
Each Collection acts at the midpoint of its two members. The four midpoints form
a rectangle.

```text
    (T,A) ───────────── (T,B)
      │               ╱   │
      │            ╱      │
      │         ╱         │
      │      ╱            │
      │   ╱               │
    (P,A) ───────────── (P,B)
```

We use the same positions of $A$ and $B$ in both rows. In particular, $(P,A)$
uses $A$ where it is now. We need no record of where $A$ was a tick ago to ask
this question.

> Is $(T,B)$ more similar to $(T,A)$ or to $(P,A)$?

It always favors $(T,A)$. The top edge is shorter than the diagonal. But imagine
sliding $B$ farther and farther away. The rectangle gets wider while its height
stays the same. **The top edge and the diagonal become almost equal in length.**

Why include $P$ at all? We can already recover the separation of $A$ and $B$
from their relationships to $T$ alone. The midpoint identity gives

$$
AB^2=2TA^2+2TB^2-4T(A,B)^2.
$$

We could replace $T$ with any other point and get the same answer. Using two
successive marks lets us compare that separation with the size of one tick on
the ruler.

## How much difference does one tick make?

Write $r=AB$. The top edge has length $r/2$, the height is $h/2$ and the
diagonal has length $\sqrt{r^2+h^2}/2$. By Pythagoras we can ask what fraction
of the squared diagonal comes from the height.

$$
S(r)=1-\frac{(\text{top edge})^2}{(\text{diagonal})^2}
    =1-\frac{r^2}{r^2+h^2}
    =\frac{h^2}{r^2+h^2}.
$$

The answer to the question is a preference. The fraction is a property of this
drawing. We can compare it to any rational trial by
[counting entries in two lists](squaring.md#the-general-question).

| Separation |   $S(r)$ |
| ---------: | -------: |
|        $h$ | 0.500000 |
|       $2h$ | 0.200000 |
|      $10h$ | 0.009901 |
|      $20h$ | 0.002494 |
|     $100h$ | 0.000100 |
|     $200h$ | 0.000025 |

At large separations, doubling the distance nearly quarters the fraction. For
$r\gg h$ we have $S(r)\approx h^2/r^2$. At very small separations the fraction
approaches one.

## A single question at the present

Take two distinct positions $S,B$ and two distinct marks $U,T$, all available in
the present arrangement. Ask which alternative the middle participant favors.

$$
(S,U)\qquad\longleftarrow\qquad (S,T)
\qquad\longrightarrow\qquad (B,T)
$$

By the
[Collection rule](../../../../space/space_from_reason_alone.md#7-collection) and
the [midpoint theorem](../../../../space/formalized.md), the two distances in
the drawing are

$$
\frac{UT}{2}\qquad\text{and}\qquad\frac{SB}{2}.
$$

The question is permissible. For example, with distinct individual points we can
use $U,S,B$ as the three representatives. All the Collections use things that
exist now.

Here the two comparisons cancel a common member. We need no right angle to
compare $UT$ with $SB$. We do need a way to
[recognize the older mark](finding_the_body.md#read-a-date) if the present
arrangement is all we have.

## Compare two sums without placing a body

Suppose the present arrangement supplies two readings $Y,X$ and another position
$B$. In the drawing, take $Y=3.6$, $X=4.2$ and $B=6$ along one line. Set the
ruler gap to one. We can compare a sum of displacements with a number of gaps
using existing participants alone.

Let $P,T$ be successive marks. For a positive integer $j$ we want to decide

$$
\left|(B-X)+j(X-Y)\right|\le j\,|T-P|.
$$

Try it for five ticks. Make three lists.

| List   | Entries                        |
| ------ | ------------------------------ |
| Middle | Five $Y$ and five $P$          |
| Left   | One $B$, four $X$ and five $P$ |
| Right  | Five $Y$ and five $T$          |

Pad each with the same six entries, including three different Entities. Pair
down each list as in
[the gravity paper](../../../gravity_from_similarity.md#92-how-to-compare-two-sums-of-steps).
Ask the middle Collection which of the other two it favors. Its distances to
them are $4.8/16$ and $5/16$. It favors the left. **This one Similarity question
does the test.** None of the three participants represents the source five ticks
ago.

If we also assume
[coasting and a particular arrival Rule](../rules/the_last_two.md), this
comparison picks out an earlier step. The calculation itself requires neither
assumption.

## What would we have to add?

[Turning the fraction into an inward step](../rules/gravity_and_the_present.md#how-would-that-make-anything-fall)
and
[waiting for the comparison to change](../rules/what_exists_now.md#a-single-question-at-the-present)
are two independent proposals. The Observer can ask either question while
leaving both bodies where they are.
