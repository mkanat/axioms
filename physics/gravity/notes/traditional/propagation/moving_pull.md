# Why aiming at the old position fails

> **[Traditional physics and experiments](../README.md)** · A force prescription
> for moving sources is tested with pulsar timings and weak field mechanics.

[Gravity](../../../README.md) ·
[Which Change reaches us?](../../topics/propagation.md)

[Six readings](six_readings.md) ·
[Data and calculations](../checks/moving_pull.md)

Two stars travel in opposite directions around their common center. Suppose each
is attracted toward the point where the other **was** when the change that has
just reached it was sent.

Think about one star at the top of a circular drawing, moving to the right. Its
companion at the bottom is moving to the left. A little while ago that companion
was farther right. The pull toward the old position gives the top star a small
extra push **to the right**. The other star gets a push to the left. Both gain
speed along the orbit at the expense of no other account in this proposal.

## How large is the mistake?

Let $\boldsymbol x$ point from star B to star A, $r=|\boldsymbol x|$,
$\boldsymbol n=\boldsymbol x/r$, $\boldsymbol v=\dot{\boldsymbol x}$ and
$v_r=\boldsymbol n\cdot\boldsymbol v$. Set the speed of the change to one. Use
strengths $M_A,M_B$, their sum $M$ and $\eta=M_A M_B/M^2$. Take the shares of
the total inertia to be the shares of the total strength.

The failed proposal is an inverse-square acceleration along the delayed line
with the **delayed distance** in its denominator. To first order in speed the
line from the earlier B to the present A is $r(\boldsymbol n+\boldsymbol v_B)$.
Expand the inverse cube that multiplies this vector and subtract the
acceleration of B. In the center of motion $\boldsymbol v_A=M_B\boldsymbol v/M$
and $\boldsymbol v_B=-M_A\boldsymbol v/M$. The relative acceleration is

$$
\boldsymbol a=-\frac{M}{r^2}\boldsymbol n+
2\eta\frac{M}{r^2}(\boldsymbol v-3v_r\boldsymbol n)
+O\left(\frac{M|\boldsymbol v|^2}{r^2}\right).
$$

Dot the correction with $\boldsymbol v$. The change of orbital energy per unit
reduced inertia is $2\eta M(v_\perp^2-2v_r^2)/r^2$ per unit time. For a leading
ellipse of semimajor axis $a$, eccentricity $e$, polar angle $\phi$ and angular
momentum per unit reduced inertia $J$,

$$
J^2=Ma(1-e^2),\quad
dt=\frac{r^2}{J}d\phi,\quad
v_\perp=\frac M J (1+e\cos\phi),\quad
v_r=\frac M J e\sin\phi .
$$

The $r^2$ cancels. Over one orbit the mean of the expression in parentheses in
units of $(M/J)^2$ is $1-e^2/2$ when averaged over $\phi$. The energy is
$-M/(2a)$ and the period $P$ is proportional to $a^{3/2}$. Put
$\beta=2\pi a/P=\sqrt{M/a}$. The predicted fractional period change per orbit,
to first order in speed, is

$$
\boxed{\dot P=12\pi\eta\beta\frac{1-e^2/2}{(1-e^2)^{3/2}}.}
$$

## Use both pulsars

