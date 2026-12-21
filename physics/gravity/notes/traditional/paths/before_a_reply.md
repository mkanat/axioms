# What can the source keep before a reply?

> **[Traditional physics and experiments](../README.md)** · The outgoing records
> use quantum state overlaps, a propagation model and assumptions about possible
> responses.

[Gravity](../../../README.md) ·
[Matter on different paths](../../topics/paths.md)

_Research notes, December 21, 2026_

Take [the pair of interferometers](one_pair.md). They let us split each body
along two paths and recombine it. When we change an angle at the recombination,
one exit gets brighter and dimmer. Call the size of that swing divided by the
sum of the maximum and minimum the **contrast**. Zero means a flat line. One
means the exit can go completely dark.

Let A be a source and B a probe. For this experiment we want to read the source
**before the probe can send anything back**. We can record the result of A's
experiment even before we choose what to do at B. We will still allow an earlier
[signal from A](../../rules/one_moving_step.md) to reach B.

Can B read a gravitational phase perfectly and leave A with some contrast? That
might seem easy if the phase is very small.

**Even an arbitrarily small difference can cost A all its contrast.** The key
condition is that B gets perfect contrast for each fixed path of A. With even a
little loss at B, the answer can be very different.

## Give the signal a record

We are adding a physical Rule. Allow a separate amplitude for each history and
each possible state of everything left outside the two paths. Join amplitudes
ending with the same records. Add the squared magnitudes for different,
distinguishable records. This is ordinary quantum interference. It doesn't
follow just from Change or Similarity.

Write the leftover amplitudes as one vector for each pair of paths.

|           | B takes 0 | B takes 1 |
| --------- | --------- | --------- |
| A takes 0 | $m_0$     | $n_0$     |
| A takes 1 | $m_1$     | $n_1$     |

Include any path phase in its vector. Assume the interaction preserves the
population in each path for every input, with no selection of favored results at
the end. All four vectors have length one. They may include many records, even
ones we will never read.

Write $\langle u,v\rangle=\sum_k\overline{u_k}v_k$ for the overlap of two
records. Interfere equally weighted alternatives with records $u,v$ and an extra
angle $a$ at one input. The fraction at an exit is

$$
\frac14\|u+e^{ia}v\|^2
=\frac12\left(1+\operatorname{Re}(e^{ia}\langle u,v\rangle)\right).
$$

The overlap tells us both the contrast and the shift. Distinguishable paths with
disjoint records have zero overlap, even when we ignore those records.

## What the direction of travel requires

Changing B's choice cannot affect any reading of A. The full fringe must stay
the same, including its position. Therefore

$$
\langle m_0,m_1\rangle=\langle n_0,n_1\rangle=t.
$$

Conversely this equality is enough to keep A's local readings unchanged in this
model. When B is ignored its two distinct paths contribute separately, with the
same multiplier on A's interference term. A change to B's readout also leaves
that sum unchanged. We never condition on a later outcome at B.

Write $V=|t|$ for the contrast at A and $w_i=\langle m_i,n_i\rangle$ for what B
measures with A fixed to $i$. Suppose $|w_i|=1$ for each $i$. Then
$n_i=w_i m_i$. The equality above becomes

$$
t=\overline{w_0}w_1 t.
$$

If $w_0\ne w_1$, this forces $t=0$.

## How good can both readings be?

Set $s_i=\sqrt{1-|w_i|^2}$. The exact limit in this model is

$$
\boxed{|w_0-w_1|\,V\ \le\
(s_0+s_1)\sqrt{1-V^2}.}
$$

One overlap, $u=\langle m_0,n_1\rangle$, has to agree with two estimates.

- Project both records onto $n_0$. Their projections contribute $w_0 t$ to $u$.
  The remainders have lengths $s_0$ and $\sqrt{1-V^2}$, so their contribution
  has magnitude at most the product.
- Project both onto $m_1$. This gives $t w_1$ with error at most
  $s_1\sqrt{1-V^2}$.

The separation of the estimates cannot exceed the sum of the two errors.
[Lean checks this calculation](../checks/pair.md) in a complex inner product
space of arbitrary dimension.

For example, let the probe give contrast $c$ for either choice and a difference
$\Omega$ between the two angles. For different readings we have

$$
V^2\le\frac{1-c^2}{1-c^2\cos^2(\Omega/2)}.
$$

A bound on the difference in exit populations at just one angle would miss the
sharp result at $c=1$.

## Reach the limit with two possible messages

Mark $w_0,w_1$ in the unit disk. For distinct points extend the line through
them to the circle. Call the ends $L,R$. Each reading is an average
$w_i=p_i L+(1-p_i)R$. Send the records

$$
m_i=(\sqrt{p_i},\sqrt{1-p_i}),\qquad
n_i=(L\sqrt{p_i},R\sqrt{1-p_i}).
$$

The probe adds one of two phases on its second path. The two source overlaps
agree and attain the limit. To check it, write $p_i=a_i^2$ and $1-p_i=b_i^2$
with nonnegative roots. For $D=|L-R|$,

