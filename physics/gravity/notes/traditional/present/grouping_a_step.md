# How many turns did the hand make?

> **[Traditional physics and experiments](../README.md)** · Grouping steps tests
> a proposed relation between motion and phase against particle kinematics.

[Gravity](../../../README.md) ·
[The present and finite Changes](../../topics/present.md)

[How hard does a kilogram pull?](../strength/source_strength.md) ·
[A test with cosmic rays](cosmic_steps.md)

Suppose two identical pieces of matter coast side by side. Put a circle around
them on the drawing. We can give the pair a name and ask one question about the
pair. Should the answer for its total energy depend on whether we drew the
circle?

It matters for gravity. In the [falling group](../field/falling_probes.md) the
energy and stresses help determine how the group changes shape. We could make
gravity stronger just by giving the pair a name if we let the two ways of
counting disagree.

Take two systems that do not interact, to the accuracy of this comparison.
Binding them or changing their relative motion will be a separate experiment.
Keep the actual positions and flows in the drawing. Knowing a single total
energy won't tell us where the sources are or how they move.

## Two hands

Try keeping only the direction of a hand after one mark on the time ruler. A
quarter turn followed by three quarters is no turn at all on that dial. If we
add the two amounts of energy, we ought to get a positive answer.

More precisely, suppose all phases and their inverses are possible, the energy
assigned to a phase is nonnegative, and putting free systems together adds their
phases and their energies. With $0$ standing for no rotation,

$$
M(0)=M(0)+M(0),\qquad
M(\theta)+M(-\theta)=M(0).
$$

So the only answer is zero for every phase. This argument uses neither a minimum
distance nor a particular tick duration.

We can keep a **count of the turns as well**. A record of $5/4$ now differs from
$1/4$. Another possibility is to carry energy separately. In either case the
direction alone is insufficient. A quantum phase of a single state isn't an
observable clock hand. Here we are asking what information a Rule for the source
would have to retain.

## Is there room for a correction on each tick?

Use $y$ for the unwrapped energy increment in action units per tick, in one
reference laboratory. Try replacing it everywhere by $F(y)$. This means
proposing **one function for any free system and for any Collection of such
systems**. Suppose that function has the same scale as $y$ for very small
increments.

Even the test with two identical copies suffices. It requires

$$
F(2y)=2F(y).
$$

If the smaller increments exist, repeat the test down to $y/2^k$. Then

$$
\frac{F(y)}{y}=\frac{F(y/2^k)}{y/2^k}.
$$

The left side stays fixed. The right side approaches one by the small increment
assumption. So **$F(y)=y$**. Even without arbitrarily small increments, any one
positive value, doubled often enough, exceeds any fixed upper bound.

There is also a finite version. If all the additions in the comparison are
available, take $m$ copies of $1$ or $n$ copies of $m/n$. The two answers give
$nF(m/n)=mF(1)$. This determines the scale on rational records. It doesn't tell
us how many radians correspond to a kilogram.

These are restrictions on a proposed Rule. The space axioms don't tell us that
every half-sized physical system exists. Nor do the arguments exclude a
correction that acts **only on particular constituents**. In that case we have
to identify the constituents and say how their motion, binding and interactions
make the answer for the Collection. We tested
[one such choice](cosmic_steps.md).

## A finite Rule that passes the grouping test

Work first in reference conditions where light takes one gap per mark. Use an
energy $H>0$ and three components of momentum $p$ in corresponding units. Give
the system a position $x$ and an accumulated internal action $I$. For free
motion take

$$
B=H^2-|p|^2\ \geq 0,\qquad
x_{\mathrm{next}}=x+\frac{p}{H},\qquad
I_{\mathrm{next}}=I+\frac{B}{H}.
$$

Carry $H,p$ forward unchanged. All these operations are rational on rational
records. We can compare squares using the space construction and use the
[newest mark to update the records](../waves/pulse_calculation.md#what-the-observer-can-do).
Nothing requires one gap to be the shortest distance. This is the exact free
step of the [proposed motion Rule](../field/ten_velocities.md) with $B=b^2$ and
$D(v)=1-|v|^2$. Indeed

$$
H-p\cdot v=\frac{B}{H}=b\sqrt{1-|v|^2},\qquad v=p/H.
$$

We don't have to extract a square root to do the update. $H$ gives the increment
at a fixed reference position in a traveling phase. $H-p\cdot v$ gives the
increment **along the moving system**. The distinction matters even for a light
signal. Its internal increment is zero and it can still carry energy from one
place to another.

For example, use $H=5$ and one component $p=3$. The step is $3/5$, the rest
amount is $4$ and the internal increment is $16/5$. Give the same motion to a
second copy. For $H=10$, $p=6$, the step is still $3/5$ and the increment is
$32/5$, exactly twice the answer.

Now reverse the second copy. The center stays at rest, the total momentum
vanishes and the rest energy of the pair is **10**. Its two separate rest
amounts sum to **8**. Their motion relative to each other contributes the
difference. Using the pair's total as if it were one cold particle at rest would
also lose the two opposite transports of momentum. For any collection of free
carriers the following identity holds.

$$
\bar x=\frac{\sum_i H_i x_i}{\sum_i H_i},\qquad
\bar x_{\mathrm{next}}=\bar x+\frac{\sum_i p_i}{\sum_i H_i}.
$$

This says how to move the energy center. It doesn't turn a swarm into a single
internal oscillator.

## Could a free charge shed light in empty space?

Give a photon a fraction $t>0$ of the system's energy and call the component of
$p/H$ along that photon $v_\parallel$. Require energy and momentum to be
conserved. Subtract the squared rest amount before emission from the one
afterwards, in units of $H^2$. The transverse terms cancel. What remains is

$$
(1-t)^2-(v_\parallel-t)^2-(1-v_\parallel^2)
=-2t(1-v_\parallel)<0
$$

for massive matter. Emission while retaining the same rest amount is impossible.
An excited system which **loses** internal energy can of course radiate. This is
a useful difference from the [second-difference Rule](cosmic_steps.md).

This finite comparison covers free motion. It leaves open the construction of
bound matter, the gravitational response of its stresses and a general update
for a changing field. Equally spaced ticks by themselves imply no particular
dispersion. This Rule gives no measurement of the number of ticks per second.

[Algebra checked in Lean](../../checks/GroupedSteps.lean) ·
[Source strength](../strength/source_strength.md)
