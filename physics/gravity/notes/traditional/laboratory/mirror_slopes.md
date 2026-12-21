# Can a sloping mirror imitate an extra pull?

> **[Traditional physics and experiments](../README.md)** · The slope test uses
> the neutron apparatus and its transition model.

[Gravity](../../../README.md) ·
[Laboratory measurements](../../topics/laboratory.md)

[Neutron experiment](two_neutron_mirrors.md) ·
[Rate calculation](neutron_scans.md) · [Code](../checks/neutron_scans.md)

A neutron moving at 8 m/s over a surface with a 10 km radius of curvature has a
normal acceleration of $v^2/R=0.0064$ m/s². This is strikingly close to the
excess acceleration inferred from the 2021 measurements.

Is that much curvature plausible? Across a 34 cm mirror it corresponds to a sag
of 1.45 micrometres. In
[Bosina's Table 3.3](https://doi.org/10.34726/hss.2024.105683) two reference
mirrors measured over 33 cm had departures of 1.0 to 1.4 and 1.8 to 2.1
micrometres. The signs varied across the set of mirrors and the results depended
on how they were supported. These measurements give a useful scale. They don't
tell us the mounted profile during a specific neutron run.

There is a problem with the simple estimate. The neutron has to get onto the
curved mirror and off it again.

## Changing the frame of comparison

Let $s(X)$ be the mean surface height at horizontal distance $X$. For a neutron
travelling at fixed speed $v$, the local surface moves vertically at
$u=v s'(X)$. Measure height $z$ above it, write $p=-i h_*\partial_z$ and for the
moment leave out the vibration. Translation introduces $-up$ into the
Hamiltonian per unit inertia. Write the translated wave as $B(u)\phi$ with

$$
B(u)=\exp(iuz/h_*).
$$

Substitution into the evolution equation gives, apart from a scalar,

$$
i h_*\dot\phi=\left[\frac{p^2}{2}+(g+v^2s''(X))z\right]\phi.
$$

Thus in translated coordinates the propagation across a parabolic section is

$$
B(u_{\mathrm{out}})\,U(g+v^2s'')\,B(-u_{\mathrm{in}}).
$$

Here $U$ propagates in the vertically moving frame. When the section also
vibrates, translate by the full displacement and apply $B$ only for the mean
surface speed. The vibration coupling in the
[rate calculation](neutron_scans.md) remains. The additional cross term is a
common phase. This model neglects changes of horizontal speed and scattering
back across an edge.

For the middle section alone, consider the phase of staying in a particular
vertical state. To first order the extra phase in $U$ is

$$
-\frac{\langle z\rangle}{h_*}\int \dot u\,dt.
$$

The two end factors give
$+\langle z\rangle(u_{\mathrm{out}}-u_{\mathrm{in}})/h_*$. They cancel.
Transitions to other states still have to be calculated.

In the numerical check take $1\to6$, mirror drive speed 2.5 mm/s and the slower
2021 velocity range. Use the difference of ground-state survival probabilities
4.1 Hz either side of the predicted frequency for each of the two phases.
Project its change onto the response to a small change in $g$. These tests use
20 vertical states.

| Geometry with curvature $+1/(10\ \mathrm{km})$ where applied  | Equivalent change in $g$ in mm/s² |
| ------------------------------------------------------------- | --------------------------------: |
| Middle section only, omit both end factors                    |                             +4.25 |
| Middle section only, include both                             |                            +0.043 |
| Three separately bowed sections, each with a horizontal chord |                             +0.34 |
| One continuous parabola through all three sections            |                             +6.40 |

The first row is the deliberately incomplete calculation. The middle section
occupies only part of the experiment. The last row has different slopes at the
centers of the driven sections.

## Which slopes matter?

Consider straight sections. Let $\Delta\theta$ be the slope of the second
vibrating section minus that of the first. The relative phase at the two ends of
the intervening flight now involves a vertical speed difference $v\Delta\theta$.
The two states differ in mean height by $\Delta\bar z=2\ell(a_q-a_p)/3$. The
magnitude of the associated phase is approximately
$v|\Delta\theta|\Delta\bar z/h_*$.

In the two-state expression the phase in the cosine near resonance has twice its
angular-detuning derivative equal to

$$
T_{\mathrm{eff}}=T+\frac{2}{\Omega}\tan\left(\frac{\Omega\tau}{2}\right).
$$

This follows by writing the two terms in the bracket as a single shifted cosine.
Comparing the differential phase to the one produced by a different acceleration
gives a leading estimate

$$
\delta g_{\mathrm{apparent}}\simeq\frac{v\,\Delta\theta}{T_{\mathrm{eff}}}.
$$

The sign is positive for an increasing slope. For $v=8$ m/s,
$T_{\mathrm{eff}}=0.0642$ s and a difference of 70 microradians gives $+8.72$
mm/s². The approximation keeps the diagonal phases and assumes useful pulse
contrast. The following fits use the full matrices, including the off-diagonal
elements of $z$. In units of $\ell$ these are $-2/(a_m-a_n)^2$, obtained by
commuting $x$ with the Airy Hamiltonian and using the derivative matrix.

For the test keep the local reflector acceleration. Allow equal and opposite
slopes on the two driven mirrors with the central plate level. Match mean
heights at each junction and include the steps from the vibration. Use the same
beam and rate parameters as in the [acceleration fits](neutron_scans.md).

| Scan        | Fitted difference in microradians | Minimum $Q$ | $Q$ at zero tilt |
| ----------- | --------------------------------: | ----------: | ---------------: |
| 2021 slower |                    $+75.5\pm16.2$ |       17.97 |            40.01 |
| 2021 wider  |                     $+64.7\pm9.8$ |       63.59 |           104.60 |
| 2024        |                        $-79\pm19$ |        24.4 |             36.1 |

One shared difference for 2021 gives $+67.7$ microradians at $Q=81.89$. One
extra acceleration gives $+9.56$ mm/s² at $Q=79.72$. The observed scans do
little to distinguish these two fits. Carrying the 2021 angle into 2024 gives
$Q$ about 60. **A permanently misaligned apparatus of this form fails too.**

The 2021 angle requires about 5.1 micrometres rise or fall along each 15.2 cm
vibrating plate. [Micko](https://doi.org/10.34726/hss.2023.105602) reports steps
below 0.5 micrometres, describes uncertainty of a few micrometres in absolute
surface reconstruction in Section 3.3.7, and gives a 10 microradian reference
accuracy for levelling the whole platform. None is directly a measurement of the
slope difference along the neutron tracks. The induced steps in Section 5.3.3
test height discontinuities. Figure 3.14 is an example alignment map. The 2024
analysis describes two alignment procedures in Section 3.6. We have no
run-by-run evidence that the fitted inclinations occurred. Allowing an
unmeasured angle of either sign in every run would remove the prediction.

## One way to distinguish the possibilities

Change the narrow horizontal speed selection in the same closed apparatus and
measure the profiles along the tracks. Set the drive speed proportional to $v$
so that $\Omega\tau$ stays fixed. Then $T_{\mathrm{eff}}$ scales as $1/v$. To
leading order the three contributions to the detuning scale differently,

$$
\delta\nu(v)\simeq
\delta\nu_{\mathrm{static}}
-\frac{\delta\phi}{2\pi T_{\mathrm{eff}}}
+\frac{2\nu_{pq}}{3g}\frac{v\Delta\theta}{T_{\mathrm{eff}}}.
$$

Measure at three or more speeds. Account separately for the known Coriolis term,
also linear in $v$, the distribution within each speed bin, and the
drive-dependent shifts of neighboring states. Interchange the slopes as a sign
check. This tests a specific instrument hypothesis and leaves the gravitational
Rule unchanged.

Micko's Figure 5.5 compares sensitivity at three upper speed cutoffs. The
reported quantity is precision per observing time. The later two scans did
change the speed limits, but opening the apparatus and changing the drive
together with the speed makes the comparison less decisive. The needed test is
the change in line position under controlled changes of speed.
