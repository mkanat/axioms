# Calculating the neutron counts

> **[Traditional physics and experiments](../README.md)** · These predicted
> counts require a model of neutron states and a fit to detector scans.

[Gravity](../../../README.md) ·
[Laboratory measurements](../../topics/laboratory.md)

[What the neutron brings to the second mirror](two_neutron_mirrors.md) ·
[Bounds for any extra attraction](ordered_levels.md) ·
[Reproduce the calculations](../checks/neutron_scans.md)

## From the step to the gaps

Take the [proposed action for a coasting body](../field/ten_velocities.md). Near
a supported laboratory, use the weak-field, slow-motion expansion of the rate of
a mechanism,

$$
1+\frac{\Phi(z)}{c^2}-\frac{v^2}{2c^2},\qquad \Phi(z)-\Phi(0)=gz.
$$

The rest phase advances with the negative of this rate times the
[rest angular frequency](../strength/source_strength.md). Removing a common
phase, the vertical contribution to the action in radians during a laboratory
interval $dt$ is $(\dot z^2/2-gz)dt/h_*$, with $h_*=\hbar/m_n$. Laboratory
seconds count cycles of an actual reference device. The presents advance in the
same way throughout this comparison.

Add a matter Rule. Take free vertical waves of wave number $k$ to turn at
angular frequency $h_*k^2/2$, add $gz/h_*$ locally to this generator, and
superpose amplitudes linearly. One way to see the free term is to take the
momentum per unit inertia $h_*k$ in the Legendre transform of the kinetic term
above. Require a node on an ideal mirror. This gives

$$
i h_*\partial_t\psi=
\left(-\frac{h_*^2}{2}\partial_z^2+gz\right)\psi,\qquad
\psi(0,t)=0.
$$

The choice of a complex amplitude, the evolution and the detection Rule are
physical hypotheses. The equations are a smooth approximation. No discrete law
for the neutron's constituents has been supplied.

