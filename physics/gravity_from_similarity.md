# Gravity from Similarity: How Could We Tell That Something Fell?

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 20, 2026_

## Abstract

Three points on a line pull one another closer. Can the Observer tell that
anything happened by looking only at the three points? In our first experiment
all three gaps shrink and every Similarity question still has the same answer.

We propose a rule in which a third point can weaken the attraction of a pair.
One tick then changes a tie into a preference. We construct the motion using
Collections and a clock, derive a sense in which the number of individuals
measures inertia, and exhibit two bodies that orbit their common midpoint for
arbitrarily many ticks. The rule is a physical hypothesis. The axioms of space
and time let us carry it out and test its consequences.

## 1. An experiment with three points

Put $B$ a quarter of the way from $A$ to $C$. Ask $B$ a question.

> Are you more similar to $A$ or to the Collection $(A,C)$?

It's a tie. The Collection acts halfway between $A$ and $C$, so $B$ is exactly
halfway between $A$ and the Collection. We can ask that question with just the
three points. We can pick $B$ for the subject, $A$ for the first alternative and
$C$ from the second.

Now release the three points from rest. Suppose that at the next reading of a
clock, every pair is closer together. What will $B$ say?

![Three arrangements with A and C aligned. B stays at one quarter under equal fractional pulls and moves to three eighths under the proposed rule.](figures/three_answers.svg)

_Figure 1._ The two lower drawings have been enlarged and shifted to align their
ends with the first. The open diamond is the mark of a Collection. Only in the
last row does $B$ change its answer.

We will construct both outcomes. In the middle row, even an Observer who could
ask **every** permissible question about the three points and their Collections
would find no evidence of the fall in those answers. In the last row, the one
question we have already asked suffices.

## 2. What would the point have done on its own?

In [Space From Reason Alone](../space/space_from_reason_alone.md), the Observer
extends a line by making the last point the midpoint of its neighbor and a new
point. Let's use the same construction to continue a motion.

Write $M(P,X,F)$ for two decisions.

1. $X$ is equally similar to $P$ and $F$.
2. $P$ is equally similar to $X$ and $(P,F)$.

Together they place $X$ exactly halfway between $P$ and $F$. The first decision
alone would let the three form a triangle.

[Relational Foundations of Observable Time](../time/relational_foundations_of_observable_time.md)
lets the Observer change the Similarity relationships of an existing Entity and
set rules that respond to particular changes. A hand returning to a stop can
cause the creation of a clock mark. We take one return as our unit of time.

Suppose we have retained the position $P$ of a body one tick ago and its
position $X$ now. If we make $M(P,X,F)$ hold at the next reading, the body takes
another step of exactly the same size in exactly the same direction. If it was
at rest, it stays put. The two decisions that extend a ruler give us a rule for
inertia, which we'll call **persistence of motion**.

Here and below a body is one individual Entity selected to take part in the
rule. The clock and the records have other jobs. An Entity has no intrinsic
label saying that it attracts anything. The Observer specifies which individuals
the rule acts on, just as it specifies which one is the hand of the clock. We
keep that choice fixed.

There is a small difficulty with $P$. Once the body has moved, we can't ask it
where it used to be. And if it stays put, we can't create another individual on
top of it to mark the spot. Section 9 gives a way to retain each position as a
Collection of two individuals elsewhere. This also lets us compare successive
readings in the same drawing.

## 3. How could another body change that motion?

Consider a second body $Y$. The Collection $(X,Y)$ acts halfway between the two
bodies, even if there's nothing there. That midpoint gives each body a direction
to fall. We propose the following hypothesis.

> Gravity is a Rule by which the existence of a Collection influences the
> subsequent Similarity relationships of its members.

Consider $X$ together with $(X,Y)$. Call the result $Q=(X,(X,Y))$. Its mark is
one quarter of the way from $X$ to $Y$. Here is our first rule of attraction.

> Add the step from $X$ to $Q$ to the step the body was already taking.

If the body was at rest, it arrives where $Q$ acted at the start of the tick. If
it was moving away fast enough, it can still end up farther from $Y$ than it
began. What always points toward $Y$ is the **change in the step**.

![A body coasts one step to the right. The added step toward Y displaces its next position upward by a quarter of XY.](figures/change_of_step.svg)

