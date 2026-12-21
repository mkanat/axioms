# From two abundances to three laboratory readings

[What this tests](../cosmology/abundances.md) ·
[Sources and data locations](../verification.md#light-elements-and-laboratory-gravity)

Use the laboratory apparatus only **after** estimating the expansion rate from
the elements. A separate reverse test asks how easily extra radiation can change
the answer.

## Put the strength in seconds

Let $E$ be one MeV in joules. The code gives temperatures as energies in MeV.
For temperature $T$ in those units, photons contribute $u_\gamma=\pi^2T^4/15$.
Multiply each numerical energy density by $E^4/(\hbar c)^3$ to get joules per
cubic meter. Thus the
[uniform expansion equation](../cosmology/expansion.md#what-does-this-rule-out)
and the
[source conversion](../strength/source_strength.md#an-attempt-to-set-the-coefficient-to-one)
together give

$$
A^2=\frac{8\pi G E^4}{3\hbar^3 c^5},\qquad
S=\sqrt{\chi}\,\tau=\sqrt{\frac{3}{8\pi}}A\left(\frac{\hbar}{E}\right)^2,
\qquad
G=\frac{c^5 S^2}{\hbar}.
$$

Only $A$ is needed to run the network at a given composition and photon weight.
The other equalities translate that result for use in the laboratory.

## Run the checks

In the
[notes directory](https://github.com/mkanat/axioms/tree/main/physics/gravity/notes)
of an axioms checkout, combine the Python blocks in this page with the
[cylinder integrals](../laboratory/atom_experiments.md#reproducing-the-estimate).
The quick replay requires NumPy and SciPy. It uses the rounded fits printed
below and [the gold measurements](gold_spheres.py).

````sh
work=$(mktemp -d)
{
  awk '/^sketch =/ {exit} /^```python$/ {inside=1; next} inside' laboratory/atom_experiments.md
  awk '/^```python$/ {inside=1; next} /^```$/ {inside=0} inside' checks/abundances.md
} > "$work/run.py"
export PYTHONPATH="$PWD/checks"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 "$work/run.py" lab
````

To estimate the strengths independently, use a checkout of
[PRyMordial at this revision](https://github.com/vallima/PRyMordial/tree/725d8a8db3ad5ea2630580d825c9d0d69ed76533).
The program makes disposable copies of the two needed directories. We ran Python
3.13.15 with NumPy 2.5.5, SciPy 1.18.1, vegas 6.4.1 and gvar 13.1.11. The last
argument specifies the number of workers. A full run can take tens of minutes.

```sh
git clone https://github.com/vallima/PRyMordial.git "$work/PRyMordial"
git -C "$work/PRyMordial" checkout --detach 725d8a8db3ad5ea2630580d825c9d0d69ed76533
python3 "$work/run.py" "$work/PRyMordial" fresh 3 > "$work/fit.log"
python3 "$work/run.py" lab "$work/fit.log"
python3 "$work/run.py" "$work/PRyMordial" fit,alternatives,rates,checks,radau 3
```

- `fresh` recalculates the thermal corrections for every trial. `fit` uses the
  distributed tables. Both start with $A=0.4$, $b=6$ for **every** weight. In
  the printed rows the columns are $A,b,Y,10^5\,\mathrm{D/H}$,
  $10^{10}\,\mathrm{Li/H},N_{\mathrm{eff}},10^{44}S,10^{11}G$ in SI units where
  applicable. The network combines lithium-7 and beryllium-7 to allow for
  beryllium decay.
- `alternatives` repeats the fits with individual inputs changed. Only the row
  called `hidden` uses the measured phase. Its first number is the extra
  radiation in units defined [below](#what-else-can-speed-up-expansion).
- `rates` and `checks` print just the four outputs from $Y$ through
  $N_{\mathrm{eff}}$ at specified inputs. The former also prints derivatives and
  error estimates. These runs and `alternatives` use the distributed thermal
  corrections unless explicitly recalculating them.

## Estimate the two targets

Use inverse variance weights on each total helium number ratio $y$ and
separately on each $\log_{10}(\mathrm{D/H})$. Increase the error of a mean by
the square root of the reduced sum of squared residuals if that exceeds one. The
factors before applying this lower limit are 1.147 and 0.992. Then transform the
means and propagate the errors.

For helium we use $Y=4y/(1+4y)$, the light-element convention. We neglect metals
in this conversion. The first fifteen unflagged systems reproduce the reported
$y=0.08146\pm0.00058$. The last of them has oxygen to hydrogen ratio
$(4.01\pm0.16)\times10^{-5}$. A strict cut below $4\times10^{-5}$ on the printed
central values keeps fourteen. This changes $Y$ from 0.24577 to 0.24595 and
$10^{11}G$ from 6.61 to 6.62. Deuterium gives
$10^5\,\mathrm{D/H}=2.5270\pm0.0304$.

```python
import json
import re
import shutil
import sys
import tempfile
from contextlib import chdir
from functools import cache
from hashlib import sha256
from math import log, pi, sqrt
from multiprocessing import get_context
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root

# Total helium number ratios in units of 10^-5. The last pair has O/H = 4.01e-5.
helium = [
    (8277, 278),
    (7952, 281),
    (8386, 241),
    (8748, 250),
    (8267, 581),
    (8641, 304),
    (8003, 206),
    (8146, 321),
    (7847, 281),
    (7886, 136),
    (8231, 206),
    (8180, 113),
    (7952, 171),
    (8303, 145),
    (8063, 170),
]
# Thousandths of a dex in log10(D/H).
deuterium = [
    (-4589, 26),
    (-4597, 18),
    (-4622, 15),
    (-4582, 12),
    (-4588, 12),
    (-4601, 9),
    (-4619, 26),
]


def mean(rows, unit):
    x, s = np.array(rows).T * unit
    w = s**-2
    m = np.average(x, weights=w)
    spread = sqrt(w @ (x - m) ** 2 / (len(x) - 1))
    return m, max(1, spread) / sqrt(sum(w))


def fraction(rows):
    y, s = mean(rows, 1e-5)
    return 4 * y / (1 + 4 * y), 4 * s / (1 + 4 * y) ** 2


Y, sY = fraction(helium)
log_ratio, sd = mean(deuterium, 0.001)
D = 10 ** (log_ratio + 5)
sD = D * log(10) * sd
sigma = np.array([sY, sD])
rates = "npdg dpHe3g ddHe3n ddtp tpag tdan taLi7g He3ntp He3dap He3aBe7g Be7nLi7p Li7paa".split()


def strength(A):
    hbar = 6.62607015e-34 / (2 * pi)
    tick = sqrt(3 / (8 * pi)) * A * (hbar / 1.602176634e-13) ** 2
    return tick * 1e44, tick**2 * 299792458**5 / hbar * 1e11
```

## Two electron tests

For
[the total count](../strength/source_strength.md#count-them-from-the-elements),
use a blackbody photon density $2\zeta(3)(k_BT_0/\hbar c)^3/\pi^2$ at
$T_0=2.72548$ K. Count one electron per hydrogen nucleus and two per helium
nucleus. Use the [same volume](supernovae.md#from-a-count-to-a-radio-prediction)
and [laboratory electromagnetic quantities](burst_sample.py) as for the radio
test. Even if all the electrons counted by the Rule fit inside a single flat
ball at the inferred mean density, its radius could be only 5,832 Mpc. Our
volume assumption requires at least 10,800 Mpc.

For
[Hutchison's H1a](../strength/source_strength.md#could-an-electron-and-the-expansion-rate-give-us-the-strength),
use $H_0=2G\hbar/(\pi c^2r_e^3)$ with the same classical electron radius as
[in the distance calculation](supernovae.md#run-the-electron-relation-backward).
Its fractional uncertainty here comes almost entirely from the inferred $G$.

```python
def electron_test(A, b):
    from scipy.special import zeta

    c, hbar, kb = 299792458, 6.62607015e-34 / (2 * pi), 1.380649e-23
    per_count = hbar * c / (137.035999177 * 9.1093837139e-31 * 1.67262192595e-27)
    mpc = 1e6 * 149597870700 * 648000 / pi
    volume = 4 * pi / 3 * (90 * 120 * mpc) ** 3
    photons = 2 * zeta(3) / pi**2 * (kb * 2.72548 / (hbar * c)) ** 3
    print("photons/m³", photons, "volume", volume)
    for ratio, electrons in [(b, 1 - Y / 2), (5.7, 0.5)]:
        density = electrons * ratio * 1e-10 * photons
        count = density * volume
        g = strength(A)[1] * 1e-11
        print("density, count, G bound", density, count, per_count / sqrt(count))
        required = (per_count / g) ** 2
        radius = (required / (4 * pi / 3 * density)) ** (1 / 3) / mpc
        print("required count, radius in Mpc", required, radius)
    electron_radius = 2.8179403205e-15
    rate = strength(A)[1] * 1e-11 * 2 * hbar / (pi * c**2 * electron_radius**3)
    print("H1a (km/s/Mpc)", rate * mpc / 1000)
```

## The two cylinder experiments

The first result of `cylinder_responses` is the 2014 geometric factor, in
inverse square millimeters. Its second result is a function returning the 2015
responses relative to the first. Use the two
[reconstructed heights](../laboratory/reading_the_cylinders.md). Multiply the
geometric factors in inverse square meters by

$$
(258\ \mathrm{kg})\,G\,\frac{4\pi}{780.24\ \mathrm{nm}}\,(0.160\ \mathrm{s})^2.
$$

Thus with $A$ numerical in inverse seconds the amplitudes in radians are
$4.09055 A^2$ and $4.16149 A^2$. The numerical factors are calculated from the
geometry, flight and laboratory units. Increasing quadrature order from 18 to 24
changes neither at the precision shown. We use 125 mm for the nominal drop and
change it and the 2015 upper height separately.

## The gold calibration

Use the
[fundamental Fourier amplitude](../laboratory/gold_spheres.md#what-to-multiply-the-readings-by).
With $g=10^{11}G$ in SI, masses in mg and distances in mm, the response in
attonewtons is

$$
F_i=10g\frac{2z(1.26)(86.6)}{[(d_i+1.27)^2-z^2]^{3/2}},\qquad z=0.0025.
$$

$d_i$ is the gap between the surfaces. The factor 10 converts units. For each of
the fifteen readings subtract the prediction and divide by the plotted half-bar.
Here are the sums of the squares.

| Photon weight | Nominal | Lower the entire curve 10% | Raise it 10% |
| ------------- | ------: | -------------------------: | -----------: |
| 0             |    69.1 |                       37.5 |        112.7 |
| 1             |    10.1 |                       13.9 |         11.8 |
| 2             |    26.6 |                       38.5 |         17.9 |

Treating the bars as independent gives a useful diagnostic. The last two columns
illustrate a common scale error. They don't model all correlations, alignment or
departures from sphericity. In particular, 17.9 across fifteen readings gives
little reason to drop the double weight from this test alone.

**Check the conversion in reverse.** Fitting a common amplitude to the same
points gives $g=6.74\pm0.40$ with the nominal inputs. The experimenters report
$7.26\pm0.43$ statistically with an additional systematic allowance of
$+0.73,-0.70$. To check the difference, fit our formula to the two reference
curves in the vector figure, allowing the sum of the radii to vary too. Both
give an effective sum of 1.279 mm. We get 6.311 and 6.864 for $g$. Their ratio
is 1.088, consistent to rounding with the reported ratio $7.26/6.67$. The
absolute conversion differs. We don't know the source of that difference. We
applied no correction to the predictions.

To repeat the curve check, run `lab` with two additional arguments. Pass the fit
log or `-` for the rounded fits, then the path to the original
[figure file](../laboratory/gold_spheres.md#reproducing-the-comparison). The
program reads the 201 vertices of each curve in PDF object 260.

```python
def phases(A, order=18, drop=125, shift=0):
    first, relative = cylinder_responses(order, drop)
    second = first * abs(sum(relative(np.array([35.05, 221.41 + shift]))))
    k = 4 * pi / 780.24e-9
    return np.array([first, second]) * 1e6 * 258 * k * 0.160**2 * strength(A)[1] * 1e-11


def laboratory():
    from gold_spheres import SCAN, DRIVE, RADII

    # Fast replay at the three published trial points, or use the fitted log.
    fits = {0: (0.437176, 4.75974), 1: (0.358387, 5.96924), 2: (0.315007, 6.56279)}
    if len(sys.argv) > 2 and sys.argv[2] != "-":
        fits.clear()
        for line in Path(sys.argv[2]).read_text().splitlines():
            group, _, raw = line.partition(" ")
            if group not in ("fresh", "fit"):
                continue
            name, values = json.loads(raw)
            assert max(abs((np.array(values[2:4]) - [Y, D]) / sigma)) < 0.01
            fits[int(name[1])] = values[:2]
        assert set(fits) == {0, 1, 2}
    a, b = fits[1]
    electron_test(a, b)
    gap, force, bar = np.array(SCAN).T
    factor = 2 * DRIVE * 1.26 * 86.6 * 10 / ((gap + RADII) ** 2 - DRIVE**2) ** 1.5
    print("Radian coefficients", phases(1))
    assert np.allclose(phases(1), phases(1, order=24), rtol=1e-7)
    for w, (A, _) in sorted(fits.items()):
        t, g = strength(A)
        pred = factor * g
        print("weight", w, "time", t, "G", g, "phases", phases(A))
        print(
            "nearest",
            pred[0],
            "sums",
            [float(sum(((force - z * pred) / bar) ** 2)) for z in (1, 0.9, 1.1)],
        )
    for mm in (-10, 0, 10):
        print(
            "change drop / change height",
            mm,
            phases(a, drop=125 + mm)[0],
            phases(a, shift=mm)[1],
        )
    # A separate check using a fitted normalization.
    inv_var = sum((factor / bar) ** 2)
    print("gold fit", sum(force * factor / bar**2) / inv_var, inv_var**-0.5)
    print("reverse check A", sqrt(0.97 * 0.547870 / phases(1)[0]))
    if len(sys.argv) == 4:
        import zlib
        from gold_spheres import FIGURE
        from scipy.optimize import least_squares

        # Inspect the two reference curves only after making the predictions.
        pdf = Path(sys.argv[3]).read_bytes()
        assert sha256(pdf).hexdigest() == FIGURE
        obj = pdf.split(b"260 0 obj", 1)[1].split(b"stream\r\n", 1)[1]
        plot = zlib.decompress(obj).decode("latin1")
        samples = []
        for block in re.split(r"\nQ\b|\nS\b", plot):
            if "338.2092" not in block or block.count(" l\n") != 199:
                continue
            y0 = float(re.search(r"338\.2092 ([0-9.]+) cm", block)[1])
            x, y = np.array(re.findall(r"\n([0-9.]+) (-?[0-9.]+) [lm]", block), float).T
            assert len(x) == 201
            gaps = 0.2 * 25 ** (x / 113.729)
            forces = 20 * (y + y0 - 24.558) / 113.729 - 5

            def residuals(p):
                g, r = p
                return (
                    2
                    * DRIVE
                    * 1.26
                    * 86.6
                    * 10
                    * g
                    / ((gaps + r) ** 2 - DRIVE**2) ** 1.5
                    - forces
                )

            result = least_squares(residuals, [7, RADII])
            print("curve", result.x, "max residual", max(abs(result.fun)))
            samples.append(result.x[0])
        assert len(samples) == 2
        print("curve ratio", samples[1] / samples[0])


if __name__ == "__main__" and sys.argv[1] == "lab":
    laboratory()
    sys.exit()
```

## Recalculate the expansion and reactions

Remove the default gravitational constant, Planck mass, critical density, baryon
density parameter and conversion to the baryon number ratio before import. Set
the latter ratio to $b\times10^{-10}$ directly. The critical density calculated
from $A$ only normalizes unused relic density outputs. Nuclear masses and the
rate conversion still use the atomic mass unit.

Run from 10 MeV to 0.001 MeV with the full network and the neutron lifetime
normalization. Replace the expansion rate in both temperature evolution and the
calculation of the scale factor. For the photon test change only the ideal
photon term. The neutrino temperature, pair annihilation and neutron and proton
conversion rates respond to the changed expansion.

### What else can speed up expansion?

As a sensitivity test add a free component $X$ with $T_X=T$ at the start,
$u_X=q(7\pi^2/120)T_X^4$, $p_X=u_X/3$ and no heat exchange. It cools inversely
with the scale factor. The coefficient $q=1$ starts it with the energy density
of one relativistic neutrino species including its antiparticle. This energy
density needn't track the photon density through pair annihilation.

In the reverse test alone, set $A=\sqrt{0.97(0.547870)/4.09055}$ from the first
phase and set $w=0$. Fit $q$ and $b$ to the elements. We get $q=2.07$ and
$b=5.06$. This demonstrates a degeneracy for these particular measurements. We
have added a source by hand. We have no evidence for that component here.

### Check the signs before integrating

In this revision, two quadratic splines used in the late stage can go negative
between positive entries. One such error is amplified in the reverse reaction.
Let $T_9$ denote temperature in billions of kelvin. At $T_9=0.012$, the two
tabulated rates bracketing the reaction $^7\mathrm{Li}+d\to{}^8\mathrm{Li}+p$
are about $2.7\times10^{-243}$ and $2.9\times10^{-241}$. In SciPy 1.18.1 the
quadratic interpolant gives $-1.16\times10^{-59}$ there. Multiplying by
$2.7736709\exp(2.2274166/T_9)$ for the inverse reaction gives
$-1.32\times10^{22}$. This is a numerical artifact.

The Radau integrator even reported success once with negative deuterium. Our
working copies use linear interpolation for the two affected forward tables,
leaving the inverse reaction formula unchanged. We check numerical success, the
sign of each final abundance and total nucleon count during the two nuclear
stages. We tolerate negative excursions below $10^{-12}$ in magnitude for trace
species and a relative count discrepancy of $10^{-6}$. Use `radau` to compare
BDF, Radau and a variant making all 22 quadratic nuclear interpolants linear.
The `original` rows in `checks` use the original interpolation with BDF.

```python
def inspect_rates():
    from scipy.interpolate import interp1d

    for name, t in [("anpLi6g", 1.1464), ("Li7dLi8p", 0.012)]:
        file = source / "PRyMrates/nuclear/other_nucl_rates" / (name + ".txt")
        x, y, _ = np.loadtxt(file).T
        i = x.searchsorted(t)
        assert 0 < i < len(x) and np.all(y > 0)
        raw = interp1d(x, y, kind="quadratic")(t)
        positive = interp1d(x, y, kind="linear")(t)
        print(name, y[i - 1 : i + 1], raw, positive)
        if name == "Li7dLi8p":
            print(
                "reverse", 2.7736709 * np.exp(2.2274166 / t) * np.array([raw, positive])
            )


def prepare(src, work, mode):
    for name in ("PRyM", "PRyMrates"):
        shutil.copytree(
            src / name, work / name, ignore=shutil.ignore_patterns("__pycache__")
        )
    init = work / "PRyM/PRyM_init.py"
    main = work / "PRyM/PRyM_main.py"
    assert (
        sha256(init.read_bytes()).hexdigest()
        == "7b52cdd4cf7a7c39082d6cdf4a2e4f3b67458dc20d6ff9f07c2b488ef1819e2f"
    )
    assert (
        sha256(main.read_bytes()).hexdigest()
        == "98f0724f27ace2927d38c3eec615def05bfbfd9c1c9cc09cfa91470417b3451f"
    )
    s, count = re.subn(
        r"^(GN|Mpl|rhocOverh2|Omegabh2|Omegabh2_to_eta0b|eta0b) = .+$",
        r"\1 = None",
        init.read_text(),
        flags=re.M,
    )
    assert count == 6
    if mode == "temperature":
        s = s.replace("T0CMB = 2.7255", "T0CMB = 5.451")
    init.write_text(s)
    old = "PRyMini.MeV_to_secm1*(rho_tot*8.*np.pi/(3.*PRyMini.Mpl**2))**0.5"
    new = "PRyMini.A*(rho_tot+(PRyMini.w-1)*PRyMthermo.rho_g(Tg))**0.5"
    s = main.read_text()
    assert s.count(old) == 1
    # The extra radiation branch solves for a single active neutrino temperature.
    s = s.replace(",dTNPdt(Tg,Tnue,Tnumu,T_NP)", ",dTNPdt(Tg,Tnu,Tnu,T_NP)")
    main.write_text(s.replace(old, new))
    # A quadratic spline for either of these rates can cross zero.
    network = work / "PRyM/PRyM_nuclear_net63.py"
    assert (
        sha256(network.read_bytes()).hexdigest()
        == "dfc634de131e740810f3e2992649f82747173495b2c8e6e0f849a69b1f6da577"
    )
    lines = network.read_text().splitlines()
    for j in (192, 197):
        assert "_spline = interp1d" in lines[j - 1]
        assert ("anpLi6g" if j == 192 else "Li7dLi8p") in lines[j - 1]
        if mode != "original":
            lines[j - 1] = lines[j - 1].replace("kind='quadratic'", "kind='linear'")
    text = "\n".join(lines) + "\n"
    if mode == "linear":
        text = text.replace("kind='quadratic'", "kind='linear'")
    network.write_text(text)
    for f in (work / "PRyMrates/nTOp").glob("*thermal_corrections.txt"):
        if mode == "drop":
            data = np.loadtxt(f)
            data[:, 1] = 0
            np.savetxt(f, data)
        elif mode == "fresh":
            f.rename(f.with_suffix(".unused"))
    sys.path.insert(0, str(work))


def model(mode, seed):
    import PRyM.PRyM_init as p
    import PRyM.PRyM_main as m

    p.numba_flag = False
    p.compute_nTOp_thermal_flag = mode == "fresh"
    if p.compute_nTOp_thermal_flag:
        import gvar
    assert p.compute_nTOp_flag and p.compute_bckg_flag and not p.smallnet_flag
    tight = mode == "tight"
    if tight:
        p.n_sampling *= 2

    def solve(*args, **kw):
        if kw["method"] == "BDF":
            tol = 2.5e-7 if tight else 1e-6
            kw.update(rtol=tol, atol=tol * 1e-9)
            if mode == "radau":
                kw["method"] = "Radau"
        else:
            assert kw["method"] == "LSODA"
            kw.update(rtol=1e-8, atol=1e-11)
        sol = solve_ivp(*args, **kw)
        if not sol.success:
            raise RuntimeError((p.A, p.w, p.eta0b, sol.t[-1], sol.message))
        if kw["method"] in ("BDF", "Radau"):
            numbers = np.array([1, 1, 2, 3, 3, 4, 7, 7, 6, 8, 6, 8]) @ sol.y
            if np.min(sol.y) < -1e-12 or np.max(abs(numbers - 1)) > 1e-6:
                raise RuntimeError(
                    ("invalid abundance", np.min(sol.y), np.max(abs(numbers - 1)))
                )
        return sol

    m.solve_ivp = solve

    @cache
    def run(A, b, w=1, tau=878.3, nacre=False, rate="", shift=0, extra=0):
        p.A, p.w, p.eta0b, p.tau_n = A, w, b * 1e-10, tau
        p.rhocOverh2 = (p.HubbleOverh * p.MeV_to_secm1 / A) ** 2
        p.nacreii_flag = nacre
        p.ReloadKeyRates()
        for name in rates:
            setattr(p, "p_" + name, shift if name == rate else 0)
        if p.compute_nTOp_thermal_flag:
            gvar.ranseed(seed)
        p.NP_thermo_flag = extra > 0
        args = ()
        if extra:
            assert extra > 0
            p.Tstart_NP = p.T_start / p.MeV_to_Kelvin
            k = extra * 7 * pi**2 / 120
            args = (
                lambda t: k * t**4,
                lambda t: k * t**4 / 3,
                lambda t: 4 * k * t**3,
                lambda *t: 0.0,
            )
        result = m.PRyMclass(*args).PRyMresults()
        if not np.all(result[4:] > 0):
            raise RuntimeError(result)
        return result[[4, 5, 7, 0]]

    return run
```

## Fit the strengths and check numerical errors

The first pass with the supplied thermal tables gives $(A,b)$ near
$(0.43718,4.760)$, $(0.35839,5.969)$ and $(0.31501,6.563)$ respectively. The
quick replay uses rounded fits with the thermal corrections recalculated at
every trial. The root finder checks both residuals independently against one
hundredth of a quoted observational error. This is a numerical tolerance. We are
comparing two adjustable quantities with two observations. We learn about the
weight by taking the resulting strengths somewhere else.

At $w=1$ let $J$ be the matrix of changes in the two calculated abundances with
$A$ and $b$. In the units used above we find

$$
\begin{pmatrix}\delta Y\\\delta(10^5\,\mathrm{D/H})\end{pmatrix}
\simeq
\begin{pmatrix}0.4929&0.001635\\13.72&-0.6917\end{pmatrix}
\begin{pmatrix}\delta A\\\delta b\end{pmatrix}.
$$

The corresponding logarithmic slopes with respect to $G$ at fixed $b$ are 0.359
and 0.973. Compare 0.363 and 0.989 in
[Yeh et al.](https://arxiv.org/abs/2601.22239) at their reference point. Our
slopes with respect to $b$ at fixed $G$ are 0.040 and $-1.634$.

For each observational error, the 0.4 s lifetime error and each of twelve
independent log rate errors, solve with $J$ to find the shifts in $A,b$. Each
rate is varied coherently across temperatures. Add the squared shifts for each
output. For $10^{11}G$ the three contributions are 0.0928, 0.0058 and 0.0034 in
quadrature. We get $A=0.3584\pm0.0025$ per second and $b=5.969\pm0.075$. These
are local error estimates conditional on the model. They omit possible sample
biases, correlations, additional weak and nuclear physics uncertainties and any
changes in the early inventory of particles.

### Checks on the calculation

- Set the gravitational and cosmic density defaults to `None` before import
  instead of disabling them just after import. At the central test point for
  $w=1$ the four outputs are unchanged. Doubling the temperature used to
  normalize today's scale factor, with its number and entropy densities changed
  consistently, moves the helium fraction by less than 0.000002. This
  temperature does matter when we use it later to count electrons in a cubic
  meter.
- At three nearby fixed input pairs, recalculate the weak thermal corrections
  with two random seeds. The largest differences from the distributed tables are
  below 0.000002 in $Y$ and 0.000023 in the scaled deuterium ratio. Even
  removing those corrections changes $Y$ by less than 0.000018. Recomputing the
  thermal corrections through all three fits changed $10^{11}G$ by less than
  0.001.
- Double the thermal history samples from 1,200 to 2,400 and tighten the nuclear
  relative and absolute tolerances fourfold. The shifts are below 0.000010 in
  $Y$ and 0.000050 in the scaled deuterium ratio.
- At the three `radau` trial points the two solvers agree to within 0.000003 in
  helium and 0.00004 in scaled deuterium after the interpolation change. The
  variant changing all 22 interpolants agrees with the two-table BDF run to
  within 0.00001 in scaled deuterium. At the three points used in `checks` the
  original BDF results differ from the corrected ones by less than 0.000015 in
  scaled deuterium.
- At $w=1$ the predicted abundance including beryllium decay is
  $5.21\times10^{-10}$. On the scale $12+\log_{10}(\mathrm{Li/H})$ that is
  2.717. Compare the measured stellar 2.199. Their difference is a factor of
  $10^{2.717-2.199}=3.30$ in the number ratio. We do not use the dispersion
  among stars as an error on the primordial value.

```python
def fit(run, y=Y, d=D, fixed=None, **kw):
    target = np.array([y, d])
    if fixed is None:
        start = [0.4, 6.0]

        def predict(A, b):
            return run(A, b, **kw)
    else:
        start = [2.0, 7.0]

        def predict(extra, b):
            return run(fixed, b, w=0, extra=extra, **kw)

    def errors(x):
        return (predict(*x)[:2] - target) / sigma

    sol = root(errors, start, options={"eps": 1e-5, "xtol": 2e-5})
    if max(abs(errors(sol.x))) > 0.01:
        raise ValueError(sol.message, sol.x, errors(sol.x))
    a, b = sol.x
    return [a, b, *predict(a, b), *strength(a if fixed is None else fixed)]


def job(task):
    name, mode, params = task
    with tempfile.TemporaryDirectory() as tmp:
        prepare(source, Path(tmp), mode)
        with chdir(tmp):
            run = model(mode, params.pop("seed", 2967))
            if "A" in params:
                result = run(**params)
            else:
                result = fit(run, **params)
            return name, list(result)


def tasks(which):
    if which in ("fresh", "fit"):
        for w in (1, 0, 2):
            yield f"w{w}", which, dict(w=w)
    if which == "alternatives":
        yield "14", "fit", dict(y=fraction(helium[:-1])[0])
        yield "regression", "fit", dict(y=0.2451)
        yield "EMPRESS", "fit", dict(y=0.2402)
        yield "ESPRESSO", "fit", dict(d=2.512)
        yield "beam1", "fit", dict(tau=887.7)
        yield "beam2", "fit", dict(tau=877.2)
        yield "NACRE", "fit", dict(nacre=True)
        yield "extra", "fit", dict(extra=1.0)
        yield "hidden", "fit", dict(fixed=sqrt(0.97 * 0.547870 / phases(1)[0]))
    if which == "checks":
        for w, (a, b) in enumerate(
            [(0.43716692, 4.7596375), (0.35838904, 5.9692614), (0.31500072, 6.5626724)]
        ):
            for mode, seed in (
                ("fit", 0),
                ("original", 0),
                ("drop", 0),
                ("fresh", 2967),
                ("fresh", 4739),
                ("tight", 0),
                ("temperature", 0),
            ):
                yield f"w{w}-{mode}{seed}", mode, dict(A=a, b=b, w=w, seed=seed)
    if which == "radau":
        for tag, a, b, kw in [
            ("equal", 0.35838904, 5.9692614, {}),
            ("NACRE", 0.3582991, 6.0513665, dict(nacre=True)),
            ("extra", 0.333982, 5.93030, dict(extra=1.0)),
        ]:
            for mode in ("radau", "fit", "linear"):
                yield tag + "-" + mode, mode, dict(A=a, b=b, **kw)
    if which == "rates":
        for sign in [-1, 1]:
            for name in ["A", "b", "tau", *rates]:
                kw = dict(A=0.3584, b=5.97, tau=878.3)
                if name in rates:
                    kw.update(rate=name, shift=sign)
                else:
                    kw[name] += sign * dict(A=0.004, b=0.08, tau=0.4)[name]
                yield name + str(sign), "fit", kw


def sensitivity(data):
    def change(name):
        return (np.array(data[name + "1"]) - data[name + "-1"])[:2] / 2

    J = np.column_stack([change("A") / 0.004, change("b") / 0.08])
    inputs = np.column_stack([np.diag(sigma), change("tau"), *map(change, rates)])
    shifts = np.linalg.solve(J, inputs)
    sa, sb = np.linalg.norm(shifts, axis=1)
    A = 0.358389
    t, g = strength(A)
    print("J", J, "errors in A, b, time, strength", sa, sb, t * sa / A, 2 * g * sa / A)
    print(
        "observations, lifetime, rates",
        [2 * g * np.linalg.norm(s) / A for s in np.split(shifts[0], [2, 3])],
    )


source = Path(sys.argv[1]).resolve()
if __name__ == "__main__" and sys.argv[1] != "linx":
    print("inputs", Y, sY, D, sD)
    if "checks" in sys.argv[2].split(","):
        inspect_rates()
    with get_context("spawn").Pool(int(sys.argv[3]), maxtasksperchild=1) as pool:
        for which in sys.argv[2].split(","):
            data = {}
            for name, result in pool.imap_unordered(job, tasks(which)):
                print(which, json.dumps([name, result]), flush=True)
                data[name] = result
            if which == "rates":
                sensitivity(data)
            if not data:
                raise ValueError(which)
```

## A second implementation

[LINX](https://arxiv.org/abs/2408.14538) uses different integration code and
shares inputs with PRyMordial. This is a numerical check with shared physics and
measured abundances. The three reduced networks tested give $10^{11}G$ between
6.600 and 6.604 for $w=1$, between 9.82 and 9.83 for $w=0$ and between 5.09 and
5.11 for $w=2$.

Use the
[LINX source](https://github.com/cgiovanetti/LINX/tree/1e31cbb79e9709a52babeac911983692715e17a9)
with the numerical dependencies from its `pyproject.toml`. We used JAX and
jaxlib 0.12.2 on CPU, Diffrax 0.7.2, Equinox 0.13.8, interpax 0.3.16 and
Optimistix 0.1.0. Use the same extracted script in that environment.

```sh
git clone https://github.com/cgiovanetti/LINX.git "$work/LINX"
git -C "$work/LINX" checkout --detach 1e31cbb79e9709a52babeac911983692715e17a9
python3 "$work/run.py" linx "$work/LINX" key_PRIMAT_2018 key_PRIMAT_2023 key_recommended
```

The LINX check retains its own temperature range, weak rate tables and network
defaults apart from the explicit arguments. Set the reference number ratio to
$10^{-10}$ so `eta_fac` is just $b$. Supply the time and scale factor histories
explicitly to bypass LINX's default conversion from energy density. We use the
thermal tables shipped with this second code. The fresh integration of the
corrections was done in PRyMordial.

```python
def prepare_lin(folder, src):
    shutil.copytree(src / "linx", folder / "linx")
    const = folder / "linx/const.py"
    s, num = re.subn(
        r"^(GN|Mpl|rhocOverh2|Omegabh2|Omegabh2_to_eta0|sigma_Omegabh2|sigma_eta0|eta0)\s*=.+$",
        r"\1 = None",
        const.read_text(),
        flags=re.M,
    )
    assert num == 8
    const.write_text(s.replace("\neta0 = None", "\neta0 = 1e-10"))
    fp = folder / "linx/background.py"
    s = fp.read_text()
    for old, new in [
        ("Delt_Neff_init=0., T_start=", "Delt_Neff_init=0., A=0., w=1., T_start="),
        (
            "args=(lna_init, rho_extra_init, me)",
            "args=(lna_init, rho_extra_init, me, A, w)",
        ),
        (
            "lna_init, rho_extra_init, me = args",
            "lna_init, rho_extra_init, me, A, w = args",
        ),
        (
            "H = thermo.Hubble(rho_EM + rho_nu + rho_extra)",
            "H = A*jnp.sqrt(rho_EM + rho_nu + rho_extra + (w-1)*jnp.pi**2*T_g**4/15)",
        ),
        (
            "t0 = (1.5/T_start * 10.75**(-1./4))**2",
            "t0 = .5/(A*jnp.sqrt(thermo.rho_EM_std(T_start, me=me, LO=self.LO, NLO=self.NLO, QED=self.QED) + 3*thermo.rho_nue_std(T_start) + rho_extra_init + (w-1)*jnp.pi**2*T_start**4/15))",
        ),
    ]:
        assert s.count(old) == 1
        s = s.replace(old, new)
    fp.write_text(s)
    sys.path.insert(0, str(folder))


def compare(net):
    import jax.numpy as jnp
    from linx.background import BackgroundModel
    from linx.abundances import AbundanceModel
    from linx.nuclear import NuclearRates
    from linx import const

    history = BackgroundModel(n_out=2400)
    network = AbundanceModel(
        NuclearRates(nuclear_net=net), rtol=1e-7, sampling_nTOp=150
    )

    def estimate(A, b, w):
        t, a, r, n, x, p, neff = history(
            A=jnp.asarray(float(A)), w=jnp.asarray(float(w))
        )
        y = network(
            r,
            n,
            x,
            p,
            t_vec=t,
            a_vec=a,
            eta_fac=jnp.asarray(float(b)),
            tau_n_fac=jnp.asarray(878.3 / const.tau_n),
        )
        out = np.array(
            [4 * y[5], y[2] / y[1] * 1e5, (y[6] + y[7]) / y[1] * 1e10, neff[-1]], float
        )
        assert np.all(out > 0)
        return out

    print(net, "check", estimate(0.358386, 5.96921, 1))
    for w in [1, 0, 2]:

        def solve(x):
            return (estimate(*x, w)[:2] - [Y, D]) / sigma

        result = root(solve, [0.4, 6], options={"eps": 1e-5, "xtol": 2e-5})
        assert max(abs(solve(result.x))) < 0.01
        A, b = result.x
        g = strength(A)[1]
        print(net, w, A, b, g, estimate(A, b, w))


if __name__ == "__main__" and sys.argv[1] == "linx":
    with tempfile.TemporaryDirectory() as tmp:
        prepare_lin(Path(tmp), Path(sys.argv[2]).resolve())
        for net in sys.argv[3:]:
            compare(net)
    sys.exit()
```
