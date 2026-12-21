# Adding up the changes on a path

> **[Traditional physics and experiments](../README.md)** · The quantity
> accumulated along a path comes from an assumed phase law.

[Gravity](../../../README.md) ·
[Matter on different paths](../../topics/paths.md)

[What to measure](joining_paths.md) · [A transfer to cesium](held_atoms.md) ·
[Reproduce the numbers](../checks/atom_paths.md)

## One mark

Work in one vertical dimension, with $z$ positive upwards. Number the new
presents with $n$. Let $h$ be the duration of a tick in our laboratory units and
$U_n(z)$ the potential energy per unit of inertia. Write $K_n$ for a signed
laser wave number transferred in a pulse. Between pulses it is zero.

A beam of the same kind of atom gives us a conversion $s$. A pulse that
transfers $K$ changes the speed by $sK$. One can also measure $s$ by multiplying
a matter wavelength by the corresponding speed and dividing by $2\pi$. In
conventional units $s=\hbar/m$. This is an observed property of the Collection.
No count of the Entities inside it appears here.

Try the following slow-motion phase, in radians, along a possible path.

$$
S=\sum_n\left[
\frac{(z_{n+1}-z_n)^2}{2hs}
-\frac{h}{s}U_n(z_n)+K_n z_n
\right].
$$

This is the negative of the change in the internal action in
[the free step](../present/grouping_a_step.md), through the kinetic term, after
dropping a common rest contribution. A weak, static field adds the potential
term. The last term is the spatial phase of the laser. Laser offsets have to be
included when they differ between comparisons.