_Figure 2._ The gray point shows the result of persistence alone. The two orange
arrows represent the same change. Only the blue points are successive positions
of the moving body.

We can even state the decision for a single companion without constructing the
gray point. Make

$$
M(P,(X,Q),F).
$$

In a drawing, this says $p+f=x+q$, or $f-x=(x-p)+(q-x)$. The same two midpoint
decisions that expressed persistence now express a turn. We use lowercase
letters for positions in a drawing and uppercase letters for the participants
that represent them.

Give $Y$ the same rule with the roles reversed. The two contributions are equal
in size and opposite in direction. With several companions we add the
contributions, taking them all from the same reading.

Why a quarter? It takes just two pairings and leaves two bodies released from
rest distinct after the first tick. A half would put both at their common
midpoint, violating Non-Coincidence. Many smaller choices would also work.

## 4. A fall that leaves every answer alone

Try this first rule on $A,B,C$ at positions $0,4,16$. The numbers are for our
drawing. The Observer can make the arrangement by requiring $M(A,B,(A,C))$.

- $A$ takes a step of $1+4=5$ to the right.
- $B$ takes a step of $3-1=2$ to the right.
- $C$ takes a step of $4+3=7$ to the left.

The new positions are $5,6,9$. The three gaps have gone from $4,12,16$ to
$1,3,4$. The Collection $(A,C)$ now acts at $7$. At $6$, $B$ still ties $A$ and
$(A,C)$.

**Proposition 1 (uniform attraction).** Suppose $n$ bodies start at rest and
every partner contributes the same fraction $c$ of the directed gap to it. If
$nc\ne 1$, the first step preserves every Similarity answer formed entirely from
the bodies.

**Proof.** Write $g$ for the arithmetic mean of their positions. The next
position of body $i$ is

$$
x_i' = x_i + c\sum_{j\ne i}(x_j-x_i)
     = g+(1-nc)(x_i-g).
$$

Thus every gap is multiplied by the same positive number $|1-nc|$. Every
Collection follows the same transformation, since taking a midpoint commutes
with it. This holds all the way down any finite nesting. All comparisons
therefore keep their answers. If $nc=1$ and there are at least two bodies, the
proposed destinations coincide instead. $\square$

The restriction on the questions matters. Comparing a gap with the distance
between two fixed clock marks can reveal the contraction. Asking about the
bodies alone cannot. This is the freedom to rescale a drawing in Section 37.1 of
the space paper, applied to the subsystem we are watching.

## 5. Let a third body have a say

To change the shape of the arrangement, let's use Similarity to decide how
strongly each pair attracts. Ask this about each pair.

> Is there another body that both members of this pair favor over each other?

$A$ favors $B$ over $C$, and $C$ favors $B$ over $A$. So for $A,C$ the answer is
yes. For $A,B$ the answer is no. It's also no for $B,C$.

Let's give that distinction a physical consequence.

> For each other body that both members strictly favor over one another, halve
> the contribution they make to each other's change of motion.

A tie doesn't count. Halving takes one more Collection. Replace $Q$ by $(X,Q)$
each time the answer is yes. In the other direction do the same starting from
$Y$. On a line the bodies that count are exactly those strictly between the two.
In a plane a body off the line can count too.

For the three points of our experiment this changes the fraction for $A,C$ from
a quarter to an eighth. Release the original arrangement again.

| Body | Start | Step to the right | Step to the left | Finish |
| ---- | ----: | ----------------: | ---------------: | -----: |
| $A$  |     0 |             $1+2$ |                0 |      3 |
| $B$  |     4 |                 3 |                1 |      6 |
| $C$  |    16 |                 0 |            $2+3$ |     11 |

Now $(A,C)$ acts at $7$. From $B$ the gap to $A$ is $3$ and the gap to the
Collection is $1$. **The tie has become a preference for the Collection.**

Look at what happened to $B$ itself. In both experiments it went from $4$ to
$6$. Even the mark of $(A,C)$ finished at $7$ both times. The difference in
$B$'s answer came entirely from where $A$ ended up.

**Proposition 2 (the middle body).** If $B$ starts anywhere strictly between $A$
and $C$ and all three start at rest, one tick takes $B$ halfway from its
original fraction of the span to the fraction $1/2$.

