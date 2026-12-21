# Why four?

[Gravity](../../README.md) · [Early Rules of attraction](README.md) ·
[What failed](../README.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

If we double the distance between two bodies, where could a factor of four come
from? We can get it by asking **what proportions bring a mixture of two
Collections closest to the present**.

This gives the same fraction we got from
[two projections](../present/gravity_and_the_present.md). This time we can find
the fraction using just the answers to Similarity questions. We still need a
physical Rule to say what moves.

## A tie at two gaps

Let $T$ be the new present, $P$ the previous mark, and $A,B$ two material
Entities. As in
[§9 of the paper](../../../gravity_from_similarity.md#9-how-the-observer-can-carry-out-a-tick),
the time ruler is perpendicular to the line between the bodies.

Form two Collections.

- $H=(P,T)$ is half a ruler gap from $T$.
- $Z=(A,W)$ is half the separation of the bodies from $T$. Here $W$ is the
  [reflection of $B$ through $T$](equal_shares.md#can-we-ask-every-spatial-question-from-the-new-present).
  Since $(B,W)$ acts at $T$, replacing $B$ by $A$ moves the midpoint by half the
  step from $B$ to $A$.

Put the bodies **two ruler gaps apart**. Then $TZ$ is twice $TH$. We want to mix
$H$ and $Z$ so as to get as close as possible to $T$.

Try four copies of $H$ and one of $Z$. How can we tell if we have the right
proportions? Change one entry in each direction. Give the Observer two lists.

| List | Copies of $H$ | Copies of $Z$ | Copies of $T$ |
| ---- | ------------: | ------------: | ------------: |
| $L$  |             5 |             0 |             3 |
| $Q$  |             3 |             2 |             3 |

The copies of $T$ fill out each list to eight. Pair the eight entries down to
four, then two, then one. Repeated references to the same participant keep that
participant. Now ask one question.

> Is $T$ more similar to $L$ or to $Q$?

![From T, L is five steps down. Q is three steps down and four across. Both are five steps away. The midpoint of L and Q is four steps down and two across.](../figures/three_four_five.svg)

_Figure 1._ The unit in this drawing is $TH/8$. The green point is the mean of
the two lists. It has four copies of $H$, one of $Z$ and the same padding.

$L$ is five units down. $Q$ is three down and four across, since each copy of
$Z$ counts for two units across. By
[Pythagoras](../../../../space/space_from_reason_alone.md#45-the-pythagorean-theorem),
$3^2+4^2=5^2$. **It's a tie.** The midpoint of the two lists is the closest
point to $T$ on their line. This is the
[midpoint and tie of §37](../../../../space/formalized.md#37-proof-of-the-perpendicular-point-and-shared-center-t6).
Removing the common padding stretches the entire line away from $T$ by the same
factor. The closest proportions stay the same.

The bodies supplied **one entry out of five** in the trial mixture before
padding. This is the $1/5$ that the projections gave at two gaps. The ratio of
body entries to clock entries is **one to four**. Those two numbers answer
different questions.

## The general question

Write $h=PT$ and $R=AB$. Try $q$ copies of $H$ and $p$ copies of $Z$, with both
counts positive. Take the next power of two $K$ at least as large as $p+q$. Pad
both lists with $K-p-q$ copies of $T$.

| List | Copies of $H$ | Copies of $Z$ |
| ---- | ------------: | ------------: |
| $L$  |         $q+1$ |         $p-1$ |
| $Q$  |         $q-1$ |         $p+1$ |

The subject is always $T$. Take $T,P,A$ as representatives of $T,L,Q$,
respectively. The two lists are distinct, since the numbers of references to $A$
differ. Each list contains a label other than $T$.

The two arms are perpendicular. Apply Pythagoras to each list and subtract.

$$
\begin{aligned}
4K^2 TL^2&=(q+1)^2h^2+(p-1)^2R^2,\\
4K^2 TQ^2&=(q-1)^2h^2+(p+1)^2R^2,\\
K^2(TL^2-TQ^2)&=q h^2-p R^2.
\end{aligned}
$$

At a tie the ratio and the share are therefore

$$
\boxed{\frac{p}{q}=\frac{h^2}{R^2}},
\qquad
\boxed{\frac{p}{p+q}=\frac{h^2}{h^2+R^2}}.
$$

**Double $R$ and the ratio quarters exactly.** The share approaches that
behavior as $R$ grows. No measured constant or choice of an exponent occurs in
the comparison.

|     $R/h$ | Clock entries | Body entries |  Ratio |  Share |
| --------: | ------------: | -----------: | -----: | -----: |
|         1 |             1 |            1 |    $1$ |  $1/2$ |
| $\sqrt 2$ |             2 |            1 |  $1/2$ |  $1/3$ |
|     $3/2$ |             9 |            4 |  $4/9$ | $4/13$ |
|         2 |             4 |            1 |  $1/4$ |  $1/5$ |
|         3 |             9 |            1 |  $1/9$ | $1/10$ |
|         4 |            16 |            1 | $1/16$ | $1/17$ |

A positive sign in the last line of the calculation means $Q$ is closer.
Increase the proportion of $Z$. A negative sign means decrease it. This tests
any proposed rational share with one question, even when the share itself has no
finite binary expansion.

## Is this really the closest mixture?

If the share of $Z$ is $s$, the squared distance of the unpadded mixture from
$T$ is

$$
D(s)=\frac{(1-s)^2h^2+s^2R^2}{4}.
$$

Let $s_*=h^2/(h^2+R^2)$. Completing the square gives

$$
D(s)-D(s_*)=\frac{h^2+R^2}{4}(s-s_*)^2.
$$

Every other proportion is farther from the present. An actual finite Collection
of $H$ and $Z$ can only give a proportion with a power of two in the
denominator. The closest point on the full segment need not itself be such a
Collection. The list test locates it to any requested accuracy. If $R^2/h^2$ is
irrational there is no exact integer tie.

## How does that make something fall?

There is an important choice here. Suppose we simply move each body by the share
$s_*$ of its separation from the other. Then the step is

$$
R s_* = \frac{R h^2}{h^2+R^2}.
$$

Far away that falls as $1/R$. We have lost a power of distance.

Look again at Figure 1. Start at five down, the position we get with five clock
entries. The closest mixture is four down and two across. We gained two units
across, but **we gave up one unit down**. Which of these changes should govern
the motion?

In the unpadded drawing, going from $H$ to the closest mixture gains $s_* R/2$
along the bodies' line and gives up $s_* h/2$ along the ruler. Double both to
undo the original halving. The
[smooth proposal](../present/gravity_and_the_present.md) takes the amount given
up along the ruler and adds that much to the step toward the other body. That
gives $h s_*=h^3/(h^2+R^2)$, approaching an inverse square. Turning that length
to point along the line between the bodies is still a
[construction problem](../present/finite_decisions.md).

### Which four would we measure?

At the closest mixture, divide the amount given up along the ruler by the amount
**remaining** along it. In Figure 1 that's one unit divided by four. In general
it is $s_* /(1-s_*)=h^2/R^2$. If we take this ratio of one ruler gap for the
extra step, we get $h^3/R^2$ exactly.

|                   Separation | Step using the ratio | Step using the share |
| ---------------------------: | -------------------: | -------------------: |
|                         $2h$ |                $h/4$ |                $h/5$ |
|                         $4h$ |               $h/16$ |               $h/17$ |
| First step divided by second |                  $4$ |               $17/5$ |

So the [four-distance experiment](four_distances.md) asks a real physical
question. Does the body respond to the ratio, to the share, or to something
else? The exact ratio grows without bound at close approach and has the same
finite construction problem. A tie by itself cannot choose between these Rules.

Could a third body settle the choice? The [two triangles](three_bodies.md) show
what happens if each body considers all its companions in a single mixture. A
right angle singles out the inverse square under that proposal. Opening the
angle exposes a conflict with keeping the center at rest.

### A finite choice

There is a finite way to use the test for the
[equal-share Rule](equal_shares.md). Use one body entry. Try clock entries in
square arrays, starting with two rows of two. Stop at the first array of $n$
rows of $n$ entries for which $T$ favors $Q$ or ties.

$$
n^2h^2\ge R^2\quad\Longleftrightarrow\quad nh\ge R.
$$

Give each body the share $1/(1+n^2)$ of **one of the $n$ equal parts of the line
between them**. At exactly $n$ gaps that part is one gap and we have an exact
tie. Between thresholds the test rounds up. Choosing square arrays, requiring
proper parts, making the step attractive, and adding it to the previous motion
are physical choices. The space paper fixes the answer to each question. It
leaves those choices open.

For example, at the diagonal of a unit square the exact tie needs two clock
entries. The first permitted square array has four. Thus the closest share is
$1/3$ and the finite Rule uses $1/5$ of half the diagonal. We can
[test the distinction with a square](square_test.md) without first measuring
$h$.

## Two other ways to see the square

### Opposite answers in the original rectangle

In the
[original rectangle](../present/gravity_and_the_present.md#the-new-question) put
$X=(T,A)$ and $Y=(P,B)$ at opposite corners. The top midpoint $U=(T,(A,B))$
favors $X$. The right midpoint $V=(B,(T,P))$ favors $Y$.

Mix $q$ copies of $U$ and $p$ copies of $V$. Pad to $K$ with the center $(X,Y)$,
which ties the corners. Ask the result $S$ about $X,Y$. Representatives $T,A,B$
work. Each mixture has both $A$ and $B$ in its support.

The
[affine difference in §27](../../../../space/formalized.md#27-proof-of-the-converse-t1)
averages exactly over subjects. At $U$ the difference of squared distances to
$Y$ and $X$ is $h^2/4$. At $V$ it is $-R^2/4$. Thus

$$
SY^2-SX^2=\frac{q h^2-p R^2}{4K}.
$$

The same counts give a tie. In this version no temporary reflection is needed.
In the first version the new present itself asks the question.

### What a Collection leaves out

Let $M=(A,B)$. The
[parallelogram identity](../../../../space/formalized.md#25-proof-of-the-parallelogram-identity)
gives the following result for any position of $T$, even off the perpendicular
bisector.

$$
\frac{TA^2+TB^2}{2}-TM^2=\frac{AB^2}{4}.
$$

This measures how much of the average squared difference from $T$ we leave out
by replacing the members with their Collection. Apply it to $P,T$ too. The
results are $R^2/4$ and $h^2/4$. Their ratio gives the same inverse square. Here
the calculation works even for a tilted ruler.

Could we have used some other way of scoring a difference? Suppose the score $f$
depends only on distance, is nonnegative and starts at zero. Add one
requirement.

> The amount left out when we replace two members by their Collection must be
> the same wherever we view the pair from.

Put the members at distance $a$ on either side of their midpoint. Viewed from
that midpoint, the amount left out is $f(a)$. Viewed from distance $b$ along the
perpendicular bisector, it is $f(\sqrt{a^2+b^2})-f(b)$. Equating the two shows
that $g(x)=f(\sqrt{x})$ adds on nonnegative arguments.

Since $g$ is nonnegative, adding a positive argument cannot decrease it. Adding
equal parts gives $g(x)=xg(1)$ on the nonnegative rationals. Trapping a real
number between rationals gives the same result there. So $f(a)=f(1)a^2$. The
common factor cancels in a ratio for every nonzero score.

This last requirement concerns a numerical score. It goes beyond the ordinal
Similarity axioms. The two list comparisons above use the answers directly and
need no such requirement.

## Checking the reasoning

The [Lean proof of the 3–4–5 example](../checks/AtThePresent.lean#L201) starts
with the two bodies tying the reference points $D,E$ of §9.1. The midpoint
decisions $M(P,(T,D),(D,E))$ say that $P-T=(D-E)/2$, as on that clock. Together
these decisions imply perpendicularity. The decisions $M(B,T,W)$ place the
reflection. Under these hypotheses the two lists tie **if and only if**
$AB=2PT$.

The same file [checks Participation](../checks/AtThePresent.lean#L119) and
[the tie for arbitrary positive counts](../checks/AtThePresent.lean#L161). It
expands $H$ and $Z$ into their two members, giving $2K$ leaves. It also checks
the closest proportion, the rectangle calculation and the
[square experiment](square_test.md).
[CollectionLoss.lean](../checks/CollectionLoss.lean) checks uniqueness of the
score and uses the
[space paper's median identity](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Representation/Euclidean.lean#L30)
to verify the ratio. The physical interpretation of the motion remains a
hypothesis.

For a fresh checkout, the
[space proof instructions](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/README.md#check-the-proofs)
explain how to fetch the precompiled dependencies. From the repository root, run

```sh
cd space/lean/ReasonSpace
lake build ReasonSpace.Consequences.Geometry.Cross
lake env lean ../../../physics/gravity/notes/checks/AtThePresent.lean
lake env lean ../../../physics/gravity/notes/checks/CollectionLoss.lean
```