We can measure $2\pi h_*=\lambda v$ by neutron diffraction and flight without
using any gravitational source. For a numerical cross-check multiply the
[measured speed for one silicon spacing](https://arxiv.org/abs/0801.0028) by
[the measured spacing](https://arxiv.org/abs/1203.5425),

$$
(2060.267004\ \mathrm{m/s})(192015.5702\ \mathrm{fm})
=3.95603344\times10^{-7}\ \mathrm{m^2/s}.
$$

The second reference warns that the surface spacing in a reflection experiment
can differ from the bulk spacing. It excluded this neutron datum from the
precision adjustment. Here even one part per million in the product moves a
1,000 Hz line by only 0.00034 Hz. We use this as a laboratory input with a
limited purpose.

Set $\ell=(h_*^2/(2g))^{1/3}$ and put $x=z/\ell$. The stationary problem in
units $g\ell$ is $-f''+xf=af$. If $\operatorname{Ai}(-a_n)=0$ with $a_n$
increasing, then

$$
f_n(x)=\frac{\operatorname{Ai}(x-a_n)}{\operatorname{Ai}'(-a_n)},
\qquad
\nu_{pq}=\frac{g\ell}{2\pi h_*}(a_q-a_p).
$$

The length comes from balancing the two terms in the equation. Here $\ell=5.869$
micrometres. Ratios of frequencies eliminate both laboratory inputs. For
absolute frequencies use the 2021 corner-cube measurement $g_0=9.80492469$
metres per second squared. We get 972.3397 and 865.8160 Hz for $1\to6$ and
$2\to7$. For $1\to7$ and $2\to9$ we get 1120.35 and 1141.59 Hz. Use the later
local reference 9.80491647 for that later scan.

## What was actually measured?

We used the vertical error bars in the vector figures in
[Micko et al.](https://arxiv.org/abs/2301.08583),
[Micko's dissertation](https://doi.org/10.34726/hss.2023.105602) and
[Lachaume's dissertation](https://doi.org/10.34726/hss.2026.125742). The
[ILL data record](https://doi.ill.fr/10.5291/ILL-DATA.3-14-412) asks for a
login. We did not obtain neutron arrival records, per-run mirror readouts or a
full covariance matrix.

Call the sum of squared residuals divided by the respective squared errors $Q$.
Treat the plotted errors as independent standard errors for this diagnostic. The
local uncertainties below use the inverse of the weighted derivative matrix
product at the minimum, with no rescaling. Shared backgrounds, calibration,
grouping and selection of these scans can affect those uncertainties. Our tests
concern the measurements recoverable from the figures.

A useful comparison requires no line shape. At a given frequency subtract the
two rates measured with opposite phases and divide by the square root of the sum
of their error variances. Sum the squares of these numbers. This is the minimum
cost of giving both measurements at each frequency any one common predicted
rate.

| Frequency scan           | Matching pairs | $Q$ for no phase effect |
| ------------------------ | -------------: | ----------------------: |
| 2021, slower range       |             14 |                   200.3 |
| 2021, wider range        |             20 |                   541.1 |
| 2024, higher transitions |             14 |                   102.9 |

This tests a specific loss of information. If some other feature of the first
encounter remains correlated with the drive, it could also make the two settings
different.

## How far do two states get us?

Let $\tau=0.152/v$ be the time on each vibrating section and $T=0.340/v$ on the
middle section. Here $v$ is the horizontal speed in metres per second. Put
$\delta=2\pi(\nu-\nu_{pq})$, let $A$ be the peak mirror speed and define

$$
\Omega=\frac{A}{\ell |a_p-a_q|},\quad
w=\sqrt{\Omega^2+\delta^2},\quad
s=\frac{\sin(w\tau/2)}{w},\quad
\psi=\frac{\delta T+\phi}{2}.
$$

In a frame turning with the drive, drop the rapidly oscillating component and
keep just the two states. Each pulse has diagonal entries
$\cos(w\tau/2)\pm i\delta s$ and off-diagonal magnitudes $\Omega s$. Multiply
the two pulses with the relative phase advance in between. The probability of
losing the initial state is

$$
P=\left[2\Omega s\left(\cos(w\tau/2)\cos\psi-
\delta s\sin\psi\right)\right]^2.
$$

At resonance it vanishes for $\phi=\pi$. Take an average over the beam and fit a
rate $B-C_{pq}\langle P\rangle$. Use one baseline and one contrast per
transition. For the slower scan $4.5<v<11$, use the measured speed shape in
Micko's Table 3.3, proportional to
$(v-3.347)^{1.704}\exp[-(v-3.347)^2/(2\cdot3.977^2)]$ on that interval. The two
drive speeds are 2.5 and 2.2 mm/s.

| Inputs to the fit                                  | Shift of $1\to6$ in Hz | Shift of $2\to7$ in Hz |   $Q$ |
| -------------------------------------------------- | ---------------------: | ---------------------: | ----: |
| 28 rates, fixed frequencies                        |                      0 |                      0 | 31.91 |
| 28 rates, one frequency scale                      |       $+0.461\pm0.129$ |                   tied | 19.36 |
| 28 rates, independent centers                      |       $+0.464\pm0.131$ |       $+0.354\pm0.623$ | 19.35 |
| Also 16 drive-strength points, independent centers |       $+0.442\pm0.119$ |       $+0.337\pm0.484$ | 44.34 |

Here the shifts absorb the apparatus response too. They are relative to the
reflector prediction before rotation and other corrections. The one-scale rule
makes a particularly useful prediction in a fit allowing both centers to vary,

$$
\nu_{27}-\frac{a_7-a_2}{a_6-a_1}\nu_{16}=0.
$$

The estimate is $-0.059\pm0.634$ Hz including the fitted covariance. The
published frequencies from a _common_ acceleration have this ratio by
construction. We have to separate the centers to test it.

Fitting only the 14 in-phase rates gives a predicted $Q=12.83$ on the reversed
rates. Training in reverse gives 14.98. Neither value includes uncertainty in
the fitted prediction. Substituting the other beam model in Table 3.3 changes
the first line's free shift from 0.464 to 0.466 Hz. Changing both drive
strengths by four percent moves it by less than 0.001 Hz. One degree of phase
error moves it by about 0.042 Hz. The
[preliminary report](https://arxiv.org/abs/2301.08583) gives $972.81\pm0.12$ Hz
from a larger combined fit.

## Following the rest of the states

In coordinates translated with the mirror, the amplitudes obey, up to a common
phase,

$$
\dot c_m=-i\omega_m c_m+
\dot z_\mathrm{mirror}\sum_n D_{mn}c_n,\quad
\omega_m=g\ell a_m/h_*,\quad
D_{mn}=\frac{1}{\ell(a_m-a_n)}\quad(m\ne n),\quad D_{nn}=0.
$$

This is the [moving-boundary calculation](https://arxiv.org/abs/1908.09723) with
the signs of the states chosen to make every slope at the surface positive.
Integration by parts gives $D$ from $\partial_z$ and the boundary term. In
particular $D$ is antisymmetric. Evolution preserves total probability on a
smooth section.

At a vertical step of size $b\ell>0$ into the next section, project the old
state onto the new half-line. In row $m$, column $n$, the overlap is

$$
\int_0^\infty f_m(x) f_n(x+b)\,dx
=\frac{f_n(b)}{a_m-a_n+b}.
$$

Subtract the two Airy equations and integrate to get this formula. Use its
transpose for a downward step and the identity at zero. Even with precisely
aligned mean heights, an oscillating plate meets a fixed one at different
heights during a cycle. This abrupt projection is an approximation to
transmission at the edges.

For a sinusoidal velocity use Fourier components of the solution at multiples of
the drive frequency. Rotate the $k$th component by $i^k$. The extended frequency
matrix has diagonal blocks $\operatorname{diag}(\omega_m)+2\pi k\nu I$ and
nearest off-diagonal blocks $AD/2$ below, $-AD/2$ above. Start in component
zero, propagate by the matrix exponential and sum the components with their exit
phases. Keep the same initial phase throughout a neutron's flight. Average the
final probabilities over it and the horizontal speed.

We used up to 32 vertical states, Fourier indices from $-5$ to $+5$, 14 drive
phases and 512 speed nodes in the main 2021 fits. An independent integration for
12 states at 8 m/s with six initial phases, 4.1 Hz above the first line, agrees
to within $3\times10^{-10}$ in probability at Fourier cutoff 6. This checks the
time evolution at fixed truncation. Changing the number of states is a separate
test.

For transition probabilities $P_{mn}$ from $n$ to $m$, fit the rate

$$
B+\sum_{m,n\le3}\sqrt{w_m w_n}\,(P_{mn}-\delta_{mn}).
$$

This assumes matched preparation and selection, incoherent mixtures entering the
first drive and no phase measurement after the second. The amplitudes between
the two drives remain coherent. Fit $B,w_1,w_2$ and fix $w_3$ near the tabulated
contribution, 0.62 and 0.08 counts per thousand seconds in the two 2021 runs.
Letting $w_3$ float changes each estimated excess acceleration by less than 0.1
mm/s².

### Two 2021 scans

Include the vertical Coriolis correction for a beam with a westward component
$v\sin(17.62^\circ)$, following Micko's Section 4.2.3. Its magnitude is about
0.25 mm/s². The reflector already measures the acceleration of a stationary
object relative to the rotating laboratory. The remaining corrections of order
$v^2/R_\mathrm{Earth}$ are about 0.01 mm/s². The calculations here allow for the
westward motion and neglect these smaller terms.

The wider scan in Figure 5.21 accepts speeds up to 14 m/s. It has 50 plotted
rates. Its drive setting is 3.6 mm/s. Like the dissertation we fit a scale
factor on that setting and get 0.867, close to the reported 0.862. Keeping the
setting fixed gives $Q=65.99$ and an excess of 10.82 mm/s². The first scan uses
the nominal settings above.

| Fit         | Extra downward acceleration in mm/s² |   $Q$ | $Q$ at zero |
| ----------- | -----------------------------------: | ----: | ----------: |
| Slower scan |                        $9.00\pm1.97$ | 19.90 |       40.01 |
| Wider scan  |                        $9.86\pm1.42$ | 59.69 |      104.60 |

Using the slower scan's shift in the wider one gives $Q=60.05$ after refitting
the rate and drive parameters. Withholding the seven points at intermediate
phases in the wider scan gives $Q=14.32$ on those points, a less satisfactory
prediction than the simple reversal test. Using 18, 24 and 32 states, the
excesses in the slower scan are 8.63, 8.89 and 9.00. In the wider scan they are
9.14, 9.65 and 9.86. These variations are one reason to avoid treating the last
digit as physical precision.

The dissertation's full 2021 analysis, including other observations, gives
$9.81253\pm0.00069$ m/s² before subtracting a systematic shift of
$0.00061\pm0.00065$. Equation (6.3) reports a discrepancy of 7.43 standard
deviations. The printed rounded inputs give 7.38. We do not combine this as a
further independent experiment or apply a second correction for the same
neighboring states to our own fits.

### Repeats and other transitions

The earlier [Rabi experiment](https://arxiv.org/abs/1902.08775) had a fitted
acceleration of about $9.866\pm0.042$ m/s². Both quoted transition frequencies
come from that fit. The [earlier account](https://arxiv.org/abs/1512.09134) also
has an error of about 0.04. These are too imprecise to arbitrate the newer
comparison.

In [Lachaume's Section 4.3](https://doi.org/10.34726/hss.2026.125742) the 2023
repeat of $1\to6$ gives $9.8078\pm0.0033$ before the small corrections. That is
within one quoted error of its local reflector. It does not reproduce a
discrepancy of seven standard deviations. It also lacks the precision to
establish that the effect in 2021 went away.

The 2024 pair $1\to7$ and $2\to9$ provides a different test. Use the 28 plotted
bars in Figure 4.3 and the speed law in Equation (2.58). We take the shifted
Maxwell distribution with offset 2.5 m/s and width 4.42 m/s between 4.5 and 14
m/s. The assumed limits give a mean of 9.15 m/s, close to the 9.2 in Appendix G.
The individual apertures and measured drives for each exposure are unavailable
here. We use 3.6 mm/s and fit the two rate contributions without a free
background, as in the displayed model. We take the plotted rates as already
corrected for background. This scan uses 12 phases and 384 speed nodes at 32
states.

| Calculation                               | Shift from the reflector in mm/s² |   $Q$ | Increase at zero | Increase at +9 |
| ----------------------------------------- | --------------------------------: | ----: | ---------------: | -------------: |
| 32 states, moving edges                   |                   $-15.06\pm3.64$ | 22.51 |            13.11 |          29.87 |
| 32 states, ignore the instantaneous steps |                   $-15.41\pm3.64$ | 21.59 |            13.73 |          30.79 |
| Published Figure 4.4                      |                           $-14.9$ | 57.22 |             12.9 |   outside plot |

These shifts are **before** the small systematic adjustments for this scan.
Table 4.3 gives +0.276 mm/s² from rotation and a possible phase contribution
down to −0.652. Its displayed worst-case sum is −0.376. Subtracting that from
9.7900 gives 9.7904, while the conclusion prints 9.7896. The discrepancy in sign
has little effect on the test. The table here uses the uncorrected result. The
published fit uses 62 input observations. Absolute costs for the two data
reductions cannot be compared directly.

Varying the speed limits at 22 states gives excesses from −16.4 to −14.7 mm/s².
Taking the plotted rates to include the stated 0.60 counts per thousand seconds
of background moves the 32-state answer to −13.5. None of these tests lets a
positive shift of +9 mm/s² account for the scan.

There is a distinction between two error measures in this example. The
dissertation reports a discrepancy of about two of its quoted errors. It uses an
increase of **3.53** in $Q$ for a joint region in three parameters. Reading the
37 numerical points in its Figure 4.4, we recover the projected limits −21.94 to
−7.57 mm/s². Following the profile with a rise of **one** gives −18.71 to
−11.12. That is the conventional local single-parameter comparison when the
likelihood is Gaussian. The plotted cost at the reflector exceeds the minimum by
about 12.9. Neither calculation includes unknown systematics.

### Do the two higher lines actually agree?

For a diagnostic, let the angular frequencies of levels 7 and 9 shift
independently. Keep the other levels, the shapes of the states and the drive
coupling fixed. This changes all transitions involving those levels. The result
in hertz is

$$
\delta\nu_{17}=-1.17\pm0.30,\qquad
\delta\nu_{29}=+1.19\pm0.61.
$$

We get $Q=17.57$. Constraining the first shift to zero while leaving the second
free raises $Q$ by 14.19. Constraining it to −0.033 Hz, the
[one percent attraction bound](ordered_levels.md), costs 13.47. Counting the
stated background again as a sensitivity check gives −1.01 and +0.92 Hz. The
second, weaker line is sensitive to the beam distribution. We tried the split
after seeing the discrepancy, and these two shifted levels are a diagnostic
choice. A real additional force could also change the couplings and every other
level. The separate fit does not establish a new interaction.

The next question is [what the mirror surfaces can do](mirror_slopes.md).