**Proof.** Draw $A,B,C$ at $0,s,1$ with $0<s<1$. Their new positions are

$$
a'=\tfrac18+\tfrac{s}{4},\qquad
b'=\tfrac14+\tfrac{s}{2},\qquad
c'=\tfrac58+\tfrac{s}{4}.
$$

The new span is $1/2$. Within it the fraction belonging to $B$ is

$$
\frac{b'-a'}{c'-a'}=\frac14+\frac{s}{2}
=\frac{s+1/2}{2}.
$$

This is still strictly between the ends. $\square$

At $s=1/4$ we get the $3/8$ in Figure 1. At $s=1/2$ the shape stays the same. We
cannot keep applying this proposition at successive ticks, since the bodies now
have motions of their own.

## 6. The rule at any reading

For bodies $i$ and $j$ let $k_{ij}$ count the other bodies $h$ for which both
comparisons hold at the present reading.

$$
ih < ij \qquad\text{and}\qquad jh < ji.
$$

Here $ih$ means the difference between the two individuals. Each comparison uses
three distinct bodies. We count each individual once, regardless of how many
Collections the Observer forms with it.

The complete rule in a Euclidean drawing is

$$
x_i(t+1)=2x_i(t)-x_i(t-1)
  +\sum_{j\ne i}\frac{x_j(t)-x_i(t)}{2^{2+k_{ij}(t)}}.
$$

The first two terms extend the previous step. Every summand is the change
constructed in Section 3 with the additional halvings of Section 5. Only the
designated bodies enter the sum and the counts. The rule needs two readings to
start. At rest we use the same position twice.

For example, at the second tick of our experiment $B$ is moving two units to the
right. Its neighbors are now three units to the left and five to the right. Its
next step is $2-3/4+5/4=5/2$. The full result is

$$
(a'',b'',c'')=(31/4,17/2,15/4).
$$

$C$ has passed both other bodies in the ordering. A tick specifies what we find
at the next reading. It says nothing about a continuous path between readings.

There is a genuine limit on the rule. If two individuals have the same proposed
destination at a reading, the model stops. For example, four bodies equally far
from one another have no strict preferences. If released from rest, all four
would arrive at the same place by Proposition 1. We have given no rule for a
collision.

## 7. How much inertia does a pair have?

Consider $A$ and $B$ together in the first tick of Section 5. Their midpoint
went from $2$ to $9/2$, a step of $5/2$ to the right. Meanwhile $C$ moved $5$ to
the left. Why did the pair move exactly half as far?

The pull of $A$ on $B$ and the pull of $B$ on $A$ cancel in their sum. What
remains is the contribution from $C$ to each, divided by two because we are
following the midpoint. In the opposite direction $C$ receives the full sum with
the sign reversed.

**Proposition 3 (inertia of a group).** Divide all the bodies into two nonempty
groups $S,T$. Write $g_S,g_T$ for their arithmetic centers and
$\Delta^2 x=x(t+1)-2x(t)+x(t-1)$ for the change in a step. Then

$$
|S|\,\Delta^2 g_S=-|T|\,\Delta^2 g_T.
$$

**Proof.** The same individuals count for $k_{ij}$ and $k_{ji}$. Therefore each
contribution to $i$ is the negative of the corresponding contribution to $j$.
Summing over $S$ cancels every internal pair. The terms left across the division
occur with opposite signs in the sum over $T$. The sum over each group is its
size times the change in its center's step. $\square$

In particular, the center of all the bodies continues its motion unchanged. For
a given total contribution from outside a group, doubling the number of members
halves the change in its center's step. In this sense **the number of
individuals measures inertial mass**. We gave $A$, $B$ and $C$ the same rule.
The pair has twice the inertia of $C$ simply because it has two members.

There are two qualifications. First, the arithmetic center of a triangle gives
each vertex a third of the weight. The Collection $(A,(B,C))$ gives half to $A$.
No regrouping can fix this. Every share in a finite Collection is an integer
divided by a power of two. None can equal a third. The mean is useful in the
proof even when the Observer has no Collection for it.

Second, two groups of the same size can exert different pulls. Adding a body can
weaken an existing attraction. For a fixed count, doubling the gap between two
bodies doubles their contribution to each other's motion.

