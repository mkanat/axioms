# Why four?

> **[Axiomatic derivations](README.md)** · In a prepared perpendicular drawing,
> a Similarity question compares two counted lists. The result fixes a
> proportion.

[Gravity](../../README.md) ·
[Early Rules of attraction](../topics/early_rules.md) ·
[The rectangle](rectangle.md)

_Research notes, December 20, 2026_

If we double the distance between two bodies, where could a factor of four come
from? We can get it by asking **what proportions bring a mixture of two
Collections closest to the present**.

The [rectangle](rectangle.md) gives the same share. Here we can test a proposed
proportion using just the answers to Similarity questions. We still need a
physical Rule to say what moves.

## A tie at two gaps

Let $T$ be the new present, $P$ the previous mark, and $A,B$ two material
Entities. As in
[§9 of the paper](../../../gravity_from_similarity.md#9-how-the-observer-can-carry-out-a-tick),
we prepare the time ruler perpendicular to the line between the bodies. This is
a condition of this construction.

Form two Collections.

- $H=(P,T)$ is half a ruler gap from $T$.
- $Z=(A,W)$ is half the separation of the bodies from $T$. Here $W$ is the
  [reflection of $B$ through $T$](constructions.md#can-we-ask-every-spatial-question-from-the-new-present).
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

## Two other ways to see the square

### Opposite answers in the original rectangle

In the [original rectangle](rectangle.md#the-new-question) put $X=(T,A)$ and
$Y=(P,B)$ at opposite corners. The top midpoint $U=(T,(A,B))$ favors $X$. The
right midpoint $V=(B,(T,P))$ favors $Y$.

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

The
[uniqueness argument for a numerical score](../rules/ratio_or_share.md#an-extra-condition-on-a-score)
requires an extra condition.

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
[square experiment](../rules/square_test.md).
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

## How does that make something fall?

The tie leaves the motion open. For the same two bodies we can
[construct two different next positions](../rules/three_bodies.md#two-ways-to-obey-the-same-trigger).

### Which four would we measure?

[Using the ratio or the share](../rules/ratio_or_share.md#which-four-would-we-measure)
leads to different predictions.

### A finite choice

[Counting square arrays](../rules/ratio_or_share.md#a-finite-choice) adds
another possible instruction.
