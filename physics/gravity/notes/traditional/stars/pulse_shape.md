# What shape should the delay have?

> **[Traditional physics and experiments](../README.md)** · The inferred
> distance exponent depends on the timing and noise models fitted to the pulse
> arrivals.

[Gravity](../../../README.md) · [Light, stars and orbits](../../topics/stars.md)

Send a pulse of light past a star. The closer the pulse passes, the longer the
extra trip takes. Could we work out how much longer by asking questions about
just **three positions**?

For a stationary source, in the
[weak approximation](../field/two_squares.md#turn-on-the-lamp), we can. And we
can turn the question around. Record the arrivals of pulses as their emitter
moves around a companion. How quickly must the effect of the companion fall with
distance to produce the observed pattern?

## One triangle

We have the positions of the source, emitter and receiver. Call the two
distances to the source $r$ and $t$, and the distance from emitter to receiver
$L$. Use the undisturbed straight trip for this first-order calculation. Keep
the ray clear of the source.

Make the following comparison.

$$
F=\frac{r+t+L}{r+t-L}.
$$

![A triangle with sides 3, 4 and 5 gives a factor of 6. Its two halves give eight thirds and nine fourths.](../../figures/pulse_triangle.svg)

Why this fraction? Try splitting the trip anywhere along the line. Call the
lengths of the two pieces $a,b$ and the distance from the source to the join
$m$. Pythagoras gives

$$
(a+b)m^2=b r^2+a t^2-ab(a+b).
$$

Multiply out the fractions and use that equality. We get

$$
\boxed{
\frac{r+m+a}{r+m-a}\,
\frac{m+t+b}{m+t-b}
=\frac{r+t+L}{r+t-L}.}
$$

In the drawing we used the Collection of emitter and receiver for the join.
Nothing needs to be there when the light passes. For the actual comparison we
don't even need the midpoint.

## How much extra travel?

A short trip near a source of strength $M$ costs about $2ML/r$ extra marks by
the [whole-step proposal](../field/two_squares.md). On a short trip $t$ is
between $r-L$ and $r+L$. Thus

$$
\frac{L}{r}\le F-1\le \frac{L}{r-L}.
$$

For short trips $\log F$ has that same first-order value $L/r$. **The factors
multiply. The extra travel times add.** Consequently

$$
\boxed{\Delta=2M\log F.}
$$

Here's why the check on short trips suffices. Divide the drawing into equal
pieces. Both prescriptions add and they agree locally to first order. Away from
the source the error per piece is bounded by a common constant times its squared
length. Every doubling of the number of pieces halves the bound on the total
disagreement. But the total stays the same. It has to be zero in this
first-order model.

The argument about arbitrary subdivisions is a
[proof](../../../../../space/space_from_reason_alone.md#36-proof-vs-construction).
The calculation at a present can be finite. Take another trip past the same
source with factor 2. Does the trip in the drawing have more than twice that
extra travel? Compare **6 with $2^2$**. More than three times? Compare **6 with
$2^3$**. In general to compare $b$ copies of one delay with $a$ copies of
another, compare $F_1^b$ with $F_2^a$.

This works with [rational squared distances](../../axioms/rational_questions.md)
and finitely many algebraic comparisons. The positions have to be
[recoverable now](../../topics/present.md). We've compared two delays. We still
need a Rule for making an actual pulse and detecting its arrival.

## Let the emitter go around the source

Use a nearly circular orbit. Call the separation one. Let $z$ be the projection
of the emitter-to-companion line along the outgoing ray. The far end of the
triangle satisfies

$$
t^2=1+L^2-2Lz,\qquad
\frac{F}{2L}=\frac{(1+t+L)(t+L-1)}{4L^2(1-z)}.
$$

For a distant receiver the fraction tends to $1/(1-z)$. The large common term in
the delay drops out when comparing pulses. Write $z=s\cos\theta$, where $s$ is
the sine of the inclination and $\theta=0$ when the pulsar is behind the
companion. The prediction is

$$
\boxed{\Delta(\theta)=-A\log(1-s\cos\theta)}
$$

up to a constant, with $A=2M$ in light travel units. This is the standard
[Shapiro delay for a circular orbit](https://arxiv.org/abs/1007.0933). It's a
prediction about when a signal arrives. Throughout this calculation we have one
time ruler.

## Give the exponent a chance to fail

Suppose the response to the source fell as $1/r^k$. Let each binary have its own
strength and inclination. For every trial $k$ let both change to give the best
fit. This prevents us from rejecting a shape just because we guessed the mass
wrong.

We used 1,560 wideband arrivals and their dispersion measurements from
[the NANOGrav 15-year release](https://zenodo.org/records/8104459). We removed
the supplied companion delay and refitted the other timing parameters to first
order, including the changes in the intervening plasma.

![Power fits for three pulsars. The best common exponent is 1.001 with a nominal 95% interval of 0.979 to 1.024.](../../figures/pulsar_power.svg)

The [three-mark proposal](../../rules/three_marks.md) gave $k=1$. The best
common power was **1.001**. The difference between these two answers costs just
0.01 in the sum of squared errors in noise units. Trying 0.9 costs 91. Trying
1.1 costs 64.

The approximate 95% interval is **0.979 to 1.024** under the timing and noise
assumptions. Leave out the 31 arrivals closest to alignment within 0.025 radians
and it widens to 0.952 to 1.033. This tests the distance law for light.
Inferring an inverse-square acceleration from it also requires that the same
reading govern the fall of a body.

## Try it on later pulses

[PSR J1614−2230](https://www.nature.com/articles/nature09466) passes
particularly close to alignment. Use 275 arrivals from an earlier release to get
$A=4.850$ microseconds and $s=0.999904$. Keep those numbers. Use only dates more
than a day beyond that file in the later release.

| Treatment of the companion  | Sum of squared errors in noise units for 91 later arrivals and their dispersion measurements |
| --------------------------- | -------------------------------------------------------------------------------------------: |
| Omit its delay              |                                                                                       12,709 |
| Use the two earlier numbers |                                                                                       136.45 |
| Fit both again              |                                                                                       134.57 |

The middle line has 128 degrees of freedom. The later observations have their
own fitted timing corrections. The published models were already informed by
these data. This checks transfer of the two numbers across dates. It isn't an
independent prediction of the whole timing record.

A smaller effect is less clear. The companion moves while a pulse crosses the
binary. The predicted shift of the peak differs from the fit by about 1.7
standard errors in the 15-year file and 2.3 in the earlier file. Those files
overlap. We can't claim to have detected that shift.

[Reproduce the fits and check the motion correction](../checks/pulse_shape.md) ·
[Triangle identities in Lean](../../checks/Ray.lean) ·
[Predicting the strength from another orbit](pulse_and_light.md)