## 8. Can two bodies keep falling without getting closer?

Take just two gravitating bodies in a plane. Start them on opposite sides of
their common midpoint $O$. At the next reading put them on opposite sides again,
with the same midpoint and radius. We get to choose these first two
arrangements. After that the rule takes over.

Let $U,V$ be the first two positions of one body. How far should we turn the
pair? Form $K=(O,U)$ and require

$$
OV=OU,\qquad VK=VU.
$$

The second tie puts $V$ above or below the point three quarters of the way from
$O$ to $U$. Either side works. For example, draw $O$ at the origin, $U$ at
$(4,0)$ and $V$ at $(3,\sqrt{7})$. The other body is at $(-4,0)$ and then
$(-3,-\sqrt{7})$.

![The first body's three successive positions are on a circle. The previous and next positions are reflections across the current radius. The second body is opposite at each reading.](figures/orbit.svg)

_Figure 3._ At the middle reading the body at $V$ is pulled toward its companion
across $O$. The midpoint of the old and new positions lies three quarters of the
way from $O$ to $V$.

**Proposition 4 (an orbit).** With this start the two bodies remain opposite, at
the same nonzero distance from one another, for any finite number of ticks.

**Proof.** Use $O$ as origin. The center stays fixed by Proposition 3. Write
$u,v$ for the first body's successive positions. The two ties say

$$
\|u\|=\|v\|=r>0,\qquad u\cdot v=3r^2/4.
$$

Indeed, expanding $\|v-u/2\|^2=\|v-u\|^2$ gives the dot product. The only
companion is at $-v$. Its contribution is $(-v-v)/4=-v/2$. Hence the next
position is

$$
w=2v-u-v/2=\tfrac32v-u.
$$

Now $v\cdot w=3r^2/4$ and $\|w\|^2=(9/4+1-9/4)r^2=r^2$. Thus $v,w$ satisfy the
same two conditions as $u,v$. Induction proves the claim. $\square$

In fact $w$ is the reflection of $u$ across the line through $O$ and $v$. The
body turns by the same angle at every tick.

Without attraction, the next position would be $2v-u$. Since $\|2v-u\|^2=2r^2$,
the gap between the bodies would grow from $2r$ to $2\sqrt{2}r$ in one tick.

With only the two current bodies there isn't even a permissible Similarity
question. With the earlier positions recorded, the Observer can test $M(U,V,W)$.
The first decision gives a tie. The second fails. The gap from $U$ to $V$
exceeds the gap from $U$ to $(U,W)$, as we can also see from the right triangle
in Figure 3.

## 9. How the Observer can carry out a tick

The formula in Section 6 describes a whole new drawing at once. Each Change acts
on one existing Entity. By the time we move the second body, the first may have
left the very position we need. Here is a construction that keeps the old
answers available until everyone has moved.

We use the [formal space paper](../space/formalized.md), in particular T1, T3,
T5 and T8. Distinct positions give consistent answers. Keeping old positions
fixed preserves all their answers. A Collection acts at its members' midpoint,
and the two decisions $M$ force a midpoint whenever the questions are
permissible.

### 9.1 How to keep a position

Use two fixed points $D,E$. Keep every body equally similar to $D$ and $E$ at
the readings. In a drawing put the line through $D,E$ upright and give them
heights $-1,1$. The bodies are at height zero. We can give this level as many
dimensions as the experiment needs by taking one extra dimension for the clock.

Make $M(D,E,U_0)$ and $M(E,U_{-1},U_0)$. Thus $U_{-1},U_0$ are at heights $2,3$.
Use them as the two initial anchors of the time paper's clock. Its successive
marks $U_1,U_2,\ldots$ have heights $4,5,\ldots$. The clock rule selects only
its own marks. The Observer keeps track of which record belongs to which body
and clock mark, just as it keeps track of the hand. Our construction assumes
these associations are available to the rule.

At reading $t$, for each body $X$ create one record $R$ by deciding

$$
M(U_t,X,R).
$$

Now the Collection $(U_t,R)$ represents the position of $X$, even after $X$
moves away. The record has height opposite to the clock mark. Different dates
use different heights. At one date the bodies are distinct, so their reflections
$R$ are distinct too. This proves the places are free before we ask for the
creations.

![Two clock marks above the bodies have corresponding records below. The two sloping segments have the old and new positions of the same body as their midpoints.](figures/records.svg)

_Figure 4._ The open circle shows the earlier position of the body. It is still
available as the Collection of the first clock mark and its record.

At setup record the earlier arrangement using $U_{-1}$, then set the bodies at
their starting positions. For release from rest leave them where they are. In
the orbit experiment let $U$ be the first body's recorded position and $O$ the
Collection of the two recorded positions. Move the first body by the two ties of
Section 8, keeping it equally similar to $D,E$. Move the second so $O$ is the
midpoint of the two. Both destinations are free. The records supply distinct
representatives even for a question involving $O$, $U$ and the moving body.

### 9.2 How to compare two sums of steps

Here is a useful way to translate the arithmetic in the proof back into
Similarity decisions. Suppose two sums of positions have integer coefficients
and the same total coefficient on each side. Move negative terms across the
equality. Both lists now have the same length, counting repetitions.

Append $D,E,U_{-1}$ to both lists and then enough copies of $D$ to make their
common length a power of two. Pair neighboring entries, pair the results and
continue until each side has one participant. If a pairing would take a
participant with itself, just retain that participant. Each final mark is the
mean of its padded list, so the marks agree exactly when the original sums
agree.

Call the results $L,N$. If they name the same participant we are done. Otherwise
test

$$
M(L,N,(L,N)).
$$

This says $n=(l+(l+n)/2)/2$, equivalent to $n=l$. The participants in each
question are distinct since $L,N$ have different contribution lists. Each
contains the three appended individuals, so we can pick a separate
representative for each role. This is why we padded both lists even when their
lengths already agreed.

For example, with one companion and no extra halvings, the decision for the next
position $f$ is

$$
4f+4p=7x+y.
$$

Both sides have eight entries before padding. In general, multiply the rule by
the largest power of two appearing as a denominator. The two sides have equal
total coefficients because the persistence terms have total coefficient one and
each added difference has total zero.

To test whether two bodies would land together, compare the two expressions in
their old records. To move a body, put it on the left and require the two ties.
The equation fixes its position uniquely.

### 9.3 How to move one body at a time

Each tick takes three passes through the bodies in the same order.

1. Record every position. Test each pair of destinations as in Section 9.2. Stop
   if any coincide.
2. Move each body halfway between its recorded position and $E$. These temporary
   positions are distinct. All lie at height $1/2$, where the apparatus has no
   points.
3. Move each body to its destination. We can still make every comparison using
   one record per body. All recorded positions have height zero, so the rule
   gives destinations at height zero. Step 2 cleared that level.
4. Extend the clock by one mark.

Even two bodies exchanging places stay distinct throughout. We read the motion
only at the clock marks, after the temporary moves are over.

To give each operation its own trigger, start with $T_0=U_0$ and form
$T_j=(U_{-1},T_{j-1})$ for $1\le j\le 3n$. Take the hand $H$ through the stops

$$
M(U_{-1},H,T_j),\qquad j=1,\ldots,3n,
$$

then home to $M(U_{-1},H,U_0)$. All these stops lie strictly between the initial
anchors and are distinct. On the clock line each entry into $HU_{-1}=HT_j$
identifies just one stop. Each question can use $U_{-1},H,U_0$ as
representatives.

The three runs of $n$ stops trigger the recordings, temporary moves and final
moves, one per stop. The Observer checks for collisions before the moves.
Returning home creates the clock mark. Each sweep takes finite work and can be
repeated as long as the destinations stay distinct. For the orbit in Section 8
this includes every finite number of returns.

## 10. What would gravity be?

The space paper tells us where a Collection acts. The time paper lets the
Observer make one change cause another. The Observer still has to decide which
change to cause. Persistence and a quarter step toward each companion already
give us the orbit.

The extra halving gives $B$ two jobs in Figure 1. By being where it is, $B$
weakens the attraction between $A$ and $C$. By answering one Similarity
question, $B$ lets us see the result.

> Space is the arrangement of Similarity relationships. Motion is the Change of
> those relationships over time. Gravity could be the tendency of those
> relationships to change in favor of greater Similarity between existing
> things.

The orbit shows why we say _tendency_. The bodies stay the same distance apart
because they keep falling toward one another.