We have made two proposals. Alternatives interfere according to this phase. A
freely propagating narrow packet follows a path on which the first-order change
of the phase vanishes for displacements of an intermediate point. See
[Overstreet, Asenbaum and Kasevich](https://arxiv.org/abs/2008.05609) for the
related continuous calculation.

Move just $z_n$ by a small amount. Two successive kinetic terms change. Setting
the coefficient of the displacement to zero gives

$$
\frac{z_{n+1}-z_n}{h}-\frac{z_n-z_{n-1}}{h}
=-h\,U_n'(z_n)+sK_n.
$$

This is the usual pull in the weak field of the
[falling group](../field/falling_probes.md) and the observed recoil at a pulse.
It also works backwards. Start with a constant coefficient for the kinetic term
and another for the potential. Requiring the observed recoil fixes the first.
Requiring the same acceleration as a falling probe fixes the second. This
determines both coefficients **within this choice of phase**. It leaves the
strength of the source in $U$ open.

Each new mark can append its part of the phase using the last two positions.
Varying an intermediate position is a way to check the motion Rule. It doesn't
require the Observer to consult a future position to move an atom.

## Move just the ring

Write $U_n=U_{0,n}+\epsilon V_n$, where $V_n$ is the change due to the tungsten.
Differentiate the phase with respect to $\epsilon$ at zero. All the changes of
intermediate positions multiply the coefficients we just set to zero. The
explicit change of potential remains.

For fixed endpoints this is immediate. At a shared moving endpoint the momentum
terms cancel if the packets enter and leave in the same state, including the
laser pulses. With imperfect overlap one must also account for the phase from
the separation at detection. We use the ideal closed paths for the first-order
estimate.

Choose the measured sign to give a negative result as the top path approaches
the ring from below. The upper pair contributes

$$
D(u,l)=\frac{h}{s}\sum_n [V_n(u_n)-V_n(l_n)].
$$

Subtract the same expression for the lower pair, used as a reference. The
potential is negative close to the tungsten. In this convention $F=V'$ is the
work per unit inertia per unit **upward** displacement. The upward acceleration
is $-F$.

For one step, set $d=u-l$. We can see exactly what's missing in an average of
deflections. Integrating twice by parts gives

$$
V(u)-V(l)-\frac d2[F(u)+F(l)]
=-\frac12\int_l^u (x-l)(u-x) F''(x)\,dx.
$$

A uniform pull and any constant gradient cancel, even when they change from mark
to mark. The curvature of the pull survives. This is one way to relate the
[three-cloud comparison](../laboratory/atom_experiments.md) to an interference
measurement. The potential at the two ends is enough to calculate the left side
if we also know the two slopes.

In a light-pulse experiment $d=s\,\Delta K\,w(t)$, with $w$ the time since
splitting or the time left to recombination, whichever is shorter. Thus the
phase is $\Delta K$ times a time-weighted integral of the **mean slope across
the gap**. The explicit $s$ cancels. It still determines how wide a gap the
pulses produce.

## How we calculated the paths

We use the [published geometry](https://par.nsf.gov/servlets/purl/10340035N) and
a simplified launch. The 1.25 kg tungsten ring occupies 170 degrees of an
annulus, with inner radius $a=68$ mm, outer radius $b=78$ mm and height $H=30$
mm. On the axis, every angular sector gives the same potential per unit mass.
For uniform density, integrate first over radius, then over height.

$$
V(z)=\frac{-GM}{H(b^2-a^2)}
\left[J_b(x)-J_a(x)\right]_{x=z-H/2}^{z+H/2},
\qquad
J_r(x)=x\sqrt{r^2+x^2}+r^2\operatorname{asinh}(x/r).
$$

Here $G$ sets the amplitude for comparison with the paper. For rubidium-87 we
use the [recoil input LKB-20](https://arxiv.org/abs/2409.03787),
$2\pi s=4.59135925890\times10^{-9}$ square meters per second.

Put the mirror pulse at $t=0$, the other two at $\pm T$, $T=0.82$ s. Let $R$ be
the top path's apex relative to the ring and $L=0.25$ m. In meters and seconds
we used

$$
\begin{aligned}
u&=R-\tfrac12(9.80)(t-t_a)^2+(L/T)\min(t,0),\\
d&=L(1-|t|/T),\qquad l=u-d,\\
B&=0.24+tL/(26T).
\end{aligned}
$$

The reference paths are $u-B,l-B$. The last term in $B$ uses the two-recoil
relative launch speed compared with the 52-recoil split. Each narrow pair is
centered on $u$ or $l$ and extends $d/26$ to either side. We estimated
$t_a=0.14$ s from the timing in Figure 1B. The diagram is schematic. The fixed
apex time, reference spacing at the mirror pulse, ideal pulses and axial paths
are approximations. We don't have the authors' full trajectory information or
the covariance of their source position errors.

Integrate separately on each side of the mirror pulse. Doubling the quadrature
order from 64 to 128 changes the readings by less than $0.00005$ milliradians.
The uncertainty in the paths matters much more.

| Apex time after mirror | Remainder at +4.3 cm | At +8.9 cm | Full minus halves, two-deflection proposal, at +4.3 and +8.9 cm |
| ---------------------- | -------------------: | ---------: | --------------------------------------------------------------: |
| 0.10 s                 |                 −246 |       −250 |                                                      +182, +247 |
| 0.14 s                 |                 −231 |       −229 |                                                      +175, +220 |
| 0.18 s                 |                 −212 |       −196 |                                                      +166, +183 |

All readings in the table are milliradians. The last column uses actual slopes.
Replacing the slopes by the narrow measurements in our model changes the scaled
responses by at most 2.24 milliradians at the six heights for $t_a=0.14$ s. The
phase difference Rule gives zero in the last column at every height, for any
common choice of paths. The
[Lean checks](https://github.com/mkanat/axioms/blob/main/physics/gravity/notes/checks/JoiningPaths.lean)
cover the finite identities.

## What do the repeats say?

The [data file](https://dataverse.harvard.edu/api/access/datafile/5257879) gives
nine rows at six heights. Each row has a wide reading $W$ and two already scaled
narrow readings $A,C$. Form $r=W-(A+C)/2$ **in each row**. Assume independent
Gaussian errors initially. The variance is
$\sigma_W^2+(\sigma_A^2+\sigma_C^2)/4$. Combine the remainders at each height
with inverse variance weights.

| Apex in cm | Measured remainder in mrad | Approximate reading of the authors' prediction in Figure 2C |
| ---------: | -------------------------: | ----------------------------------------------------------: |
|     −27.99 |               −64.8 ± 40.9 |                                                          +5 |
|     −20.36 |               +45.4 ± 36.2 |                                                         +12 |
|     −11.14 |                −9.4 ± 34.5 |                                                         +34 |
|      −0.28 |               −68.4 ± 32.0 |                                                         −45 |
|      +4.31 |              −124.6 ± 23.9 |                                                        −222 |
|      +8.95 |              −181.5 ± 28.4 |                                                        −222 |

The following are our checks. The paper uses a likelihood ratio and reports a
seven-standard-deviation rejection of zero.

- **Use the stated errors.** The sum of squared standardized remainders is 76.85
  for six heights, or 88.21 for all nine rows. Drop any one row and the sum
  stays above 55.9 for eight. Even dropping the entire most significant height
  leaves 35.86 for five.
- **Allow unknown correlations.** For any one row the standard deviation can be
  at most $\sigma_W+(\sigma_A+\sigma_C)/2$. One row is still 3.54 of these units
  from zero. With the stated Gaussian marginal scales and jointly Gaussian
  errors, a bound on the chance of at least one excursion this large in nine
  rows is 0.0037. This allows arbitrary correlations. It assumes unbiased
  readings and correct error sizes.
- **Ask the repeats how big the errors are.** The two upper narrow readings at
  +8.95 cm differ by 3.41 combined standard errors. The remainders scatter about
  their own six means by a total of 11.37 squared error units with just three
  degrees of freedom. If every error has been underestimated by the same factor,
  the estimated factor is 1.95. With this change the test of six unrestricted
  means against zero gives $F(6,3)=3.38$, tail probability 0.17. Only three
  independent differences estimate the noise.
- **Ask for the predicted shape.** Multiply the six Figure 2C predictions by one
  common factor. With the same noise estimate the best value is 0.67, with a 95%
  Student interval from 0.17 to 1.18. The test of zero has a two-sided tail
  probability of 0.024. Allowing an additional constant offset changes that to
  0.080. These tests treat the shape as given. The offset and noise rescaling
  are sensitivity checks, without evidence for a specific physical cause.

## Does the full calculation fit?

The paper's prediction bands include uncertainty in the position of the source.
For this comparison combine the repeats **separately for each instrument**. We
extracted the band centers and half widths from the vector drawings in Figure 2.
Each entry below is a sum of squared residuals in units of the corresponding
errors, for six heights and no fitted normalization.

| Treatment of the prediction errors                                                  |  Wide | Upper narrow | Lower narrow |
| ----------------------------------------------------------------------------------- | ----: | -----------: | -----------: |
| Use only measurement errors                                                         | 18.91 |        21.50 |         1.70 |
| Add the plotted widths independently in quadrature                                  |  3.72 |        15.00 |         1.67 |
| One common shift with the same sign at every height, weighted by the plotted widths | 13.00 |        16.04 |         1.70 |

The middle row gives 0.62 per point for the wide readings, close to the reported
0.6. Neither prescription recovers a measured covariance matrix. The numbers are
sensitive to how the uncertainties are shared. The wide reading in our
approximate model gives 19.80 with measurement errors alone. The upper narrow
reading gives 32.71. It is particularly sensitive to the exact path near the
change in direction of the pull.

**There are two distinct questions here.** The end deflections alone leave large
residuals. How accurately the phase Rule predicts the entire experiment is
harder to judge. We would want the individual shots, the surveyed paths and the
common position errors before turning these residuals into a change of the
gravitational Rule.

[Use the distant readings to predict a second experiment](held_atoms.md) ·
[Code and data](../checks/atom_paths.md)
