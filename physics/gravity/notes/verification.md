# Checking the gravity research notes

[Research notes](experimental_benchmarks.md) ·
[Full bibliographic entries](references.bib)

## Where to find the measurements

These are the five papers checked in full text for the December 20, 2026
discussion. The locations below refer to the authors' LaTeX sources. The links
in the research notes also point to the papers and to the institutional accounts
of the experiments.

| Paper                                               | What we checked                                                                                                                                | Location in the source                                                                                      |
| --------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| [Lee et al.](https://arxiv.org/abs/2002.11761v1)    | Torsion balance geometry, separation range and fit of inverse-square gravity                                                                   | [Source](https://arxiv.org/src/2002.11761v1), `FB_ISL_pdf.tex`, lines 30–32, 70 and 149                     |
| [MICROSCOPE](https://arxiv.org/abs/2209.15487)      | The titanium–platinum comparison gave a fractional acceleration difference of $(-1.5\pm2.3\text{ (stat.)}\pm1.5\text{ (syst.)})\times10^{-15}$ | [Source](https://arxiv.org/src/2209.15487), `micPRL21.tex`, lines 253 and 452–456                           |
| [Rosi et al.](https://arxiv.org/abs/1501.01500v1)   | Three clouds, source masses, measured spacing, two gradients and their difference per unit spacing                                             | [Source](https://arxiv.org/src/1501.01500v1), `MAGIA_curvature_arXiv.tex`, lines 107, 139 and 167           |
| [Will](https://arxiv.org/abs/1403.7377v1)           | Light deflection, Shapiro delay, Cassini, frame dragging and the residual advance of Mercury's perihelion                                      | [Source](https://arxiv.org/src/1403.7377v1), `article.tex`, lines 83–84, 3099–3105, 3254–3266 and 3406–3411 |
| [Kramer et al.](https://arxiv.org/abs/2112.06795v2) | Timing baseline, corrections to the period derivative and fractional precision of the damping measurement                                      | [Source](https://arxiv.org/src/2112.06795v2), `strong_field_tests_0737.tex`, lines 398 and 1088–1143        |

The lookups used INSPIRE-HEP, Crossref, DataCite and arXiv for all five papers.
PubMed also returned metadata for the first four. Scholar returned no records.
Paperclip supplied abstracts and complete numbered text for the first four. Its
copy of the Kramer text was one line short. Springer returned HTML for the Will
PDF. The arXiv sources covered both gaps. Titles and bylines were checked
against title pages. The bibliography preserves the composite entries from those
lookups.

## Numerical checks

Run this block with Python 3 using the standard library. The atom-cloud
calculation checks the reported curvature first. It then converts the gradients
into a difference in acceleration relative to the midpoint. The other
calculations compare the rule of
[Gravity from Similarity](../../gravity_from_similarity.md) with the distance
and orbital scaling targets.

```python
from fractions import Fraction
from math import acos, degrees, isclose, sqrt

d = 0.3098  # meters
g1, g2 = -4.112e-6, 0.223e-6  # inverse seconds squared
curvature = (g2 - g1) / d
assert isclose(curvature, 1.399e-5, abs_tol=0.003e-5)
print("Curvature in 1/(m s²)", curvature)
print("Midpoint acceleration difference in m/s²", abs(g2 - g1) * d / 2)


def next_position(previous, current, companion, k=0):
    pull = Fraction(companion - current, 2 ** (2 + k))
    return 2 * current - previous + pull


# Release from rest at the origin. Double the gap to the companion.
assert next_position(0, 0, 2) == 2 * next_position(0, 0, 1)
assert Fraction(1, 2**2) / Fraction(1, 1**2) == Fraction(1, 4)

# Project the orbit onto the present radius. Previous and next
# projections are equal by reflection, so each is half their sum.
for radius in (1, 2, 10):
    projection_sum = next_position(0, radius, -radius)
    cosine = projection_sum / (2 * radius)
    assert cosine == Fraction(3, 4)
    print("Turn in degrees", radius, degrees(acos(cosine)))

for ratio in (1, 2, 4, 9, 100):
    print("Relative radius and Kepler period", ratio, sqrt(ratio**3))
```

The inferred midpoint acceleration difference is
$6.714915\times10^{-7}\ \mathrm{m/s^2}$ before rounding. The turn in the paper's
orbit is about $41.41^\circ$ at every radius tested. These checks concern the
arithmetic. The physical interpretation depends on the assumptions in the
[notes](experimental_benchmarks.md).
