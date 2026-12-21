# Can we do two steps in one?

> **[Traditional physics and experiments](../README.md)** · Composition here
> constrains a proposed dynamics for amplitudes and phases.

[Gravity](../../../README.md) ·
[Matter on different paths](../../topics/paths.md)

[The experiment](free_fall_phase.md) ·
[The phase of a path](path_calculation.md) ·
[How to store the result](finite_phases.md)

Suppose a small part of the apparatus gives a uniform acceleration $a$. Use one
time ruler and take the first axis to point upward. Each new mark triggers an
update of the position $z$, velocity $v$ and accumulated action per unit inertia
$I$. For a gap of duration $h$, try

$$
\boxed{\begin{aligned}
 z' &= z+vh+\tfrac12 ah^2,\\
 v' &= v+ah,\\
 I' &= I+\left(\tfrac12 v^2+az\right)h+avh^2+\tfrac13 a^2h^3 .
\end{aligned}}
$$

The old records appear on the right. Read all of them before changing any of
them. The potential per unit inertia here is $-az$, with a common zero at $z=0$.
Any actual extra uniform energy offset also contributes to the phase. Divide $I$
by the independently measured recoil conversion $s$ to get radians.

What does this have to do with Similarity? With rational input records, all
three answers are rational. We can
[store them as positions](../waves/pulse_calculation.md#what-the-observer-can-do)
on reference lines, using comparisons with the newest mark. The physical
proposals here are the meaning of those records and the Rule for updating them.
The space and time axioms allow such a calculation. They don't specify it.

## Why the third line?

Start with the two motion equations. They say that a constant acceleration
changes the speed steadily and that the displacement uses the average speed.
Propose that the phase gradient at the two ends of a segment gives the incoming
and outgoing momenta, with opposite signs at the two ends. Use the same kinetic
and potential rates as in [the path calculation](path_calculation.md).

For a start at $x$, finish at $y$ and duration $t$, the corresponding action per
unit inertia has the form

$$
A_t(x,y)=\frac{(y-x)^2}{2t}+\frac{at}{2}(x+y)+f_a(t).
$$

Indeed, minus the derivative at $x$ is $(y-x)/t-at/2$, the starting velocity.
The derivative at $y$ is the final velocity. Only the last term is still free.

Insert the position reached after time $t$ into a flight of duration $t+u$.
**The action should add.** Substitute the positions from the first two motion
equations and cancel the common terms. We need

$$
 f_a(t+u)-f_a(t)-f_a(u)=-a^2tu(t+u)/8 .
$$

Since $(t+u)^3-t^3-u^3=3tu(t+u)$, one answer is $-a^2t^3/24$. Put it back into
$A_t$ and we get the third line of the step above. Substitution then proves that
any two successive steps with the same acceleration give exactly the result of
one step of their combined duration. There is no small-step approximation in
this identity.

**What freedom did we use?** The difference between two solutions adds over
durations. On integer multiples of a tick it is a fixed rate times the duration.
We use the kinetic and potential rates already specified for the apparatus, with
no extra rate depending on acceleration. Composition alone would permit such an
extra rate. A phase common to both paths cancels. A rate that differs between
the paths could be measured.

## Can we fix the extra rate?

Here is one way. It needs two more physical proposals. We assume there is no
preferred up or down, so a scalar rate depending only on the total signed
acceleration has $c(-a)=c(a)$.

1. For a spatially uniform energy offset that changes during a segment, use its
   mean times the duration. Take the mean to be linear in the offset, to give
   one for a constant one, and to use the same Rule after rescaling a segment.
   It must give the same answer on a pair of ticks as on the two ticks
   calculated separately.
2. Change to a drawing whose origin accelerates at $b$ from rest. Account for
   the changed potential, including its spatially constant part. The remaining
   adjustment to the action at fixed endpoints must be common to every
   alternative, independent of its force. This is a requirement on the phase
   carried through a segment, stronger than agreement at the end of a particular
   closed experiment.

Let $r$ range from zero to one across a segment. Write $m_1,m_2$ for the means
of $r,r^2$. On two adjacent halves the values of $r$ come from $r/2$ and
$(1+r)/2$. Thus

$$
 m_1=\frac12\left(\frac{m_1}{2}+\frac{1+m_1}{2}\right),
\qquad
 m_2=\frac12\left(\frac{m_2}{4}+\frac{1+2m_1+m_2}{4}\right).
$$

The only answers are $1/2$ and $1/3$. This uses two whole ticks. We haven't
inserted a new physical present between marks.

The accelerating origin moves by $bt^2/2$ over a segment of duration $t$. In its
drawing the acceleration is $a-b$. The potential $-az$ also adds a spatially
constant part $-ab t^2 r^2/2$, so the action acquires $ab t^3/6$ from that
offset. With the cubic choice for $A$ above, direct substitution gives

$$
A_t^a(x,y+bt^2/2)-[A_t^{a-b}(x,y)+ab t^3/6]
=bty+b^2t^3/6 .
$$

The right side has no $a$. Now include an extra $t c(a)$ in the action.
Comparing an alternative with acceleration $a$ to one with zero acceleration
requires

$$
 c(a)-c(a-b)=c(0)-c(-b).
$$

Put $b=a$ and use reflection. We get **$c(a)=c(0)$**. The remaining rate cancels
between the two paths.

Why do we need the first proposal? On one tick we could average only the two
ends, giving $m_2=1/2$. Omitting the cubic term in the endpoint formula then
also works under the change of drawing. The shared change is $bty+b^2t^3/8$. But
averaging the same quadratic over two successive ticks gives
$(0+2(1/2)^2+1)/4=3/8$, different from $1/2$ for the combined interval. The
choice makes the result depend on how the interval was divided. Both
alternatives are checked in
[Lean](https://github.com/mkanat/axioms/blob/main/physics/gravity/notes/checks/UniformForce.lean).

## The flight that returns to the start

Launch from zero with velocity $gT$ under $a=-g$. After $2T$, the height is
again zero and the velocity is $-gT$. The endpoint formula now reduces to a
single term.

$$
 A_{2T}(0,0)=-g^2(2T)^3/24=-g^2T^3/3 .
$$

A path held at zero has zero increment in the same convention. This gives the
[cubic prediction](free_fall_phase.md) immediately.

## What counts as a correction to a tick?

The earlier sum over [positions at the marks](path_calculation.md#one-mark) used
the potential at the beginning of a step. Moving that term to the average at the
ends adds $ah(y-x)/2$. Over a constant-acceleration step that is
$h(v_{\mathrm{end}}^2-v_{\mathrm{start}}^2)/4$. For equal tick lengths the sum
telescopes, even when the acceleration changes between steps. It cancels between
paths with equal input and output velocities.

The remaining difference is more interesting. The end average omits $-a^2h^3/24$
at **every step**. For one path this makes the uncorrected sum too large by
$h^2\sum_j a_j^2t_j/24$, where $j$ labels intervals of constant acceleration
lasting $t_j$. The discrepancy can survive the subtraction of two paths. It is
the cost of interpreting a simple sampled sum as an exact phase.

## Include the launch and stop

Use a hold lasting $H$, a kick of duration $k$ at each end, and a delay $d$ on
each side of the hold. Set the upward support acceleration to $a$ and the upward
kick acceleration to $b=aH/(2k)$. The two kicks give the same impulse as the
support. Include the common downward acceleration $g$ in the total.

| Interval   | First kick | Delay |  Hold | Delay | Last kick |
| ---------- | ---------: | ----: | ----: | ----: | --------: |
| Duration   |        $k$ |   $d$ |   $H$ |   $d$ |       $k$ |
| Upper path |      $b-g$ |  $-g$ |  $-g$ |  $-g$ |     $b-g$ |
| Reference  |       $-g$ |  $-g$ | $a-g$ |  $-g$ |      $-g$ |

Apply the three-line Rule once per column. Both paths finish with the same
position and velocity, whatever the starting position and speed. Subtract the
upper action from the reference action. The result is

$$
\begin{aligned}
24s\Phi={}& [g^2-(a-g)^2]H^3\\
 &+a(12gd+6gk-6ad-4ak)H^2\\
 &+ag(12d^2+12dk+4k^2)H.
\end{aligned}
$$

The cubic coefficient is stationary at $a=g$. A small error in the support force
affects it only to second order. With $a=g$ and $T=H/2+d$ this becomes the
[published expression](https://arxiv.org/abs/2502.14535),

$$
\Phi=\frac{g^2}{3s}
[T^3+kT^2+(k^2+kd)T-d(k+d)^2].
$$

Keeping the uncorrected sum on equal ticks, with all pulse boundaries at marks,
would add

$$
\Phi_{\mathrm{sampled}}-\Phi=\frac{g^2 h^2 H(2k-H)}{48ks}.
$$

There is **no cubic term** in this error. Fitting the observed quadratic
residual by this mechanism alone would require about 225 microseconds per tick.
That's longer than an entire 80-microsecond kick. This mechanism fails on its
own assumptions.

## What if the pulses have rounded edges?

Use the shapes in Section J of the
[supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC13537235.1/sciadv.aec8045_sm.pdf).
Replace the upward acceleration $b$ on a kick by $b(1-\cos(2\pi t/k))$ over the
same interval. Round the two edges of the support with half cosines of duration
$r=12$ microseconds centered on the old edges. The areas and centers of the
pulses stay fixed.

For a linear potential, integration by parts gives the action as the change of
$zv$ minus half the integral of $v^2$. The boundary terms cancel between the two
paths. During the first kick the change in speed is $-gH\sin(2\pi t/k)/(4\pi)$
for $a=g$. Integrate the change in the squared speed on both kicks and both
edges of the support. This gives

$$
\Phi_{\mathrm{smooth}}-\Phi=
\frac{g^2}{s}\left[
\frac{Hk(5H-8k)}{32\pi^2}-
\frac{r^3(\pi^2-9)}{24\pi^2}
\right].
$$

This continuous pulse calculation is a check on the square approximation. The
cubic term survives again. We use the quoted effective $g$ to approximate the
small second-order magnetic effect in both calculations.

## A different experiment with the same endpoints

Try a square kick of strength $b$ for duration $k$. Now try no kick in the first
and last quarters and strength $2b$ in the middle half. Gravity acts throughout.
Both versions give exactly the same position and velocity at the end of each
kick. With both kicks changed, the predicted reading changes by

$$
\Phi_{\mathrm{squeezed}}-\Phi=\frac{b k^3(4b-3g)}{48s}.
$$

For $a=g$, $k=80$ microseconds and $H=2.264$ ms, this is about **1.09 radians**
in the uniform-force model. At $b=3g/4$ it vanishes even though the trajectories
inside the kick differ. Comparing the two shapes near this zero would test a
differential prediction. A real test would have to control the magnetic energy
offsets as well as the net impulse. We have not found these two runs in the
released experiment.

[Lean identities](https://github.com/mkanat/axioms/blob/main/physics/gravity/notes/checks/UniformForce.lean)
· [Pulse calculations](../checks/free_fall_phase.md) ·
[Can we store an exact turn?](finite_phases.md)