$$
s_i=D a_i b_i,\qquad V=a_0a_1+b_0b_1,\qquad
\sqrt{1-V^2}=|a_0b_1-a_1b_0|.
$$

Substitute and expand. If the two readings coincide, the same record can be used
on both source paths. Extra unrelated path information can reduce $V$ from its
maximum.

For a [finite example](finite_phases.md) take $L,R=(3\pm4i)/5$ and $p_0=4/5$,
$p_1=1/5$. The probe gets $0.60\pm0.48i$ and the source retains four fifths
contrast. All the coefficients are algebraic. The example needs no infinitely
precise dial.

## What kind of signal was that?

In the last example A could have made an ordinary measurement with two possible
outcomes and sent the answer. Measuring the records in the displayed basis
leaves exactly the same joint statistics on A and B.

In fact **this works for every two-path probe in this one-way model.** The two
lists $m_0,m_1$ and $n_0,n_1$ have the same lengths and overlaps. The map
$m_i\mapsto n_i$ preserves the length of every linear combination, so it is
well-defined even when the two records are dependent. Extend it to a unitary $U$
on their combined span by matching orthonormal bases of the complements. In a
basis of eigenvectors, $U$ only adds a phase to each component.

Now A can measure the component label and send it. For outcome $k$ multiply each
source amplitude by the corresponding component of $m_i$. B adds the angle of
eigenvalue $k$ to its second path. Summing over $k$ reproduces every overlap in
the table. This reproduces the whole operation on the two bodies, including
correlations. It presumes the same two probe paths throughout. Starting with
independent bodies it cannot entangle them.