Use the
[measured timing quantities](../stars/pulse_and_light.md#use-the-observations).
The two projected orbital radii are $x$ and $qx$ in light seconds. This gives a
lower limit on the orbital speed scale without using any law for the advance of
the orbit,

$$
\beta\ge\frac{2\pi x(1+q)}{P}=0.00208461,\qquad
\eta=\frac{q}{(1+q)^2}=0.249703.
$$

With the central values of $q,x,P,e$ this gives $\dot P$ of at least $+0.01978$
at leading order. For the Double Pulsar's 8,834-second period this is about
**175 seconds longer per orbit**. Solving for both travel delays on the
unperturbed ellipse and integrating the extra work changes the estimate at this
speed by less than one part in a million. That checks the delay expansion. It
doesn't account for the subsequent evolution of the ellipse.

The [timing analysis](https://arxiv.org/abs/2112.06795) gives a corrected
$\dot P$ of $-1.247782\times10^{-12}$, about **11 nanoseconds shorter per
orbit**. Even the sign is wrong. This uses timing as a measurement of orbital
motion and assumes the delay proposal supplies the interaction. A new mechanism
canceling the extra push would be a different Rule.

## What arrives from a moving source?

Apply the
[weak response](../field/the_whole_step.md#carry-the-contributions-here) to a
compact source moving with constant velocity $\boldsymbol v$. In this section
$\boldsymbol v$ refers to this source alone. Use the carrier $\mathcal P$
normalized to $1/r$ for a stationary source.

A contribution leaving at date $s$ from position $\boldsymbol y(s)$ reaches a
fixed receiver $\boldsymbol x$ at

$$
t=s+|\boldsymbol x-\boldsymbol y(s)|,\qquad
\frac{dt}{ds}=1-\boldsymbol N\cdot\boldsymbol v,\quad
\boldsymbol N=\frac{\boldsymbol x-\boldsymbol y(s)}
{|\boldsymbol x-\boldsymbol y(s)|}.
$$

A unit range of arrival dates corresponds to $1/(1-\boldsymbol N\cdot
\boldsymbol v)$ units of emission dates. In the integral this is the Jacobian
from evaluating a moving point density on the sphere of arrival. Consequently
the denominator for the response is

$$
\Delta=|\boldsymbol x-\boldsymbol y(s)|
-\boldsymbol v\cdot(\boldsymbol x-\boldsymbol y(s)).
$$

This is the familiar moving-source denominator. Compare
[Kopeikin and Schäfer](https://arxiv.org/abs/gr-qc/9902030) and
[Carlip on aberration](https://arxiv.org/abs/gr-qc/9909087).

Extend the **recorded line** to date $t$ for the calculation. Write
$\boldsymbol w$ for the separation from that extended position, $\ell=t-s$ and
$C=1-|\boldsymbol v|^2$. The front satisfies

$$
\ell^2=|\boldsymbol w+\ell\boldsymbol v|^2.
$$

Squaring $\Delta=C\ell-\boldsymbol v\cdot\boldsymbol w$ and using this relation
gives

$$
\boxed{\Delta^2=C|\boldsymbol w|^2+(\boldsymbol v\cdot\boldsymbol w)^2.}
$$

**There is no term linear in velocity at fixed $\boldsymbol w$.** In the source
frame the distance to the line is $R=\Delta/\sqrt C$. To check the
normalization, the moving point source with rest strength $M$ has laboratory
energy proportional to $M/\sqrt C$ and four-step $(1,\boldsymbol v)$ in
laboratory time units. Expressing its tensor using the normalized four-step
instead multiplies the coefficient by $C$. The field coefficient is
$M\sqrt C/\Delta=M/R$. This is exactly the result from
[six readings](six_readings.md).

In the notation of that note the signed square between the receiver and a point
a fraction $z$ along the recorded source step is $a-2pz+cz^2$. At a crossing
this vanishes. Thus $(p-cz)^2=p^2-ca=cR^2$. This gives the same cancellation
using only the endpoints. If the source continues to coast, choosing any other
part of the line to calculate the two readings leaves them unchanged.

## Does a freely moving probe feel the cancellation?

A particle released from rest has, to first order in the disturbance,

$$
a_i=\tfrac12\partial_i h_{00}-\partial_t h_{0i}.
$$

Here $h_{00}=2M(1+|\boldsymbol v|^2)/(\sqrt C\,\Delta)$ and
$h_{0i}=-4Mv_i/(\sqrt C\,\Delta)$. The first entry already has no velocity term
of first order. The second is linear in velocity but differentiating the moving
profile supplies another velocity. For a moving probe the spatial changes of
$h_{0i}$ are multiplied by its own velocity. For a weakly bound pair the
variation of a velocity over the light crossing is also of second order in the
orbital speed. The large first-order push is absent.

Ruling out that push doesn't predict the small residual loss. That calculation
needs the [energy in the traveling wave](../waves/wave_power.md) and the
[orbital average for an ellipse](../early_orbits/orbit_and_shape.md). Nor does
this argument derive the field of an accelerated particle in isolation. Momentum
conservation requires the other sources and stresses.

## What changes on the very next mark?

Suppose we're watching a collision a long way off. The news is going to reach us
**exactly at the next mark**. Could it have changed the distance we just
traveled? No. Could it change the step we're ready to repeat? Yes.

This gives us a reason to keep two different readings. One tells us where the
receiver is. The other tells us where repeating its motion at that mark would
take it. Both can be
[Collections that exist now](../../rules/the_last_two.md#where-do-x-and-y-come-from).

Let $P$ be the position and $\boldsymbol w$ the step to repeat. For every source
step whose contribution reaches our trial trip, calculate two corrections per
unit strength, $\boldsymbol K$ for the change of step and $\boldsymbol L$ for
the distance traveled. The proposed Change is

$$
\boxed{\begin{aligned}
P'&=P+\boldsymbol w+\sum M\boldsymbol L,\\
\boldsymbol w'&=\boldsymbol w+\sum M\boldsymbol K .
\end{aligned}}
$$

Suppose a small push reaches us halfway along the trial trip. It affects only
the second half of the distance we travel. The whole push counts in deciding
what to repeat. The calculation of $\boldsymbol L$ weights each push by the
fraction of the trip **still to go**. Both answers use the same
[six readings](six_readings.md). The fractions describe a drawing of one step.
No extra time marks are created.

### Try a source that stays put

Release a probe three signal gaps to the right of it. We should get a change of
step of $-M/9$ and a displacement of $-M/18$ on the first tick. But a source
that stays put sends a contribution every tick. Why don't we get a new push
every time the next one arrives?

Look at just the source step from three ticks back. Its pull during our trip
gives $-M/9$. At the last mark its contribution **ends**. Removing that
contribution in isolation would give a sudden $+M/3$. The step from two ticks
back **begins to matter at exactly the same mark** and gives $-M/3$. Both sudden
changes have zero weight for distance. We recover the two expected answers. This
cancellation works wherever we split a straight track.

### Now let the source turn

Take [the two bodies](../field/one_collision.md) going along the $x$ axis at
$3/5$ and $-5/13$ and leaving along the $y$ axis at the same speeds. Give them
strengths $M$ and $9M/5$. Put a receiver $r$ gaps above the collision on the $z$
axis. Let the news arrive at the last mark. Compare with letting both bodies
continue straight through.

| Motion of receiver | Extra change of step due to the turn                 | Extra distance vector |
| ------------------ | ---------------------------------------------------- | --------------------- |
| At rest            | $0$                                                  | $0$                   |
| Light along $x$    | $\frac{96 M}{65r}(\boldsymbol e_x+\boldsymbol e_z)$  | $0$                   |
| Light along $y$    | $-\frac{96 M}{65r}(\boldsymbol e_y+\boldsymbol e_z)$ | $0$                   |

These are changes of the trial motion in the original drawing to first order. To
predict an observation we still need the motion of the apparatus and the
response of its rulers. For example,
[the radio telescopes](jupiter_motion.md#compare-the-radio-phases) compared
phases.

The [calculation and finite Rule](twice_the_track.md#move-the-receiver) use
records of the contributing tracks. No later turn can affect the result before
its arrival. The table gives the smooth targets. The
[finite comparisons](../checks/track.md#move-the-receiver) have a bound on their
absolute error. Even a zero in the table can be a little off. For that collision
we still need dynamics for the bodies doing the turning.

## What if the source sends out light?

Let a star give off two equal flashes in opposite directions. Put a small body
at rest seven gaps to the right of the star. Both flashes miss the body.

Before the news arrives, the body falls toward the old source. Afterward the
star pulls less. What happens **as the news arrives**?

Give the light a combined strength $P$ in gaps. For a ray we use $\chi$ times
its energy in phase units. Require the star to lose the same strength. Work to
first order with $P$ and the remaining strength both small compared with the
radius $r$. Compare the motion with the star at rest before and after the flash.

| Direction of one flash (the other goes the opposite way) | Rightward change of step | Upward change of step |
| -------------------------------------------------------- | -----------------------: | --------------------: |
| Straight up                                              |                   $-P/7$ |                   $0$ |
| Three parts right, four up                               |                   $-P/7$ |               $3P/14$ |

The body gets a brief **inward** change of motion. Then it has less inward
acceleration than it would have had without the flash. The first change occurs
even if the body absorbs no light.

### Why the radial answer stays the same

Here $P$ can be divided among any finite number of rays. Require their momenta
to balance so the star doesn't recoil. Let $N$ point from the star to the body.
For a ray of strength $p_i$ in direction $n_i$, form $H_i=r(1-n_i\cdot N)$. We
exclude a direct hit.
[Compare the motion after the flash with the remnant](twice_the_track.md#compare-with-the-star-left-behind).
The change of step at the crossing is

$$
\Delta v=\frac{P}{r}N+\sum_i\frac{2p_i(n_i-N)}{H_i}.
$$

Removing the old source's contribution gives the first, **outward** term.
Project a ray's contribution onto $N$. The numerator contains exactly the factor
that measures how close the ray came to pointing at us,

$$
\frac{2p_i(n_i\cdot N-1)}{r(1-n_i\cdot N)}=-\frac{2p_i}{r}.
$$

The rays supply twice as much inward. Since $\sum_i p_i=P$ we get
$\boxed{N\cdot\Delta v=-P/r}$. There was no need to cover a sphere with
infinitely many rays. The answer for a spherical shell agrees at this order with
[Olum, Pierce and Siemens](https://arxiv.org/abs/1305.3881) and
[Kodwani, Pen and Yang](https://arxiv.org/abs/1605.05399). These are
[theoretical checks](../verification.md#an-outgoing-flash).

At Earth's distance even a whole year's
[solar light and neutrinos](../strength/source_strength.md#does-the-sun-pull-less-when-it-shines)
sent out together would give a radial speed change of about
$2.1\times10^{-13}\ \mathrm{m/s}$ for a body initially at rest, at laboratory
strength. In ordinary units this is $G\Delta E/(r c^3)$ in magnitude. The fitted
drift of the Sun's pull tests the continuing loss. It doesn't resolve that kick.

## What if both bodies are falling?

There is a case we can solve. Put one body on the right at rest. Let a second
pass it on the left at $3/5$ of signal speed. At closest approach both are
pulling on one another. Are the two pushes equal?

**The one at rest gets the bigger push.** Use positive for rightward. Call the
separation $r$ and express both rates of change of momentum in units of
$\chi b_1 b_2/r^2$. Here $b_i$ is the rest energy of each body in phase units.
The change in step alone can mislead us because the moving body's momentum
changes differently with speed.

| Whose momentum?         | Rate at closest approach |
| ----------------------- | -----------------------: |
| Body on the right       |                  $-17/8$ |
| Body on the left        |                 $+17/10$ |
| Both bodies together    |                 $-17/40$ |
| The pair's contribution |                 $+17/40$ |

Where did the last line come from? It would tell us nothing to enter whatever
number balances the first two. We can calculate a momentum **at a single mark**
using the separation and the two motions there. Do that at two marks and
subtract. It gives the missing change. This works even if the marks are on the
same side of closest approach.

One way to understand the result is to ask what the pair contributes when the
bodies are both at rest. Its momentum is zero. Its energy is $-\chi b_1 b_2/r$.
Moving the bodies changes what the relationship contributes to both totals. We
don't have to put another Entity between them or give the Observer a running
tally.

We used straight lines for the unperturbed motions, with each line already
covering all the changes that reach the other body. Each body falls in the
other's weak pull. The resulting bend in one path changes the pull on the other
only at the next order for a fixed short encounter. A sharp turn from some other
cause could change it at once **on arrival**. In that case using today's
velocities on the whole line would give the wrong answer.

[How the two pushes balance](twice_the_track.md#both-bodies-move) ·
[Check 144 encounters](../checks/track.md#both-bodies-move)

[What happens when light passes Jupiter?](jupiter_motion.md) ·
[Verification](../verification.md#which-source-step-arrives)
