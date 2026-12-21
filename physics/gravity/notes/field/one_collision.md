# What can one collision tell us about gravity?

[Gravity](../../README.md) · [What changes when it arrives?](README.md)

_Research notes, December 21, 2026_

Two small bodies approach each other. They collide, turn and go their separate
ways. Suppose we know how fast each one was moving and in which direction. We
haven't weighed either one.

**Can we say which one would pull harder on a third body?**

![Two bodies arrive at speeds three fifths and five thirteenths along one line and leave at those speeds along a perpendicular line.](../figures/collision.svg)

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

[A second derivation at whole marks](empty_at_every_mark.md) ·
[Derivation](what_the_tracks_require.md) ·
[Seven views with exact fractions](../checks/collision.md) ·
[Algebra in Lean](../checks/Collision.lean)