The last step uses a known
[argument for a single interaction](https://doi.org/10.1103/PhysRevD.97.125002).
See also [signal transmission](https://doi.org/10.1103/PhysRevD.101.036014) and
[a gravitational field calculation](https://doi.org/10.1103/PhysRevD.108.105019).
Here preservation of the path populations and the earlier reading of A put us in
that situation. Our measurement can disturb A. A random phase chosen
independently of A could never give $w_0\ne w_1$. That difference matters in
proposals to test
[measurement disturbance](https://doi.org/10.1103/PhysRevLett.133.180201) and
[conditional phase shifts](https://arxiv.org/abs/2611.12229v3).

## After a reply

Keep A available instead of finishing its experiment. A reversible operation can
copy its path label into a blank two-state record, carry the record to B, apply
a phase depending on both labels, bring the record back and undo the copy using
A. With no other copies left, all four histories again end with the same blank.
We recover [one angle per pair](one_pair.md). The operation cannot restore
fringes already read out at A.

This is an example of how the timing can work. It doesn't supply a physical
mechanism to return every gravitational signal. Two checks matter immediately.
[What if the probe has a third path?](third_path.md)
[Could an atom send out a fresh copy at every mark?](a_fresh_copy.md)

## What could keep the record?

Try letting the outgoing wave itself distinguish the paths. There is a
consistency check we can do before calculating the shape of any wave. How much
contrast must we give up for a specified response? The answer involves the
**difference between the two directions** of the experiment.

Use a list of changes, with entries that say how much of each change to make.
Include the apparatus. We are considering alternatives described by present
records. The Observer has no private copy of the earlier arrangement. Write
$R_{ij}$ for the phase response of change $i$ to change $j$ at unit amounts. A
delayed effect can make $R_{ij}$ different from $R_{ji}$.

Let $x,y$ be the lists for two paths. Suppose we add the same source $z$ on both
paths. Our
[one-way calculation](../propagation/twice_the_track.md#two-moving-steps) says
that the phase of $y$ relative to $x$ changes by $(y-x)^{\mathsf T}Rz$. Start
with opposite lists $(x-y)/2$ and $(y-x)/2$. Give them zero relative
gravitational phase. This assumes that reversing both signed disturbances leaves
their interaction unchanged. We set aside the phases due to the undisturbed
background. Add the same $(x+y)/2$ to each. We get

$$
\boxed{\phi(x,y)=(y-x)^{\mathsf T}R\frac{x+y}{2}.}
$$

When $R$ is symmetric we can give each path its own phase $x^{\mathsf T}Rx/2$.
This counts [each pair once](one_pair.md). When only the later body can respond,
the earlier experiment's local phase stays independent of the later choice.

### How much contrast?

Try a contrast factor $V(x,y)=\exp[-(y-x)^{\mathsf T}N(y-x)/2]$. The symmetric
matrix $N$ describes the cost of distinguishing the paths. Its entries can link
contributions at different marks. This is an extra proposal about records. It
also follows if the loss depends smoothly on the difference near zero and the
same record can be split into two independent parts, each with $1/\sqrt2$ of its
amplitude. The [calculation](../checks/pair.md#can-we-give-all-paths-records)
gives the condition

$$
\boxed{N-\frac i2(R-R^{\mathsf T})\ \text{is positive semidefinite}.}
$$

This means every combination of the records has nonnegative squared length. It
is necessary and sufficient if the proposed formula is to work for every finite
list of real disturbances.

For example, let A affect B by two radians per unit pair, with no reply. Put
$N_{AA}=a$, $N_{BB}=b$ and $N_{AB}=n$. Then

$$
a,b\ge0,\qquad ab\ge1+n^2.
$$

If we give both the same cost and set $n=0$, each cost must be at least one. Try
half that. For the three choices do nothing, give A a tenth, or give B a tenth,
every pair of readings separately looks possible. But the table of overlaps has
a negative eigenvalue.
[The numerical example](../checks/pair.md#try-three-choices) reproduces the
failure.

Why not always use the smallest total cost? If only A has been included so far,
the minimum is zero. After adding B the minimum requires cost one at A. We
cannot go back and change a fringe already read. We need one prescription whose
answers for earlier experiments survive extending the list.

### Let the waves supply the overlaps

For weak, smooth, conserved sources there is such a prescription. Form the
outgoing wave for the **difference** of the two histories. At each frequency add
the squared sizes of its two independent changes of shape. The resulting table
passes the positivity test. Its imaginary part has just the value required by
the difference between the two directions of the response.

With the usual vacuum choice for the incoming waves, the
[calculation](../checks/pair.md#which-waves-can-keep-a-record) gives

$$
\boxed{-\log V=\frac12\int_0^\infty
\frac{dE_{\mathrm{difference}}(\omega)}{\hbar\omega}.}
$$

Use the energy spectrum of **one wave obtained by subtracting the two waves
first**. Two identical waves cost no contrast even if either one carries a great
deal of energy.

This part uses established quantum field theory. See
[Danielson, Satishchandran and Wald](https://arxiv.org/abs/2112.10798) and
[Matsui](https://arxiv.org/abs/2607.20867) on the outgoing record, and
[the difference and average calculation](https://arxiv.org/abs/2610.25994). The
axioms don't select the vacuum. We can
[test what it predicts for a quiet hold](a_fresh_copy.md#what-if-only-the-outgoing-wave-keeps-a-record).

## What can one new mark add?

We can now do a version of the wave calculation with a **finite list of
pulses**. The Rule uses the present shape of the outgoing wave. A pulse sent
three ticks ago can still be there, three gaps farther out. We assume that
enough of the wave survives to read these relationships. No private record of
the past is needed by the Observer.

Take the example of a slow, compact apparatus. Write $Q_j$ for its
[table of squared projections](../waves/wave_power.md#a-rule-for-how-much-to-turn)
at mark $j$, weighted by inertia in phase units and with the common part
removed. Include the apparatus on **both** alternatives. A steady shape produces
no outgoing pulse. Two successive changes that differ give

$$
A_j=(Q_j-Q_{j-1})-(Q_{j-1}-Q_{j-2}).
$$

For the two alternatives use $d_j$ for the difference between their pulses and
$m_j$ for the average. A colon multiplies corresponding entries and adds. Write
$L=-\log V$ for the loss of contrast and $k=\chi/5$ in radian units. Here is the
proposed addition at mark $j$.

$$
\begin{aligned}
\Delta\phi_j &= k\,d_j:(m_{j-1}-m_j),\\
\Delta L_j &= \frac{k}{\pi}\left[
|d_j|^2-2\sum_{n=1}^{\lfloor j/2\rfloor}
\frac{d_j:d_{j-2n}}{(2n-1)(2n+1)}
\right].
\end{aligned}
$$

Put $j=0$ at the first pulse and supply the preceding average if the apparatus
was already moving. The phase here is the part due to the proposed response to
radiation. The ordinary phase due to a [steady pull](one_pair.md) still has to
be added.

For example, let the first pulse difference be $D$. Wait one tick with identical
pulses. Then give the third pulse a difference $D/3$ in the same direction. In
units of the first loss, the result is

$$
1+\frac19-\frac29=\frac89.
$$

Some contrast comes back. This can happen while the experiment stays open. Once
the paths have joined and all new pulses are the same, $d_j=0$. Every subsequent
addition vanishes. An exit count already read stays put.

### Why those fractions?

Use the
[response of an orbit](../waves/wave_power.md#what-comes-back-to-the-orbit) to
fix the part of the phase that changes sign when we exchange source and
receiver. Require the same calculation no matter when the experiment starts. Of
all the quadratic losses compatible with this response on arbitrarily long pulse
lists, **this is the least loss for every list at once**. Minimizing the loss
afresh at each mark would give a different answer and could change earlier
readings.

These are physical proposals. Even the distinction between odd and even delays
comes from the particular finite differences we chose. With the same phase
response a noisier record is possible. Changing how we calculate the wave at
each mark could change the least loss too.

There is a second way to get the same answer **when the shape starts and ends at
rest**. Let each wave mode carry positive energy and rotate its amplitude using
the midpoint of two consecutive values. Give it the
[energy lost by the orbit](../checks/wave_records.md#can-the-energy-fix-the-record).
This fixes the loss without any instruction to minimize it. In return we can use
the phase to
[check the orbit's angular momentum](../waves/wave_power.md#where-did-the-angular-momentum-go).

[Derivation and finite update](../checks/wave_records.md) ·
[Test without assuming a fringe frequency](a_fresh_copy.md#do-we-have-to-know-the-fringe-frequency)
