# What can one collision tell us about gravity?

> **[Traditional physics and experiments](../README.md)** · Balance through a
> collision assumes a law for energy, motion and the field carried between
> events.

[Gravity](../../../README.md) ·
[What changes when it arrives?](../../topics/field.md)

_Research notes, December 21, 2026_

Two small bodies approach each other. They collide, turn and go their separate
ways. Suppose we know how fast each one was moving and in which direction. We
haven't weighed either one.

**Can we say which one would pull harder on a third body?**

![Two bodies arrive at speeds three fifths and five thirteenths along one line and leave at those speeds along a perpendicular line.](../../figures/collision.svg)

For the example in the picture we can even say how much harder. Put each body in
turn at rest the same distance away. The second one should pull **nine fifths**
as hard as the first.

Here is a way to get that result from two of our proposed Rules. It also helps
us decide between two ways a source might change a Similarity comparison.

## What we give each body

Take a trial step. In the body's own drawing let $t$ be its extent along the
time ruler and $x$ its extent in space. The [two squares](two_squares.md) $t^2$
and $x^2$ give a spare amount $t^2-x^2$. For a weak source at distance $R$ we
have been taking away

$$
\frac{2M}{R}(t^2+\lambda x^2).
$$

How much does the body contribute? Leave $M$ blank. Which square does it use?
Leave $\lambda$ blank too. Give each of the four tracks its **own** pair of
blanks. We haven't even required either body to come out with the same strength
it went in with.

We have made a substantial choice already. We use
[the same form of response](../propagation/six_readings.md) on each straight
stretch. It is quadratic in the step, has no preferred spatial direction in the
source's drawing, spreads as $1/R$ and adds to the other contributions. For now
each body has a positive strength and moves more slowly than the changes it
sends.

## What a distant observer can tell us

The observer has three short rulers at right angles. On each pair measure how
far the diagonal of a little square falls short of Pythagoras, counting an
excess as negative. Use the readings of **working instruments**. Pythagoras
itself continues to hold exactly for the original Similarities.

The other Rule is that the [three discrepancies](small_squares.md), taken in the
small-square limit, should add to zero in empty space. Try keeping this true all
the way through the arrival of the news of the collision.

Imagine looking straight at the oncoming wave. It can stretch one side of the
picture and contract the other. The [calculation](what_the_tracks_require.md)
shows that, to first order at a great distance, the **sum** of the two stretches
has to end where it began. This has to work whichever way we look.

Look from any position in the plane perpendicular to the outgoing line. Both
departing bodies are moving across our view. They give the same sum wherever we
stand in that plane, at a given large distance. The arriving bodies sometimes
come toward us, sometimes away, sometimes across. So their combined answer has
to be independent of that change of view too.

For a body coming toward us there is a factor in its contribution that depends
on how the changes bunch up on arrival. **Only the choice $\lambda=1$ removes
this factor from the sum of the two stretches** for each of the incoming bodies.
They can't correct one another's error. The bunching of one changes into
spreading when we look from the other side.

