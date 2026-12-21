# What if we compare launches at the same speed?

> **[Traditional physics and experiments](../README.md)** · The launches are
> compared under an assumed distribution of motions and a gravitational law.

[Gravity](../../../README.md) ·
[Galaxies and unseen matter](../../topics/galaxies.md)

Release two little clouds from the same place. Aim one north and one east. After
subtracting the effect of the matter we can account for, do their volumes start
changing at the same rate?

Try requiring the same answer **whenever their launch speeds agree**. Let the
speeds be measured relative to the new present, in a sense we will make precise.
Leave open what happens if we launch one cloud faster.

There is room for exactly one more number at each place than in the
[comparison of all launches](../cosmology/expansion.md#what-if-the-observer-compares-two-launches).
We can give that number a Rule which lets it cluster and pull on the visible
matter. In an expanding universe it then dilutes just like cold matter. The
construction runs into trouble when two flows cross.

## Which way is at rest?

Use the drawing from the [motion Rule](../field/ten_velocities.md). Its squared
mechanism response to a coordinate step $v$ is

$$
D(v)=A^2-(v-w)^{\mathsf T}Q(v-w).
$$

At each place there is a step $w$ that maximizes this response. Relate every
trial to that step. In the smooth description the unit vector $U=(1,w)/A$ is
perpendicular, in the effective metric $g$, to the surface of the newest mark.
Normalize the reference light speed to one. A trial with unit velocity $u$ has
relative speed $s$ given by

$$
\gamma=-g(U,u)=\frac{A}{\sqrt{D(v)}},\qquad
s^2=1-\frac{1}{\gamma^2}.
$$

Thus the new comparison can use ratios of mechanism responses on a drawing at
one present. The present still advances by the same one mark everywhere.
Singling out $U$ for this Rule is a physical proposal. The axioms do not require
gravity to notice which surfaces we use.

## What the launches leave open

Start each cloud with no internal relative motion. From its initial
[focusing](../field/ten_velocities.md#what-changes-the-comparisons-themselves)
$F(u)=-V''/V$, subtract the contribution from the accounted matter. Write $T$
for its energy and momentum tensor and $T_{\mathrm{tr}}$ for its metric trace.
In four dimensions put

$$
L(u)=F(u)-8\pi\chi\big[T(u,u)+T_{\mathrm{tr}}/2\big],
\qquad E=G-8\pi\chi T.
$$

Here $G$ is the Einstein tensor and $\chi$ is the
[source normalization](../strength/source_strength.md). Trace reversal gives
$L(u)=E(u,u)+\operatorname{tr}_g E/2$.

At one nonzero speed compare opposite directions along each of three orthogonal
axes in the frame of $U$. This eliminates all three mixed space and time
components of $E$. Equality along the axes makes the three diagonal spatial
components equal. Compare a bisector of each pair of axes to an axis. This sets
the three off-diagonal spatial components to zero. These nine moving trials and
one resting trial give, for _every_ velocity,

$$
E_{ab}=qU_aU_b+P g_{ab},
\qquad
L(\gamma)=q(\gamma^2-1/2)+P.
$$

The speed dependence is fixed. For any $\gamma>1$ we have

$$
q=\frac{L(\gamma)-L(1)}{\gamma^2-1},\qquad
P=L(1)-\tfrac12 q.
$$

With the earlier comparison even launches at different speeds have to agree, so
$q=0$. With only the direction test **both** $q$ and $P$ can vary.

## One more Rule

Require neighboring places and successive presents to agree on the second number
$P$. Call its common value $-\Lambda$. This choice leaves the value open. Assume
the accounted matter conserves energy and momentum separately. The contracted
Bianchi identity now gives

$$
G_{ab}+\Lambda g_{ab}=8\pi\chi T_{ab}+qU_aU_b,
\qquad \nabla_a(qU^a U^b)=0.
$$

Contract with $U_b$. Since $U_b\nabla_a U^b=0$ we get $\nabla_a(qU^a)=0$. The
rest of the equation gives $U^a\nabla_a U^b=0$ wherever $q\ne0$.

So the step that maximizes the response has to be a free step there. And **the
excess $q$ times the volume carried along by those steps stays the same**. One
could start by requiring those two properties instead. In that case the same
identity forces $P$ to be constant. In a homogeneous expansion by a factor $a$,
$q=q_0/a^3$ if we take $a=1$ at the reference present. In a shrinking volume $q$
grows. To model an attractive cold component we also choose $q\ge0$ initially.

This is one way to get the extra term used in
[calculating growth](../cosmology/growing_structure.md). In the smooth regime it
has the dynamics of irrotational pressureless matter. There are precedents.
[Mukohyama](https://arxiv.org/abs/0905.3563) obtains a related term with a
global constraint on its density.
[Chamseddine and Mukhanov](https://arxiv.org/abs/1308.5410) show how a scalar
velocity potential gives this dilution law. We have assumed no global
cancellation of the density and introduced no auxiliary metric.

What have we saved? We need no new strength per unit of $q$. We still have to
specify its initial distribution consistently with the gravitational
constraints, including its size relative to the visible sources. A perfectly
uniform initial universe stays uniform under a symmetric deterministic Rule. We
have not obtained the seeds of clumping or the amount of unseen matter.

## A test in a galaxy

Try to make a static spherical halo with this extra term alone around a
stationary source. Take the accounted sources to have no radial energy flow.
Spherical symmetry leaves $U$ no preferred tangential direction. The static
field equation requires the net radial flow $qU^0 U^r$ to vanish as well.
Wherever $q>0$ the extra component has to be stationary.

In static coordinates write $g_{tt}=-A(r)^2$ and use areal radius $r$. A
stationary body's radial acceleration required to hold position is $g^{rr}A'/A$.
Thus the free step can be stationary only where $A'=0$. But a nonzero local
speed of a free circular orbit requires $v_c^2=rA'/A>0$. These two conditions
contradict each other.

**Drop the single stationary flow as a spherical halo model.** This is a
restriction on a specific form of equilibrium. Galaxies need not be exactly
spherical or stationary. A second problem persists in moving systems. Two
streams arriving at the same place can need different steps next. If the carried
volume goes to zero while $qV$ stays positive the single density diverges. This
is the [caustic problem](https://arxiv.org/abs/0906.5069). That paper studies
additional terms that might prevent it in a different theory.

## Let the motions cross

A possible replacement is to keep each incoming motion and let it continue
freely, with its own carried strength. At a crossing we add their contributions
to focusing. In any local frame this means

$$
G^{ab}+\Lambda g^{ab}=8\pi\chi T^{ab}
   +\sum_i q_i U_i^a U_i^b.
$$

Each $U_i$ is a unit free velocity, and $q_i$ is a nonnegative strength per unit
rest volume conserved along that flow. In a continuous distribution we integrate
over momentum. The smooth description is
[Einstein–Vlasov theory](https://arxiv.org/abs/1106.1367) for the extra
component, coupled gravitationally to the other matter. At a fold of a cold
sheet even a sum of streams can have singular density. Allowing crossings
preserves the motions but gives no general theorem of regularity.

This is a **change of Rule**. Different directions at the same speed can now
give different results. Also, the initial motion records carry real gravitating
energy. Calling them records does nothing by itself to distinguish them
experimentally from collisionless dark matter. We need to test both
[which readings they can produce](streams.md) and
[what has to be kept for the next present](keeping_motion.md).

[Sources and checks](../verification.md#motion-at-a-crossing)