Four carefully chosen directions settle this for the two incoming tracks.
Exchange the roles of the lines to settle it for the outgoing tracks.
[Here is the short proof](what_the_tracks_require.md#four-views).

## What is left over?

Measure speed in units of the speed at which a change spreads. If one body has
velocity $\boldsymbol v$, call

$$
e=\frac{M}{\sqrt{1-|\boldsymbol v|^2}}.
$$

The square root comes from
[comparing a moving ruler with ours](the_whole_step.md). Now each track
contributes, up to a common factor,

$$
e+e\,(\text{velocity toward the observer}).
$$

Look from two opposite sides and add the answers. The velocities drop out.
Subtract the answers and we get just the contributions from motion along that
line. So for the news to pass through empty space,

$$
\boxed{
\sum_{\mathrm{in}} e=\sum_{\mathrm{out}} e,\qquad
\sum_{\mathrm{in}} e\boldsymbol v=\sum_{\mathrm{out}} e\boldsymbol v.
}
$$

In the drawing, neither departing body is moving horizontally. The arriving
bodies must therefore cancel one another horizontally. For the two speeds the
factors multiplying $M$ in $e$ are $5/4$ and $13/12$. We get

$$
M_1\frac54\frac35=M_2\frac{13}{12}\frac5{13},
\qquad
\frac{M_1}{M_2}=\frac59.
$$

The same argument works vertically on the way out. The sum of the two $e$'s
fixes the relation between the incoming and outgoing strengths.

## What have we learned about matter?

We started with the strength of a body **as a source**. We've obtained the usual
rules for balancing energy and momentum with that strength in the role of mass.
In a collision slow enough to ignore the speed corrections, the second equation
just balances strength times velocity.

Independently, we can find out how hard it is to set a body moving by knocking
it against other bodies. To the extent that the same collisions obey the
ordinary balance of _inertial_ momentum, they have to give the same ratios.
Follow a chain of collisions from one kind of matter to another and we get one
common conversion from inertia to source strength.
[Which collisions suffice?](what_the_tracks_require.md#which-bodies-can-we-compare)

This matters for an atom. We can let it be a Collection of as many Entities as
we like. If two arrangements of those Entities give different inertias, our Rule
must take account of the difference when it assigns their pulls.
[Counting just the protons and neutrons fails a laboratory test](floating_source.md).

**The absolute strength is still missing.** Double every $M$ and all the
comparisons above still work. Knowing how two bodies scatter doesn't tell us how
long it would take them to fall together.

This argument applies to isolated weak scattering with the indicated incoming
and outgoing bodies. Light, fragments and other ways of carrying motion out have
to be counted whenever present. The empty-space Rule is a physical proposal. The
space and time axioms by themselves don't require a set of working rulers to
obey it.

## What happens between two collisions?

Use two copies of the picture above. Put one ten signal gaps above the other. In
the lower copy make the bodies turn at mark zero. In the upper one make them
turn at mark three. Keep their motion in the two parallel planes.

For a comparison let the bodies continue straight through. We can do that in
either picture, or in both. We want the part that **requires both turns**. Take
the result for both turns, subtract the two results for just one turn and add
back the result for neither. This removes each collision's own effect on itself.
It's a calculation in the proposed model.

When will each group notice the other turn? The gap between the planes takes ten
ticks to cross. By then each receiving body has moved sideways. For example the
slower upper body has gone $5(t-3)/13$ gaps by mark $t$. The first mark at which
the news can reach it satisfies

$$
t^2\ge100+[5(t-3)/13]^2.
$$

That's mark **11**. In the other direction we need $(t-3)^2\ge100+(5t/13)^2$
with $t\ge3$. That's mark **15**.

![The upper group's energy changes at mark 11, the lower group's at mark 15. The interaction balances the sum.](../../figures/turns.svg)

The blue and green readings include the change of each body's energy due to the
arriving comparison. The orange one comes from a different calculation. For each
straight piece in one group take a straight piece in the other. This gives four
comparisons of ends. Add the answers for two starts or two finishes. Subtract
the answers for a start and a finish. Stop every unfinished piece **at the
present**.

Between marks 11 and 15 the orange reading pays for the entire change in the
blue one. After mark 15 it balances the sum. In the
[calculation](../checks/track.md#two-collisions) the three numbers at mark 15
are $0.007235$, $0.062441$ and $-0.069676$ in units of $\chi b^2$, where $b$ is
the rest phase rate of the lighter body in each copy. The lines connect readings
at whole marks.

What does it mean to say the change
[spreads](../../rules/how_the_change_spreads.md)? Here we can do the calculation
with positions, motions and marks that can be read from the present arrangement.
We ask which earlier steps reach which later ones. We can even account for
[what two waves carry together](../waves/wave_power.md#when-two-turns-send-out-waves).
We haven't populated the space in between with new things.

We assumed weak interaction between the groups and kept only its first
correction. This example doesn't determine how the bodies turn, how much energy
one collision radiates on its own or what happens in a strong field. The
[four comparisons](empty_at_every_mark.md#four-pairs-of-ends) use a physical
proposal for how arriving contributions affect a body.

[A second derivation at whole marks](empty_at_every_mark.md) ·
[Derivation](what_the_tracks_require.md) ·
[Seven views with exact fractions](../checks/collision.md) ·
[Algebra in Lean](../../checks/Collision.lean)
