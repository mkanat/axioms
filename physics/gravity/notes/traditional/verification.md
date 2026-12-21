# Checking the gravity research notes

> **[Traditional physics and experiments](README.md)** · These are sources, data
> locations and checks of physical calculations.

[Research notes](experimental_benchmarks.md) ·
[Full bibliographic entries](../references.bib)

## Where to find the measurements

These are the five papers checked in full text for the initial December 20, 2026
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

## Predictions without a calibration

The [later calculations](strength/gravity_without_calibration.md) use a sixth
paper and additional measurements in three of the original papers.

| Paper                                                            | Measurements                                                                                                                  | Location                                                                                                                                                      |
| ---------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Rosi et al. (2014)](https://arxiv.org/pdf/1412.7954#page=4)     | Two-cloud separation, pulse timing, cylinder dimensions, both positions, total phase and fraction attributed to the cylinders | Pages 4–5 and 8. The arXiv source is PostScript. We checked the numbered text against the paper.                                                              |
| [Rosi et al. (2015)](https://arxiv.org/pdf/1501.01500#page=2)    | Three-cloud spacing, pulse timing, cylinder layout and total phase                                                            | Figure 1 and [source](https://arxiv.org/src/1501.01500v1), `MAGIA_curvature_arXiv.tex`, lines 135, 139, 167 and 174. The schematic heights are our estimates. |
| [Will (2014)](https://arxiv.org/pdf/1403.7377#page=67)           | Hulse–Taylor and J1738+0333 periods, eccentricities and period derivatives                                                    | Tables 7 and 8 and [source](https://arxiv.org/src/1403.7377v1), `article.tex`, lines 4984–5003, 5165–5168 and 5334–5355                                       |
| [Kramer et al. (2021)](https://arxiv.org/pdf/2112.06795#page=20) | Timing eccentricity, orbital period, advance of periastron, fitted and intrinsic period change                                | Table IV and [source](https://arxiv.org/src/2112.06795v2), `strong_field_tests_0737.tex`, lines 639–667, 990–997, 1025 and 1121                               |

For the 2014 atom experiment, INSPIRE-HEP, Crossref, DataCite, arXiv and PubMed
returned metadata. Scholar returned no record. Paperclip supplied the abstract
and numbered text. The paper's title and five names agree with the
[bibliography](../references.bib). No character repair was needed. The cited
reports provided the measurements used in the comparisons. A search for exact
2015 platform heights did not establish them independently.

Run the
[atom calculation](laboratory/atom_experiments.md#reproducing-the-estimate) with
Python 3 and NumPy. The
[four-distance test](../rules/four_distances.md#checking-the-algebra),
[orbit calculations](early_rules/orbital_checks.md),
[equal-share checks](../rules/equal_shares.md#checking-the-fractions) and
[two preparation histories](../rules/refining_a_step.md#checking-the-two-preparations)
use Python 3 alone for their numerical examples. The four-distance test also has
a Lean proof for every starting separation. The
[finite-decision argument](../axioms/finite_decisions.md#what-lean-checks)
includes a Lean proof of the mathematical implication and describes which
premises are justified in prose.

## Experiments that distinguish the Rules

The [comparison of the eight proposals](early_rules/existing_experiments.md)
uses five more reports. The [bibliography](../references.bib) includes their
full entries. The conference abstract and the preprint have different evidential
status from the journal articles.

| Source                                                                      | What to check                                                                                                                                                                                              |
| --------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Westphal et al. (2021)](https://arxiv.org/pdf/2009.09546#page=2)           | Source motion and the 12.7 and 25.4 mHz peaks. In the [source](https://arxiv.org/src/2009.09546), see `1_experiment.tex` lines 28 and 32 and `Supplementary.tex` lines 222–224 for harmonics of the drive. |
| [Brack et al. (2023)](https://arxiv.org/pdf/2301.01644#page=5)              | Two bars and a bending beam. Figure 4 and [source](https://arxiv.org/src/2301.01644) `ArXiv.tex` lines 96, 165 and 208–209 give the design, amplitudes, phases and possible mechanical interference.       |
| [Dual et al. (2026)](https://meetings-archive.aps.org/smt/2026/vir-h02/2/)  | The final sentence of the March 18 APS abstract gives the two shields, amplitude and phase comparison. The earlier paper covers the apparatus.                                                             |
| [An et al. (2026)](https://www.nature.com/articles/s41467-026-78187-4)      | The paragraph on changing the rotation period from 600 to 3600 seconds gives both torques and statistical errors. Compare Table 1 and Supplementary Figure 4.                                              |
| [Herbst et al. (2026), preprint](https://arxiv.org/pdf/2611.08619v1#page=5) | Figure 4c and [source](https://arxiv.org/src/2611.08619v1) `name.tex` lines 141–152, 172, 255, 265, 273–284, 723, 807 and 821–824 give the geometry, sign convention, alignment and scan.                  |

For [Lee et al., Figure 5](https://arxiv.org/pdf/2002.11761#page=4), see
`FB_ISL_pdf.tex` lines 124 and 144 for the three torque harmonics and the
magnetic correction. The atom and orbit inputs are listed above. The
[gold-sphere calculation](laboratory/gold_spheres.md#reproducing-the-comparison)
checks the plotted coordinates against the supplied vector drawing. The scatter,
signed trend and conditional gap limits are our calculations.

### Source checks for this comparison

We began with the atom, torsion and timing papers above. We then searched for
moving gold spheres, laboratory shielding, rotating masses, tests at different
speeds and scans of the distance between small spheres. The APS meeting archive
supplied the shielding result. We found the meeting report and the earlier
apparatus paper, with no full study of the shielding runs in the results
checked. Westphal's publisher offers data on request. We used the public figure
from Herbst for the distance scan.

We checked the four new paper titles and bylines against the papers and the
shielding abstract against the APS program. For Westphal the indexes returning
records were INSPIRE-HEP, Crossref, DataCite, arXiv and PubMed. For Brack and
Herbst they were INSPIRE-HEP, DataCite and arXiv. A separate Crossref lookup by
journal DOI also resolved Brack. For An they were Crossref and PubMed. Scholar
supplied no usable records. Paperclip provided text for all four papers. We also
checked the arXiv sources for the first three and the publisher PDF for An. No
further retrieval was needed.

The Westphal entry uses the journal spelling. The Brack entry follows the
journal's author order with family names checked against the preprint. The
published PDF supplied An's article number 11425. The entries preserve the names
Jürg Dual and Mika A. Sillanpää.

## The turn and shrinkage of an orbit

The [orbital test](early_orbits/orbit_and_shape.md) uses two additional sources.
The [bibliography](../references.bib) contains the full entries.

- [Kramer et al. (2006)](https://arxiv.org/pdf/astro-ph/0609417#page=21) report
  the ratio of the projected axes. See
  [their source](https://arxiv.org/src/astro-ph/0609417), `ksm+06.tex`, lines
  354–364, 901–902 and 919. We used the ratio without using the masses derived
  from the timing model.
- [Maia et al. (2017)](https://arxiv.org/pdf/1705.07934#page=3) give the leading
  Burke–Thorne reaction. See [their source](https://arxiv.org/src/1705.07934),
  `SOpaper.tex`, lines 160–170 for a single body and 510–514 for relative
  motion.

For the leading advance, projected orbit, inclination and two reductions of the
period change, see the [2021 Kramer source](https://arxiv.org/src/2112.06795v2)
above at lines 685, 990–1008 and 1117–1143. For the emitted power, eccentricity
dependence and Hulse–Taylor check, see the
[Will source](https://arxiv.org/src/1403.7377v1) at lines 4604–4633, 4980–5003
and 5160–5168. The [ruler test](strength/ruler_limit.md) uses the
[Herbst preprint](https://arxiv.org/src/2611.08619v1), lines 142, 172, 823–824
and the fifteen plotted points checked above.

### Verification of the two additional papers

We checked the existing timing papers first, then the earlier Double Pulsar
measurement and the leading reaction formula. Both new lookups used INSPIRE-HEP,
Scholar, Crossref, DataCite and arXiv. INSPIRE-HEP, DataCite and arXiv returned
both records. Scholar gave no usable record. PubMed also returned Kramer.
Crossref returned Maia and resolved Kramer in a separate lookup by journal DOI.
Paperclip gave both abstracts and numbered texts. We checked the arXiv LaTeX for
both papers. The PDFs came from arXiv for Kramer and the UNESP repository for
Maia. The source files covered the cited claims, so no further retrieval was
needed.

We proofread both entries against the title pages. The journal record supplied
all fifteen names for Kramer. The byline resolves one index's “Krämer” to
“Kramer”. We retained the accent in Natália Maia and protected the series number
in the title.

From the repository root the [first check](../checks/orbit_and_shape.py)
compares the orbital work and outgoing power by numerical integration. It also
computes the rate predictions and gold-sphere limit. The
[second check](../checks/rounded_orbit.py) follows the proposed steps over one
orbit for each of four artificial pairs.

```sh
python3 physics/gravity/notes/checks/orbit_and_shape.py
python3 physics/gravity/notes/checks/rounded_orbit.py 64 640 6400 64000
```

To check the
[work derivative and the three releases](../checks/SidewaysStep.lean) in the
space paper's Lean environment, run

```sh
cd space/lean/ReasonSpace
lake env lean ../../../physics/gravity/notes/checks/SidewaysStep.lean
```

## Timing the two doublings

The [test](early_orbits/two_doublings.md),
[calculation](early_orbits/chirp_calculation.md) and
[amplitude comparison](early_orbits/signal_strength.md) use the
[GWOSC data release for GW170817](https://gwosc.org/events/GW170817/). We used
the two cleaned 4096 Hz files in
[LIGO P1700349](https://dcc.ligo.org/LIGO-P1700349/public) and checked their
published MD5 checksums. The [analysis code](checks/GW170817.md) pins the same
files by SHA-256. It includes the fitted phase, numerical orbit, noise tests,
separate frequency windows and a search using the proposed phase directly. The
[calculation](early_orbits/chirp_calculation.md#reproducing-the-calculation)
links both files. The graph in the first note shows the integrated time from 25
Hz to each frequency minus the corresponding time for constant $K$ with the same
first interval.

The [follow-up](early_orbits/four_doublings.md) uses the same files. The
[later fit](checks/GW170817.md#two-more-doublings) uses a separate 16-second
record with two-second tapers. For each earlier 128-second noise block it uses
the first 16 seconds. The
[projection comparison](early_orbits/projection_test.md) also has a
[standalone interval calculation](../checks/projection_bounds.py) using only the
Python standard library. From the repository root, run

```sh
python3 physics/gravity/notes/checks/projection_bounds.py
```

We checked [Abbott et al. (2019)](https://arxiv.org/pdf/1811.00364#page=2) to
see what the published phase tests could tell us. See
[the source](https://arxiv.org/src/1811.00364) in `main_PRL_Resub2.tex`, lines
114–136 and 190. Those tests change one coefficient at a time. The paper
explains why testing a specific theory requires following its effects through
the waveform. The times and scores in these notes are our own estimates from the
recordings.

The [Lean check](../checks/FrequencySweep.lean) verifies the derivative of
$Z/y$, the balance equation rearrangement, the cancellation of the linear term,
the inequality between two frequencies under the stated tangent conditions and
its extension to positive weighted finite sums. It does not verify an
instrumental measurement or the physical hypotheses. Run from the repository
root with

```sh
cd space/lean/ReasonSpace
lake env lean ../../../physics/gravity/notes/checks/FrequencySweep.lean
```

## The second recording

For the [second event](early_orbits/second_recording.md) we used Livingston's
4096-second, 4096 Hz file from the
[GW190425 release](https://doi.org/10.7935/qf3a-3z67). The
[code and results](checks/GW190425.md) give the direct download link, check the
file by SHA-256 and run the same searches with data and noise estimates from
that file alone. We kept the two bands from GW170817. We chose the
one-tenth-second window for describing the recovery trials after seeing the
passage times. We report all trials.

The data for both tests come from the
[Gravitational Wave Open Science Center](https://gwosc.org/acknowledgement/), a
service of the LIGO Scientific Collaboration, the Virgo Collaboration and the
KAGRA Collaboration. We consulted the following three papers.

| Paper                                                                       | What we checked                                                                                   | Location                                                                               |
| --------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| [R. Abbott et al., first and second runs](https://arxiv.org/abs/1912.11716) | Availability of cleaned GW170817 data and sampling rates                                          | [Source](https://arxiv.org/src/1912.11716), `paper.tex`, lines 1964–1965 and 1990–1991 |
| [R. Abbott et al., third run](https://arxiv.org/abs/2302.03676)             | Strain files and data quality information                                                         | [Source](https://arxiv.org/src/2302.03676), `data.tex`, lines 6–11 and 79–81           |
| [B. P. Abbott et al., GW190425](https://arxiv.org/pdf/2001.01761#page=7)    | Detector coverage, disturbance about a minute before coalescence and treatment of the disturbance | Sections 2 and 4, PDF pages 7–8, numbered text lines 51, 53, 71 and 134                |

For each paper we checked INSPIRE-HEP, Scholar, Crossref, DataCite and arXiv in
that order. Scholar gave no usable record. Crossref needed a second lookup by
DOI for the first paper. The other indexes returned all three. Paperclip
supplied abstracts and numbered texts. We checked the first two papers against
the arXiv LaTeX and the PDFs from OpenAlex and
[KU Leuven](https://lirias.kuleuven.be/retrieve/827bfeec-01d8-412b-b581-67916f7868e0).
The GW190425 arXiv submission contained only a PDF. Its text and title page were
sufficient for the checks.

The [bibliography](../references.bib) follows the printed titles and first
authors, with abbreviated collaboration bylines. We did not verify every member.
The first paper prints R. Abbott. The third-run paper was published on July 28,
2023 in the August issue.

## Comparing earlier turns

The [proposal](early_orbits/round_trip.md) uses a known coefficient as a clue.
We checked
[Blanchet, Damour and Iyer (1995)](https://arxiv.org/pdf/gr-qc/9501029#page=29)
in their [LaTeX](https://arxiv.org/src/gr-qc/9501029), file `9501029.tex`, lines
1843–1860 and 2027–2048. Equations (4.14) and (4.15) give the history integral
and the $4\pi$ contribution to the radiated power.
[Equation (4.26)](https://arxiv.org/pdf/gr-qc/9501029#page=31) gives the
opposite sign in the time per unit of their frequency variable. The
[squared differences and round trips](early_orbits/return_calculation.md) are
our proposed construction.

For this paper INSPIRE-HEP, Scholar, Crossref, DataCite, arXiv and PubMed were
queried in that order. Only Scholar gave no usable entry. Paperclip provided the
abstract and numbered text. The arXiv source and PDF were sufficient for the
equations. We checked the spelling of waveform, the hyphens in
second-post-Newtonian and all three authors against the title page and
[journal entry](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.51.5360).
The [full entry](../references.bib) uses the page range from
[PubMed](https://pubmed.ncbi.nlm.nih.gov/10018299/).

The [return check](../checks/round_trip.py) tests a finite sum against the
analytic limit with a bound on the omitted terms. It checks the slope estimates
and repeats the timing calculation at two integration resolutions. From the
repository root run

```sh
python3 physics/gravity/notes/checks/round_trip.py
```

The [middle comparison](checks/GW170817.md#a-separate-search-from-50-to-200-hz)
uses 32 seconds from the same GW170817 data. The
[check of the outer bands](checks/returns.md) uses the files listed above and
includes the fits to GW190425. All the fits and numerical comparisons in these
notes are our own.

## Individual ion comparisons

The [count estimate](strength/counting_ions.md) uses the following measurements.

| Paper                                                              | What we checked                                                                                          | Source                                                                                                              |
| ------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| [Schüssler et al. (2020)](https://arxiv.org/pdf/2005.04892#page=3) | Rhenium ratio and comparison of uncertainties                                                            | [Source](https://arxiv.org/src/2005.04892), `main.tex`, lines 232–246                                               |
| [Kromer et al. (2023)](https://arxiv.org/pdf/2310.19365#page=3)    | Ratio direction, comparison of individual ions, repeated blocks, magnetic drift, average and systematics | [Source](https://arxiv.org/src/2310.19365), `main.tex`, lines 145–150, 154–159 and 168–172, and `Fig1.pdf`, panel c |

The [Python check](../checks/lead_ions.py) reads the two sets of vertical
strokes in the original vector figure. The grid lines for 0, 1, 2 and 3 times
$10^{-10}$ are at vertical coordinates 244.762, 220.230, 195.699 and 171.168 in
absolute PDF units. Weighting by inverse squared half-height gives
$1.60754\times10^{-10}$, close to the authors' statistical mean
$1.609\times10^{-10}$. The argument uses the individual bars. We do not treat
them as 181 independent ion pairs. To reproduce the count limit, run

```sh
python3 physics/gravity/notes/checks/lead_ions.py
```

Append the path to `Fig1.pdf` from the lead source to check the bars as well.
The conversions use the
[NIST lead table](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=Pb),
the
[SI definition of the mole](https://www.bipm.org/en/measurement-units/si-defining-constants)
and the
[earlier gold measurement](strength/ruler_limit.md#how-much-did-the-sphere-pull).

### How we checked the three new references

After the earlier orbital sources and the data release, we checked Abbott,
Schüssler and Kromer. For each, the metadata lookup tried INSPIRE-HEP, Scholar,
Crossref, DataCite, arXiv and PubMed in that order. INSPIRE-HEP returned Abbott
only. Scholar returned no usable entry. Crossref returned Abbott and Schüssler,
and a second query by journal DOI returned Kromer. DataCite, arXiv and PubMed
returned all three. Paperclip supplied the abstracts and numbered texts. We
checked the arXiv LaTeX for each. The publisher PDF request for Abbott returned
HTML, so we used the
[University of Western Australia copy](https://api.research-repository.uwa.edu.au/ws/files/105412333/Tests_of_General_Relativity.pdf).
The other PDFs came from arXiv for Schüssler and the publisher for Kromer. The
sources contained the relevant passages and figure, so we stopped there.

The [full entries](../references.bib) follow the title pages. Abbott uses the
published abbreviated byline and the two collaboration names. We did not check
each collaboration member. For Schüssler we retained the authors' hyphen in
Penning-trap, Yu. N. Novikov, Ch. Schweiger, Braß and Crespo López-Urrutia. For
Kromer we used the journal DOI in place of the preprint DOI and restored the
periods in Christoph H. Keitel and Yuri N. Novikov. We verified Zoltán Harman
against the paper.

## Looking for a return

[The count test](strength/counting_ions.md#could-a-count-tell-us-how-long-a-tick-lasts)
· [Python](../checks/helium.py) · [Lean](../checks/Repeat.lean)

[Wunderl et al.](https://arxiv.org/abs/2606.16722) report the frequency, setup,
magnetic field of the sample, fit and access conditions in
[the preprint source](https://arxiv.org/src/2606.16722v1), `main.tex` lines
210–217, 251–253, 356–368, 411–418 and 465–469. Use
[Figure 8a](https://arxiv.org/pdf/2606.16722v1#page=15), file
`figures/spin_precession_three_panel_collage.pdf`. With Python 3.12 or newer,
pass that file as the argument to `physics/gravity/notes/checks/helium.py`.

Suppose the observed precession is a sum of harmonics of one frequency, with
constant coefficients apart from one exponential envelope in each segment.
Include only lines for which the apparatus reads the ordinary physical
frequencies, without aliasing or frequency mixing. Any whole number of periods
later, the signal $F$ obeys $F(t+D)=sF(t)+a+bt+ct^2$, where $s>0$. The
polynomial absorbs both values of the drifting baseline. The third difference

$$
L(t)=F(t+3d)-3F(t+2d)+3F(t+d)-F(t)
$$

must then obey $L(t+D)=s L(t)$. We use a different $t,d$ for each interval of
candidate delays. The signs below are bounds on the drawing in picotesla,
rounded outward. Each comparison stays within one holding field.

| Segment | $t$ in s | $d$ in s | $D$ in s | Lower bound on $L(t)$ | Upper bound on $L(t+D)$ |
| ------: | -------: | -------: | -------: | --------------------: | ----------------------: |
|       3 |     1335 |       80 |  130–180 |                 29.42 |                   −9.58 |
|       3 |     1332 |       65 |  180–200 |                 14.19 |                   −7.27 |
|       2 |      960 |       47 |  200–214 |                  8.58 |                   −9.13 |
|       2 |      951 |       45 |  214–233 |                 42.64 |                  −12.24 |
|       2 |      940 |       38 |  233–260 |                 31.56 |                   −8.72 |

The program checks the PDF hash, reads 6,864 vertices and bounds every edge
touching each time window by both endpoints. Split the delay into **closed
intervals** one second wide and add 0.75 s on either side of every window. Use
the graph ticks at 800 and 1,800 seconds and at $-20$ and $+20$ picotesla. The
comparisons use integer arithmetic throughout. An additional vertical error of
0.8 picotesla per reading changes a third difference by at most 6.4 picotesla.
That preserves both signs in every row.
[The illustration](../figures/helium.svg) uses just the second row with delay
193 s. It rounds the centers of the corresponding reading ranges to tenths
before taking differences.

These allowances test sensitivity of the argument to the drawing. They do not
bound unmodeled changes of the field or errors in the authors' preprocessing. In
particular, the vertices in the PDF are unevenly spaced. Fitting the authors'
exponentially decaying sine plus quadratic directly to the vertices in segment 3
with equal weights gives about 3.67 mHz. The printed fit is 3.577 mHz. We can't
reproduce its quoted precision this way. We used the sign comparison instead. A
large self-field is possible for some cell geometries. A changing one can
invalidate the recurrence model.

A separate [experiment on two ions](https://doi.org/10.1038/nature13403) could
appear to give a similar bound. In
[the preprint](https://arxiv.org/src/1312.4881v1), `manuscript.tex` lines 108,
114, 130, 136 and 448–450, the two levels differ by $4\hbar\xi$. The 15-second
contrast estimate $\xi/(2\pi)=0.9(1)$ mHz therefore corresponds to **3.6(4)
mHz** for the splitting in cycles per second. The time fit gives 4.4(8) mHz with
shared data. These estimates use the spin Hamiltonian, the contrast calibration,
repeated flips and a choice of branch of a sine. They don't by themselves
demonstrate a long free repetition.

We checked arXiv, INSPIRE and DataCite, and for Kotler et al. also Crossref and
PubMed. Scholar returned no records. We restored the Wunderl byline from lines
31–37 and used Kotler's journal title.

## Falling probes, light and source strength

[Comparison Rule](field/ten_velocities.md) ·
[Absolute strength](strength/source_strength.md) ·
[Laboratory and Solar System](stars/solar_and_laboratory.md) ·
[Double Pulsar](stars/pulse_and_light.md) · [BibTeX](../references.bib)

| Source                                                                               | Where to check                                                                                                                                                                                      |
| ------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Baez and Bunn](https://arxiv.org/abs/gr-qc/0103044)                                 | `einstein_arxiv_6.tex`, lines 217–247 and 259–267. The small volume and the requirement of all velocities. Their units set $8\pi G=1$.                                                              |
| [Pretorius](https://arxiv.org/abs/gr-qc/0407110)                                     | `paper1.tex`, lines 156–231. Curvature convention, the harmonic reduction and conditions on its principal part.                                                                                     |
| [Hamilton and Lisle](https://arxiv.org/abs/gr-qc/0411060)                            | `river.tex`, lines 233–250. Spherical metric and infall velocity. We integrated the vacuum equation in that branch.                                                                                 |
| [Bothwell et al.](https://arxiv.org/pdf/2109.12238#page=6)                           | Frequency gradient after systematics on p. 6, following Eq. 1. The uncorrected statistical result has a smaller uncertainty.                                                                        |
| [Everitt et al.](https://arxiv.org/abs/1105.3456)                                    | `pdf_GPB_PRL_rev_subm.tex`, lines 34–38 and 222–225. Drift predictions and measurements for Gravity Probe B.                                                                                        |
| [Mohr et al.](https://arxiv.org/abs/2409.03787)                                      | `submission.tex`, lines 5790–5795, 6030–6047 and 6304. BIPM-14 and LENS-14 inputs, adjustment and conventional Planck time.                                                                         |
| [Schlamminger et al.](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=961075) | Final journal PDF, printed pp. 1 and 27–28. Use the published value in the abstract and results, not the different number in the NIST catalog summary.                                              |
| [Lamine et al.](https://www.aanda.org/articles/aa/pdf/2025/05/aa51602-24.pdf#page=8) | Journal results, Table 1 and conclusion. `main.tex`, lines 210 and 231, agree with the journal. The preprint conclusion at line 325 gave a different number.                                        |
| [Alvey et al.](https://arxiv.org/abs/1910.10730)                                     | `main.tex`, lines 205–209. Primordial abundances alone give $G_{\mathrm{BBN}}/G_0=0.98\pm0.06$ at 95.4% confidence. Unity is allowed. This is a fit with the paper's reaction and expansion models. |

The [calculation](../checks/field_tests.py) uses only the Python standard
library. The notes link the individual NIST isotope tables, the SI definitions,
JPL elements, year convention and measured periods. The alloy proportions are
from `micPRL21.tex` line 298. For radio propagation and Mercury see Will's
`article.tex`, lines 3134–3152, 3254–3266, 3402–3418 and 3466–3477. For the
pulsar check use `ksm+06.tex` line 919 and `strong_field_tests_0737.tex` lines
678–699, 758–767, 806–835, 990–1009, 1053–1072, 1121–1172 and 1583–1596. The
earlier rows in this record link their full texts. These calculations do not
include the fit covariance matrices.

### Source and name checks

The arXiv lookups ran through INSPIRE-HEP, Scholar, Crossref, DataCite and
arXiv. All except Scholar returned records. PubMed also returned Bothwell and
Everitt. The DOI search for Schlamminger ran through the first four, with
Crossref alone supplying the record. Scholar gave no usable result. The
automatic lookup did not verify a PDF among the four locations it found for
Schlamminger. The NIST copy carries the matching DOI and all nine names. We
checked the text layer against the printed journal pages.

Paperclip provided abstracts and complete numbered text for Bothwell, Everitt,
Hamilton, Mohr, Lamine and Alvey. The Pretorius extraction was one line short.
Baez and Bunn's abstract came from arXiv. We read the arXiv sources except for
the PDF-only Bothwell submission, for which we checked the numbered text against
the PDF. The first PDF endpoints for Lamine and Alvey respectively returned a
403 and HTML. The arXiv copies worked and the A&A journal copy was accessible
separately. We stopped at these checked copies. No further repositories or
mirrors were needed.

The [composite entries](../references.bib) were proofread against bylines and
titles. We retained **Aeppli** from Bothwell's PDF over “Aepli” in the extracted
text and used the [Nature title](https://doi.org/10.1038/s41586-021-04349-7).
[PubMed](https://pubmed.ncbi.nlm.nih.gov/21702590/) confirms V. G. Solomonik and
P. W. Worden Jr. where the preprint uses shorter names. We fixed the encoded
ampersand in the A&A journal name, removed a footnote star from the CODATA title
and protected capitalization including Einstein and Gravity Probe B.

## Cylinder positions and three mergers

[Heights from the figures](laboratory/reading_the_cylinders.md) ·
[Deforming stars](waves/deforming_stars.md) ·
[Black holes and signal speeds](waves/merger_and_speed.md) ·
[BibTeX](../references.bib)

The cylinder calculation uses the plotted profiles in the original Rosi
submissions above. The
[method and coordinates](laboratory/reading_the_cylinders.md) specify which
parts were read, which were excluded and how the numerical positions in 2014
provide a control. These are model curves. There are no independently measured
platform positions for the 2015 run in this calculation.

| Source                                                                           | Where to check                                                                                                                |
| -------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| [Buonanno et al.](https://arxiv.org/abs/0907.0700)                               | `BIOPS-09.tex`, lines 823–847. TaylorF2 through the seventh power of the velocity variable.                                   |
| [Wade et al.](https://arxiv.org/abs/1402.5156)                                   | `Tidal_Paper.tex`, lines 89–117. The tidal parameters and phase. We used the two terms multiplying the symmetric combination. |
| [Joint gamma-ray and gravitational-wave study](https://arxiv.org/abs/1710.05834) | Section 4.1, Eq. 1, numbered text lines 55–57. Distance, observed lag and allowed emission lag.                               |
| [Mroué et al.](https://arxiv.org/abs/1304.6077)                                  | `paper.tex`, lines 53–73 and 111–118. Original numerical catalog.                                                             |
| [Boyle et al.](https://arxiv.org/abs/1904.04831)                                 | `paper.tex`, lines 1167–1169 and 1230–1250. Complex mode convention, extrapolation and center-of-mass correction.             |
| [Discovery of GW150914](https://arxiv.org/abs/1602.03837)                        | Figure 1 caption, numbered text line 19. Hanford–Livingston arrival difference.                                               |

The [neutron-star check](checks/tides.md) includes an optional comparison of the
phase with LALSuite. The [black-hole check](checks/merger.md) links the strain
data and [SXS:BBH:0001](https://doi.org/10.5281/zenodo.3312723), level 5. The
simulation metadata give a reference mass ratio of 0.99999999, reference
eccentricity 0.0002569 and 28.119 orbits. The fits, splits and trials in the
other detector records are our calculations. The discovery papers do not give
these results.

### Checking the six entries

INSPIRE-HEP, Scholar, Crossref, DataCite and arXiv were consulted in that order.
All except Scholar returned records. PubMed also returned Mroué and the
discovery paper. Paperclip supplied abstracts and numbered text for all six, one
line short for Buonanno. We used the arXiv LaTeX sources for both phase papers
and both catalog papers. For the two PDF-only LIGO submissions we checked the
extracted text against the papers. This supplied the needed passages and we
stopped there.

We proofread the [entries](../references.bib) against the titles and bylines,
including the capital in Bayesian and the names Mroué, Anıl Zenginoğlu and
Hannes R. Rüter. For Boyle we supplied punctuation in initials and used the
spelling Béla Szilágyi from Mroué. We identified the two large collaboration
papers by first author and collaborations. We haven't verified every member of
the collaborations individually.

## Galaxy profiles, expansion and stellar distances

[Disks and clusters](galaxies/galaxies.md) · [Expansion](cosmology/expansion.md)
· [Distance comparison](cosmology/two_distances.md) ·
[Ruler bound](cosmology/distance_bound.md) · [Full entries](../references.bib)

| Source                                                                                                    | Location and use                                                                                                                                                                                         |
| --------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Lelli, McGaugh and Schombert](https://arxiv.org/abs/1606.09251)                                          | `SPARC.tex`, lines 183, 193–201, 316 and 322. Sample cuts, signed squared speeds, molecular gas, UGCA 442 and scaling with distance.                                                                     |
| [Côté, Carignan and Freeman](https://iopscience.iop.org/article/10.1086/316883/fulltext/990477.text.html) | Journal HTML, discussion of the corrections and errors for Figure 2 and the appendix on UGCA 442. Original observation listed as Co00 in SPARC.                                                          |
| [Clowe et al.](https://arxiv.org/abs/astro-ph/0608407)                                                    | `1e0657.emapj.tex`, lines 45, 246–257, 279–289 and 322–337. Positions, aperture masses and different subtractions in convergence.                                                                        |
| [Sutherland](https://arxiv.org/abs/1105.3838)                                                             | `accel_arxiv_v2.tex`, lines 475 and 511–516. Distance inequality with curvature.                                                                                                                         |
| [Herold, Addison and Riess](https://arxiv.org/abs/2610.40785)                                             | `main.tex`, lines 136–141, 261–277, 329, 362 and 376–383. Preprint comparison, covariance and choice among three earlier redshifts.                                                                      |
| [Ellis et al.](https://arxiv.org/abs/1008.1196)                                                           | `1008.1196.tex`, lines 308–380 and 396–401. Integrating the trace-free equation with independent conservation.                                                                                           |
| [DESI](https://arxiv.org/abs/2503.14738)                                                                  | `main.tex`, lines 575–589, 799, 1119 and 1128. Combined tracers, matter fraction, comparison with evolving pressure and data release.                                                                    |
| [Planck](https://arxiv.org/abs/1807.06209)                                                                | `ms.tex`, lines 1242 and 2299–2322. Temperature, polarization and lensing column without BAO.                                                                                                            |
| [Brout et al.](https://arxiv.org/abs/2202.04077)                                                          | `main.tex`, lines 218–220 and discussion around Eqs. for distance residuals, lines 1030–1080. Pantheon+ with and without Cepheid calibration.                                                            |
| [Rubin et al.](https://arxiv.org/abs/2311.12098)                                                          | `merged.tex`, line 1559, compressed Union3 fit.                                                                                                                                                          |
| [Popovic et al.](https://arxiv.org/abs/2511.07517)                                                        | `mnras_template.tex`, lines 495, 837 and 933. DES-Dovekie sample and flat matter fraction. Including the likelihood's constant from marginalizing the absolute magnitude gives 1640.3 as in their table. |
| [Riess et al.](https://arxiv.org/abs/2112.04510)                                                          | `shoes6.tex`, lines 47, 183, 953 and 1406. Baseline with systematics. Our refit uses the Pantheon+ release.                                                                                              |
| [Jang et al.](https://arxiv.org/abs/2612.05933)                                                           | `main_arXiv_Sub1.tex`, lines 140–146, 1209 and 2328. Preprint reporting the red-giant calibration with a separate distance analysis.                                                                     |
| [Martinelli and Sapone](https://arxiv.org/abs/2606.16844)                                                 | `main.tex`, lines 113–116. Related comparisons of the acoustic scale.                                                                                                                                    |

The [disk calculation](checks/galaxies.md) uses both CWRU tables and gives an
independent check with fixed visible weights. The
[distance calculation](checks/distances.md) pins the DESI likelihood and
verifies the Planck archive and chain selection. The
[stellar calculation](checks/supernovae.md) pins the data and links the authors'
likelihoods. All three check the bytes of their input data. The inverse-speed
figure uses the radial rows and the first volume measurement. The disk figure
uses all eight UGCA 442 rows with each component normalized at 2.11 kpc.

### Checking the distance sources

We consulted INSPIRE-HEP, Scholar, Crossref, DataCite and arXiv in order for the
thirteen arXiv identifiers. Scholar yielded no usable records. Crossref also
gave no record for DESI, Herold or Jang, and INSPIRE-HEP gave none for Jang. The
other lookups returned records. For Côté we tried the first four by DOI, with
only Crossref returning a record. OpenAlex supplied the abstract. The automatic
lookup found no verified PDF. The ADS PDF URL returned a 403. The publisher
supplied the full article in HTML. We checked the byline, volume, pages and
title there, including Stéphanie Côté.

Paperclip supplied abstracts and numbered text for the arXiv papers, with the
Rubin and Riess extractions each one line short. The Durham, Nottingham and
Oxford repository PDF endpoints returned a 403 for DESI, Planck and Popovic
respectively. The arXiv PDFs worked. We checked the LaTeX sources for all
thirteen, so no further mirrors or searches for full text were needed. The
Pantheon+ distance directory has a file named `README`. The attempt with a
Markdown extension returned a 404.

We proofread the [composite entries](../references.bib) against the titles and
bylines. We checked the accents in Maruša Bradač and Tomás Müller-Bravo,
protected capitalization including Spitzer, Einstein, Planck, Bayesian and
SH0ES, restored the periods in George F. R. Ellis, repaired an encoded ampersand
in the A&A name and replaced the Unicode minus signs inside Riess's math. We
removed the spurious leading `and` in the Planck author field and used the first
author with `and others` for the long author lists of Planck, DESI, Brout,
Rubin, Popovic and Riess. We verified the first authors and identified the
collaborations where applicable. We haven't independently confirmed each member
of these lists.

## Plane waves and flashes

[The example](waves/wave_at_a_mark.md) ·
[The calculation](waves/pulse_calculation.md) · [Exact checks](checks/pulses.md)
· [BibTeX](../references.bib)

- [Harte](https://arxiv.org/abs/1502.03658), `NonlinearWavesFin2.tex`, lines
  129, 152–173, 193 and 275–280. Transverse transport, fixed labels and the
  light condition. We use $u=n-z$, $v=n+z$, giving $-du\,dv$ in place of
  $-2du\,dv$.
- [Lecke, Steinbauer and Švarc](https://arxiv.org/abs/1310.1322),
  `1310.1322.tex`, lines 64–69 and 210–224. Geodesic matching in continuous
  coordinates. The online date is December 2013, with the volume dated 2014.
- [Steinbauer](https://arxiv.org/abs/1811.10940), `memory-revision-arxiv.tex`,
  lines 860–873. The probes remain at fixed Rosen positions. We describe the
  change of measured separations and avoid extending the example to an isolated
  source at large distance.

For each identifier the metadata searches were INSPIRE-HEP, Scholar, Crossref,
DataCite and arXiv. Scholar returned no usable record. The others answered.
Paperclip supplied the numbered texts. The submitted LaTeX sources, the IOP PDF
for Steinbauer and arXiv PDFs for the other two sufficed. No further full-text
searches were needed. We checked the titles and bylines against the sources,
retained the caron in Švarc, excluded a title footnote mark and restored the
period after Harte's middle initial.

## Three recordings of GW170817

[Detector comparison](waves/three_receivers.md) ·
[Calculations and data](checks/polarization.md) ·
[Full entries](../references.bib)

| Source                                                       | Location and use                                                                                                                                                       |
| ------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Coulter et al.](https://arxiv.org/abs/1710.05452)           | `scifile.tex`, line 182. Right ascension and declination. A search excerpt showed 55.343 arcseconds where both the source and its PDF give 53.343. We used the latter. |
| [Abbott et al., discovery](https://arxiv.org/abs/1710.05832) | `content.lines`, lines 24 and 44. Subtraction and the calibration scales. The submission is PDF only.                                                                  |
| [Abbott et al., tests](https://arxiv.org/abs/1811.00364)     | `main_PRL_Resub2.tex`, lines 348–380. Fixed position and comparisons of pure polarizations. The earlier phase-test entry covers this same paper.                       |
| [Pang et al.](https://arxiv.org/abs/2003.07375)              | `main.tex`, lines 283–299. Projection and residual. We test a single matched chirp component of the residual.                                                          |
| [Svidzinsky and Hilborn](https://arxiv.org/abs/1804.03520)   | `v15arx.tex`, lines 584–604, 637–664, 691–702 and 964–997. Band choice, claimed amplitude ratio and alternative interpretation.                                        |

The [data release](https://gwosc.org/events/GW170817/) gives the file names,
limits on the usable strain and glitch window. We checked the versions against
the [event records](https://gwosc.org/eventapi/json/event/GW170817/v2/). An
attempted catalog path under `LOSC_Event1` returned a 404. The event paths
worked for versions 1, 2 and 3. We use 1 and 2. We checked the
[noise-subtracted release](https://dcc.ligo.org/LIGO-P1700349/public) and
[alternate frames](https://dcc.ligo.org/LIGO-T1700406/public). Detector data and
a check of the response come from
[LALSuite](https://lscsoft.docs.ligo.org/lalsuite/dev/lal/group___det_response__h.html).
The figure uses the 95th percentile, maximum and event values printed by the
script. The 1,292 earlier scores are overlapping comparisons.

We reused the verification record for the earlier tests paper. For the four new
papers the metadata searches were INSPIRE-HEP, Scholar, Crossref, DataCite and
arXiv, then PubMed for Coulter and the discovery paper. Scholar returned no
usable record. The arXiv metadata query was also silent for Coulter, Pang and
Svidzinsky. The other lookups answered. Paperclip returned numbered text for all
four. The arXiv submission files worked, including the discovery paper's PDF in
place of LaTeX. The Springer PDF endpoint for Svidzinsky returned HTML. We used
the arXiv PDF and verified the intervals against the LaTeX. No other full-text
searches were needed.

We proofread the titles and bylines. We protected the name Swope Supernova
Survey 2017a and checked the surname Van Den Broeck. We used the first author
and the two collaborations for the discovery paper as given on its first page.
We didn't verify the entire collaboration roster.

## The star and the shadow

[Forecasts](stars/orbit_to_shadow.md) · [Equations](stars/stellar_rays.md) ·
[Reproduction](checks/stellar.md) · [Full entries](../references.bib)

- [Do et al.](https://arxiv.org/abs/1907.10731), `ms.tex` lines 116, 131–139,
  245, 526, 581, 591–696, 771–776, 911–916 and 1190–1193. Counts, fit,
  exclusion, velocities, covariance and maser jackknife. We use the files by
  their fields. The lists of supplemental materials in the text differ on the
  order of S1 and S2.
- [GRAVITY, 2020](https://arxiv.org/abs/2004.07187),
  `s2_precession_afterproof.tex`, lines 447–449 and 583. The quoted advance in
  arcminutes is for their fitted orbit.
- [GRAVITY, 2024](https://arxiv.org/abs/2409.12261), `aa_submission.tex`, lines
  259–260 and 285–290. Correction factors for three choices of measurements. We
  give the central fits and errors, without substituting the alternative
  sampling estimates.
- [Event Horizon Telescope, VI](https://arxiv.org/abs/2311.09484), `main.tex`,
  lines 195–199 and 325–350. Table 2, calibrations and flat prior on diameter.
  The following section uses a prior on the angular gravitational radius for a
  different comparison.

The [Caltech archive](https://authors.library.caltech.edu/records/sgk8r-c8d85)
provided the metadata and three text files. The journal supplement endpoint
returned a 403 and the candidate VizieR catalog path returned a 404. The script
checks file digests. For the plot we subtract the full velocity forecast with
all sky positions used from both the data and the separately fitted
velocity-only forecast. The curve and uncertainty use the two fits at 400 times
over MJD 58188–58385. The band uses the diagonal of $JVJ^{\mathsf T}$. The dots
carry the quoted measurement errors.

For the four papers we checked INSPIRE-HEP, Scholar, Crossref, DataCite, arXiv
and, for Do, PubMed. Scholar gave no usable record and Crossref was silent for
the EHT lookup. The other indexes answered. Paperclip numbered texts worked
except for a one-line shortfall on the EHT paper. We used the submitted LaTeX
for all four. Both A&A PDF links returned a 403. The arXiv PDFs worked. IOP
supplied the EHT PDF. The primary sources were sufficient and we skipped further
full-text searches.

We proofread the titles and names, including Schödel in Do. We restored the
capitalization of Galactic Center in the later GRAVITY paper, protected S0-2,
S2, Schwarzschild, Sagittarius A* and the telescope name, and corrected the
escaped ampersand in both A&A entries. We removed a spurious initial `and` from
each GRAVITY byline. We used first authors Abuter, Abd El Dayem and Akiyama with
the collaborations and didn't verify all their members individually.

## Charged particles and the tick

[The test](present/cosmic_steps.md) ·
[Reproduction and data licenses](checks/showers.md) ·
[Proof about grouping](../checks/GroupedSteps.lean) ·
[Full entries](../references.bib)

- [Maccione et al.](https://arxiv.org/abs/0902.1756), `UHECR-LV-v12.tex`, lines
  668–696. Soft photon threshold.
  [Saveliev et al.](https://arxiv.org/abs/1101.2903), `Paper_JHEP_G.tex`, lines
  115–122 and 330–339. Equal momentum sharing and the mass dependence of the
  threshold.
- [Telescope Array](https://arxiv.org/abs/2311.14231), `scifile.tex`, lines 53
  and 167–171. Reconstructed energy, uncertainties and the classifier.
- [Altschul](https://arxiv.org/abs/0709.4478), `vcfinite.tex`, lines 298–311.
  Approximate soft power. [Anselmi and Taiuti](https://arxiv.org/abs/1101.2019),
  `lvqedphenZc.tex`, lines 257–269 and 1260–1296. Losses and compositeness.
  [Kostelecký and Tasson](https://arxiv.org/abs/1508.07007), `1508.07007.tex`,
  lines 1143–1158. The different parton assumption for gravitational emission.
- [CODATA](https://arxiv.org/abs/2409.03787), `submission.tex`, lines 6244,
  6299, 6301 and 6422. Fine structure constant, action conversion, Planck and
  proton rest energies.
- [Pierre Auger, PRL](https://arxiv.org/abs/2406.06315), `main.tex` lines 143
  and 317, and [PRD](https://arxiv.org/abs/2406.06319), `main.tex` lines 113,
  1079–1080. Surface measurements and the negative estimates of mass variance.
  We used the
  [corrected v2 mass table](https://www.auger.org/science/public-data/data-and-tables).
- [Pierre Auger fluorescence paper](https://arxiv.org/abs/2605.12598),
  `main.tex`, lines 933 and 1072–1155. Energy scale, four representatives, prior
  on fractions, statistical and systematic errors. We checked the
  [release](https://doi.org/10.5281/zenodo.18024023) against its headers, paper
  and bin counts.

For the nine new studies we checked INSPIRE-HEP, Scholar, Crossref, DataCite and
arXiv. PubMed was also consulted for Telescope Array and the Auger PRL. Scholar
yielded no usable records. The other indexes answered. We used the authors'
LaTeX in all nine cases. Paperclip supplied numbered text except for a one-line
shortfall on the Auger detector paper. The ScienceDirect PDF request for
Altschul returned 403. The arXiv copy worked. No further full-text search was
necessary.

We checked the titles and bylines, restored initial punctuation for Taylor and
Mattingly, repaired the exponents on the three Auger titles and protected proper
names, including Čerenkov where spelled that way. We removed a stray initial
`and` from the Telescope Array author list. We used first authors Abbasi and
Abdul Halim with their collaborations and didn't verify every collaboration
member individually.

## Binding and three falling stars

[The interior calculation](strength/bound_sources.md) ·
[Timing measurements](stars/three_falling_stars.md) ·
[Reproduction](checks/triple.md) · [Full entries](../references.bib)

- [Ehlers et al.](https://arxiv.org/abs/gr-qc/0505040), `amupkis.tex`, lines
  402–411, 446 and 462–472. Two directions of tension correct the earlier
  expression in their historical account.
  [Barker et al.](https://arxiv.org/abs/1811.09844), `article.tex`, lines
  358–370 and 963–987. Proper and gravitational mass and the static uniform
  example.
- [Gralla and Wald](https://arxiv.org/abs/0806.3293), `scaling.tex`, lines 262,
  367 and 893–901. Geodesic motion is the leading result under assumptions on a
  family of bodies.
- [Kaplan et al.](https://arxiv.org/abs/1402.0407), `ms.tex`, lines 64–68,
  279–300 and 415. Optical ratio, timing input and radius.
  [Archibald et al.](https://arxiv.org/abs/1807.02059), `main.tex`, lines 45,
  68–81 and 105, `tableb.tex`, lines 20–27 and `tablec.tex`, lines 31–33.
  Binding scale, timing signal and limits, two orbits and masses.
- [Voisin et al., 2020](https://arxiv.org/abs/2005.01388), `triple_system.tex`,
  lines 291, 305, 361, 552–554 and 884–920. Earlier Nançay observations and
  equations of motion.
- [Voisin et al., 2025](https://arxiv.org/abs/2411.10066),
  `J0337_planet_rednoise_SEP.tex`, lines 221, 249, 365–367, 390–412 and 495–496.
  Data release, low frequency model, pair coupling, fit comparison and two upper
  limits.

We used [Zenodo record 13899771](https://doi.org/10.5281/zenodo.13899771) and
checked the release digests. In Nutimo see `Parameters.cpp` lines 638–645,
1810–1865 and 2185–2190 for conventions and initial conditions,
`Fittriple-init.cpp` lines 297 and 439 for barycentric times, `Delay_brut.cpp`
lines 545–700 and 742–800 for the physical mechanisms and signal terms, and
`Fittriple-compute.cpp` lines 250–306, 340–383 and 424–457 for the arrival
equation, slow residual and pulse count. The fourth amplitude at line 375 is set
when there are eight parameters in the list. The phase defaults to zero. The
distributed PL3GR fit file has eight. Our comparison is specific to that release
and file. We haven't audited every sampler run.

All seven new lookups consulted INSPIRE-HEP, Scholar, Crossref, DataCite and
arXiv. PubMed was also consulted for Archibald. Scholar yielded no usable
records and INSPIRE-HEP was silent for Kaplan. Other indexes answered. Paperclip
provided numbered text and the arXiv sources were available throughout. Both A&A
PDF requests returned 403. Their arXiv copies worked. We skipped further
full-text searches. We checked names and titles, retained the published Nature
title for Archibald, restored initial punctuation for Gralla and Wald, changed
the all-caps Kaplan title to sentence case, protected the pulsar designation and
repaired the escaped ampersands for A&A.

## The falling cloud

[Two echoes](field/falling_cloud.md) · [Derivation](field/cloud_calculation.md)
· [Checks](checks/cloud.md)

| Paper                                                               | What we used                                                               | Where to check                                                                            |
| ------------------------------------------------------------------- | -------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| [Lasky, Lun and Burston](https://doi.org/10.1017/S1446181100012670) | Mass transport, the zero energy branch and layer crossing                  | [Source](https://arxiv.org/src/gr-qc/0606003), `Dust.tex`, lines 169, 275–286 and 360–421 |
| [Kanai, Siino and Hosoya](https://doi.org/10.1143/PTP.125.1053)     | Uniform interior, falling surface and horizons                             | [Source](https://arxiv.org/src/1008.0470), `GC-PG.tex`, lines 331–373 and 404–421         |
| [Gonçalves](https://doi.org/10.1103/PhysRevD.66.084021)             | Jump in the angular extrinsic curvature and motion of a massive thin shell | [Source](https://arxiv.org/src/gr-qc/0212124), `rshells.tex`, lines 108–138               |

In order, INSPIRE-HEP, Scholar, Crossref, DataCite and arXiv were consulted for
each. Scholar yielded no usable records. Crossref was silent for Lasky.
Paperclip supplied numbered text and arXiv provided all three sources. The
Oxford PDF returned 403. The arXiv text was sufficient, so we skipped further
full-text searches. For Lasky we checked the Cambridge journal PDF and
[journal archive](https://archive.austms.org.au/Publ/ANZIAM/V49P1/491-2496-LaLunBu/index.html)
and restored the published title, initials, publication details and DOI in place
of the preprint metadata. We checked the titles and bylines, protected the
proper names and restored the accent in Painlevé. The echo inversion and finite
record arguments are our calculations.

## Galaxy motions and light

[Do the galaxies coast?](cosmology/lasting_pull.md) ·
[Light and motion](cosmology/light_and_motion.md) ·
[Amplitude](cosmology/growing_structure.md) ·
[Coasting checks](checks/coasting.md) ·
[Data and growth checks](checks/growth.md)

| Paper                                                               | What we checked                                                                                                  | Location in the source                                                                                                                                                                                                     |
| ------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Amendola et al.](https://doi.org/10.1103/PhysRevD.89.063538)       | How the change in the growth rate and the ratio of lensing to velocities measure the relation between potentials | [Source](https://arxiv.org/src/1311.4765), `observing-eta68-final2.tex`, lines 183–211. We integrate the relation with our sign convention.                                                                                |
| [Rauhut et al.](https://doi.org/10.33232/001c.145197)               | DESI and three lensing surveys, both estimators and the shared velocity inputs                                   | [Source](https://arxiv.org/src/2507.16098), `main.tex`, lines 634–639, 668–684 and 741. Used [Figure 7 data](https://doi.org/10.5281/zenodo.15726063).                                                                     |
| [Wenzl et al.](https://doi.org/10.1103/PhysRevD.111.043535)         | ACT and Planck lensing with two BOSS samples                                                                     | [Source](https://arxiv.org/src/2405.12795), `E_G_ACT_SDSS.tex`, lines 1013–1016 and 1089–1092                                                                                                                              |
| [Alam et al. on DR12](https://doi.org/10.1093/mnras/stx721)         | Fiducial sound horizon and consensus motions                                                                     | [Source](https://arxiv.org/src/1607.03155), `combining_measurements.tex`, lines 18–62                                                                                                                                      |
| [Alam et al. on DR16](https://doi.org/10.1103/PhysRevD.103.083533)  | Combined growth values by sample                                                                                 | [Source](https://arxiv.org/src/2007.08991), `final_cosmology.tex`, lines 1550–1573. We used the [numerical covariances](https://github.com/CobayaSampler/bao_data/tree/b7b8a36e9bccb063081f811f323cada21ab5fbdd).          |
| [Adame et al.](https://doi.org/10.1088/1475-7516/2025/09/008)       | DESI DR1 scaled growth, acoustic distances, joint errors and template                                            | [Source](https://arxiv.org/src/2411.12021), `methods.tex` lines 97–107, `results.tex` lines 35 and 50–52, `appendix.tex` lines 4–329 and 391–413                                                                           |
| [Abbott et al.](https://arxiv.org/abs/2601.14559)                   | DES Y6 clustering and lensing amplitude, and comparisons to primary radiation in one, two and all parameters     | [Source](https://arxiv.org/src/2601.14559), `main.tex`, lines 822–862 and 1290–1292. Used the [public chains](https://des.ncsa.illinois.edu/releases/y6a2/Y6key-products).                                                 |
| [Hou et al.](https://doi.org/10.1093/mnras/staa3234)                | Individual configuration-space and combined quasar distance, growth and covariance in both distance conventions  | [Source](https://arxiv.org/src/2007.08998), `eboss_paper.tex`, lines 750–756, 795–804, 918–935 and 1234–1250                                                                                                               |
| [Neveux et al.](https://doi.org/10.1093/mnras/staa2780)             | Fourier and configuration-space results and systematic uncertainties                                             | [Source](https://arxiv.org/src/2007.08999), `dr16-ps.tex`, lines 924–925, 959–962 and 984–988. The preprint abstract drops the leading one in the combined radial distance. The table, conclusion and released file agree. |
| [Chudaykin and Ivanov](https://doi.org/10.1103/PhysRevD.107.043518) | Alternative quasar spectrum fit and sensitivity to analysis choices                                              | [Source](https://arxiv.org/src/2210.17044), `main.tex`, lines 1030–1055 and 1120                                                                                                                                           |
| [Mu et al.](https://arxiv.org/abs/2606.28790)                       | Broad redshift range and comparison of two weighting schemes                                                     | [Source](https://arxiv.org/src/2606.28790), `draft.tex`, lines 70 and 408–425                                                                                                                                              |
| [Zhang et al.](https://doi.org/10.1093/mnras/staa3672)              | Quasar and microwave lensing ratio using simulated and jackknife errors                                          | [Source](https://arxiv.org/src/2007.12607), `eg_qsoxcmb.tex`, lines 216–217, 236–241, 524 and 566–576                                                                                                                      |
| [Lewis, Challinor and Lasenby](https://doi.org/10.1086/309179)      | Line-of-sight code and numerical framework                                                                       | [Source](https://arxiv.org/src/astro-ph/9911177), `closed_paper_emapj.tex`, lines 387–397. Used the [CAMB variable definitions](https://camb.readthedocs.io/en/latest/transfer_variables.html).                            |

For these thirteen papers the searches used INSPIRE-HEP, Scholar, Crossref,
DataCite and arXiv in that order. Scholar returned no usable records. Crossref
was silent for Abbott and Mu. The other indexes answered. Paperclip returned
numbered text except that Adame was one line short. Complete arXiv sources were
available for all. Oxford returned 403 for DR12, Hou and Neveux. Durham returned
403 for Adame and Hou. The APS URL for DR16 yielded no PDF. In each case the
arXiv copy worked. We skipped further full-text searches. A guessed SDSS archive
path returned 404. We checked the public Cobaya vectors against the papers and
verified the six files against the cited revision. The nonlinear DES chain timed
out on full downloads. A resumed copy matched the server's size and multipart
ETag and had a complete end record.

We checked titles and bylines. The bibliography shortens the long lists to the
first author and collaborators. We retained all the names on the Zhang paper,
restoring initial punctuation. We corrected the collaboration names and
initials, the leading articles for Wenzl and DR16, the math in $E_G$ and the
redshift, and the capitalization of survey names. The journal title for Lewis
spells out the two abbreviations used in the preprint. We use the existing
Planck and DESI DR2 records from
[the earlier distance comparison](#galaxy-profiles-expansion-and-stellar-distances).

## Motion at a crossing

[Same speed](galaxies/same_speed.md) · [Local test](galaxies/streams.md) ·
[What to keep](galaxies/keeping_motion.md) ·
[Bending](galaxies/bending_by_orbits.md) ·
[Spiral lenses](galaxies/spiral_lenses.md) · [Arithmetic](checks/streams.md) ·
[Image and path calculations](checks/spirals.md)

| Work                                                                        | What we checked                                                                                                      | Location in the source                                                                                                                                                                                                                                     |
| --------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Mukohyama on the extra source](https://doi.org/10.1103/PhysRevD.80.064005) | Pressureless normal flow and global constraint                                                                       | [Source](https://arxiv.org/src/0905.3563), `0905.3563.tex`, lines 240–248 and 642–693                                                                                                                                                                      |
| [Chamseddine and Mukhanov](https://doi.org/10.1007/JHEP11(2013)135)         | Velocity potential and density inversely proportional to transported volume                                          | [Source](https://arxiv.org/src/1308.5410), `1308.5410.tex`, lines 186–235                                                                                                                                                                                  |
| [Mukohyama on caustics](https://doi.org/10.1088/1475-7516/2009/09/005)      | Why crossing creates a problem for a single normal direction and how the modified theory might avoid it              | [Source](https://arxiv.org/src/0906.5069), `0906.5069.tex`, lines 390–417                                                                                                                                                                                  |
| [Nishijima and Lourenço](https://doi.org/10.1016/j.laa.2026.04.019)         | Matrix test for the closed second-order cone, including light-speed generators                                       | [Source](https://arxiv.org/src/2502.04006), `NL24_1_preprint.tex`, lines 552–558. Also checked [Zhang’s lecture, slide 10](https://www.polyu.edu.hk/ama/events/conference/NPA2008/Keynote_Speakers/Zhang.pdf#page=10) for the real rank count.             |
| [Andréasson](https://doi.org/10.12942/lrr-2011-4)                           | Collisionless transport and the source tensor                                                                        | [Source](https://arxiv.org/src/1106.1367), `article.tex`, lines 770–915. We use the 2011 revision.                                                                                                                                                         |
| [Böhmer and Harko](https://doi.org/10.1111/j.1365-2966.2007.11977.x)        | Orbit relations and two reported leading deflection coefficients. The later one fails our check for the same metric. | [Source](https://arxiv.org/src/0705.1756), `0705.1756.tex`, lines 139–180, 216–262, 674–759 and [journal discussion](https://academic.oup.com/mnras/article/379/1/393/1140594)                                                                             |
| [Dutton et al.](https://doi.org/10.1111/j.1365-2966.2011.18706.x)           | Table 4 velocities, lens scale, optical disk and observing conditions                                                | [Source](https://arxiv.org/src/1101.1622), `swells2141_revised_astro-ph.tex`, lines 478–480, 724–728, 1167–1178, 1341–1347, 1398–1400, 1426–1451, 1497–1565, 1810–1815                                                                                     |
| [Suyu et al.](https://doi.org/10.1088/0004-637X/750/1/10)                   | Identification and coordinates of the compact core                                                                   | [Source](https://arxiv.org/src/1110.2536), `ms.tex`, lines 307–337 and 350–383, global VLBI system VI                                                                                                                                                      |
| [Reyes et al.](https://doi.org/10.1111/j.1365-2966.2012.21472.x)            | Optical-to-virial velocity ratios                                                                                    | [Source](https://arxiv.org/src/1110.4107), `ms_RR_revised_round2_arxiv.tex`, lines 89–90 and 775. The summary gives a middle error of 0.05. We used 0.06 from the abstract and [journal table](https://academic.oup.com/mnras/article/425/4/2610/1076383). |
| [Mistele et al.](https://doi.org/10.1088/1475-7516/2024/04/020)             | Deprojection of excess surface density                                                                               | [Source](https://arxiv.org/src/2310.15248), `lensing-RAR.tex`, lines 154–174 and derivation starting around line 824                                                                                                                                       |

For these ten papers we obtained Paperclip text and arXiv sources and checked
the equations, numerical tables and bylines in the latter. Metadata lookups
included INSPIRE, Scholar, Crossref, DataCite and arXiv. Scholar returned no
record. INSPIRE also had none for the cone paper, Crossref for that paper and
the cluster, and the arXiv metadata lookup for both Mukohyama papers and the
cluster. Publisher PDF attempts failed for the mimetic, kinetic, cone and
velocity ratio papers. The arXiv copies were available. We used the journal PDF
for the radio lens as a backup. No scan transcription was required.

For the
[bibliography](https://github.com/mkanat/axioms/blob/main/physics/gravity/notes/references.bib)
we corrected a duplicated report number, accents, journal spellings, the
[kinetic review’s PubMed record](https://pubmed.ncbi.nlm.nih.gov/28179831/),
page ranges and issue dates. We replaced a reversed ratio in a returned title
with the published order, and updated the cone paper from its
[preprint](https://arxiv.org/abs/2502.04006) to the
[published article](https://www.sciencedirect.com/science/article/pii/S0024379526001783).
The rational rank construction, indistinguishable finite histories and the
numerical slit bounds are developed in these notes.

## Expansion with arbitrary speeds

[Upper limit on speeds](cosmology/hidden_speeds.md) ·
[Comparison with nearby stars](cosmology/nearby_ruler.md) ·
[Calculations](checks/free_expansion.md)

| Work                                                                           | What we checked                                                                                | Location in the source                                                                                                                                                                    |
| ------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Astorga, Sarbach and Zannias](https://doi.org/10.1088/1742-6596/545/1/012001) | Conserved momentum distribution, energy integral, single-speed example and background equation | [Source](https://arxiv.org/src/1405.2173), `expansion.tex`, lines 448–505                                                                                                                 |
| [Cattoën and Visser](https://doi.org/10.1088/0264-9381/25/16/165013)           | Earlier bounds using energy conditions, including angular distances compared with supernovae   | [Source](https://arxiv.org/src/0712.1619), `Bounds-on-Hubble.tex`, lines 251–263, 504 and 874. The speed, distance and uncertainty bounds here use different hypotheses and calculations. |

Both had Paperclip text and arXiv source. Metadata lookups included INSPIRE,
Scholar, Crossref, DataCite and arXiv. Scholar returned no record. The first PDF
backup was from the publisher and the second from arXiv. A non-UTF-8 byte in the
second source prevented a strict whole-file decode. We checked the relevant
source lines and used the corresponding Paperclip lines 165 and 294 for the
local excerpts. We checked authors, journal details, titles and capitalization
in the
[bibliography](https://github.com/mkanat/axioms/blob/main/physics/gravity/notes/references.bib).
The observational inputs reuse the [DESI distance files](checks/distances.md)
and [Pantheon+ calibration data](checks/supernovae.md).

## Neutrons above a mirror

[Phase test](laboratory/two_neutron_mirrors.md) ·
[Rate fits](laboratory/neutron_scans.md) ·
[Height ordering](laboratory/ordered_levels.md) ·
[Mirror geometry](laboratory/mirror_slopes.md) ·
[Reproduction files and hashes](checks/neutron_scans.md)

| Source                                                                         | What we checked                                                                                                                                                                                                                           |
| ------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Mohr, Taylor and Newell, 2006 adjustment](https://arxiv.org/abs/0801.0028)    | `main.tex`, lines 6779 and 7972, input B55. PTB neutron wavelength times velocity divided by W04 spacing.                                                                                                                                 |
| [Mohr, Taylor and Newell, 2010 adjustment](https://arxiv.org/abs/1203.5425)    | `paper.tex`, lines 4645–4679 and 6748–6750. INRIM spacing B40 and the caveat about the surface in neutron reflection.                                                                                                                     |
| [Cronenberg et al., conference report](https://arxiv.org/abs/1512.09134)       | `PoS-Cronenberg_HA-V6.tex`, line 94, earlier acceleration estimate.                                                                                                                                                                       |
| [Cronenberg et al., Nature Physics](https://doi.org/10.1038/s41567-018-0205-x) | [Full text](https://arxiv.org/abs/1902.08775), Figure 2, analysis and Methods, numbered text lines 10–11 and 56. One acceleration fit supplies both Rabi frequencies.                                                                     |
| [Sedmik et al.](https://arxiv.org/abs/1908.09723)                              | `Sedmik_etal_PPNS_Ramsey_Proof_of_Principle_arXiv.tex`, lines 222–265 and 281–322. Drive coupling, phase and velocity dependence.                                                                                                         |
| [Micko et al.](https://arxiv.org/abs/2301.08583)                               | `jakobmicko.tex`, lines 121–150, 172–201. The two source figures supply 16 drive points and 28 frequency points, including errors. [ILL record](https://doi.ill.fr/10.5291/ILL-DATA.3-14-412) requires credentials for the data download. |
| [Micko, TU Wien](https://doi.org/10.34726/hss.2023.105602)                     | Sections 3.3, 4.1–4.2, 5.3–5.5, Tables 3.3, 4.1, 5.3 and 5.4, Equations 6.1–6.3. Figure 5.21 supplied 50 plotted rates. The 2021 results include the preliminary experiment.                                                              |
| [Bosina, TU Wien](https://doi.org/10.34726/hss.2024.105683)                    | Page 91, Table 3.3, signs and sizes of curvature and the mounting caveat. Checked the original table because PDF text extraction damages mathematical symbols.                                                                            |
| [Lachaume, TU Wien](https://doi.org/10.34726/hss.2026.125742)                  | Equation 2.58, Sections 3.6, 4.2–4.5, Chapter 5, Appendices E, G and H. Figures 4.3 and 4.4 supplied 28 plotted rates and 37 profile points. Table 4.3 and the conclusion give different indications of the sign of the net correction.   |

For the six articles the composite metadata used INSPIRE-HEP and DataCite.
Crossref answered for all except Micko et al. The arXiv metadata lookup answered
for the 2010 adjustment and Micko et al. Scholar was silent. We used the arXiv
source archives for five articles. The Nature Physics submission was PDF only,
with Paperclip numbered text. An initial Sedmik PDF request returned 403. A
second location supplied the PDF.

For the dissertations DataCite answered all three lookups and INSPIRE-HEP also
returned Bosina. Crossref and Scholar were silent. The Micko and Lachaume PDFs
from OpenAlex matched the direct university downloads byte for byte. Bosina's
title in the indexes differed from the title page. The automatic fetch did not
confirm the PDF. The two filenames under the
[same university record](https://repositum.tuwien.at/handle/20.500.12708/194164)
gave identical files. We verified the author, abstract and title page and used
the university's 2023 title and date. The DOI and citation key retain 2024. We
checked all nine bylines and titles. We normalized initials, protected names,
used the university as the school, and corrected the spelling of the German
gravity resonance keyword in the Lachaume metadata. The three dissertations were
read as PDFs.

The algebraic level bounds and the dynamical fits are calculations in these
notes. The authors did not report our independent two-line fits or the fitted
differential slopes.

## Matter paths and tungsten

[What the paths test](paths/joining_paths.md) ·
[Calculation](paths/path_calculation.md) ·
[Transfer between species](paths/held_atoms.md) ·
[Inputs and hashes](checks/atom_paths.md)

| Source                                                                | What we checked                                                                                                                                                                                                                                                                                                                                                                                                    |
| --------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| [Overstreet, Asenbaum and Kasevich](https://arxiv.org/abs/2008.05609) | `AmJPhys_rev.tex`, lines 243–309. Laser, propagation and separation phases and the condition for the midpoint expression to be exact.                                                                                                                                                                                                                                                                              |
| [Overstreet et al.](https://doi.org/10.1126/science.abl7152)          | [NSF copy](https://par.nsf.gov/servlets/purl/10340035N), Figures 1 and 2, text pages 226–227, raw text lines 98–124, 168–191, 303–327 and 338–366. The [Harvard file](https://doi.org/10.7910/DVN/O9IS7Y) has nine rows of measurements. The printed prediction bands are separate inputs.                                                                                                                         |
| [Panda et al.](https://doi.org/10.1038/s41586-024-07561-3)            | [NSF manuscript](https://par.nsf.gov/servlets/purl/10525888), PDF layout text lines 171–213, 307–333 and 533–585. Switches, errors, slot, geometry and surveying. Checked against the [earlier title](https://arxiv.org/abs/2310.01344) and the [Zenodo files](https://doi.org/10.5281/zenodo.10995225). The block count, histogram and interpretation of the map are discussed [separately](paths/held_atoms.md). |
| [CODATA](https://arxiv.org/abs/2409.03787)                            | `submission.tex`, lines 5356–5358, LKB-20 rubidium recoil input. The [PubChem tungsten record](https://pubchem.ncbi.nlm.nih.gov/element/W) supplies the representative density for checking the map.                                                                                                                                                                                                               |

For the three new articles we queried INSPIRE-HEP, Scholar, Crossref and
DataCite, then arXiv for the first and third and PubMed for the last two.
INSPIRE-HEP, Crossref and both PubMed queries answered. DataCite answered for
the first article only. Scholar and the arXiv metadata queries were silent. The
first source archive gave TeX and a PDF. The third was PDF only, with Paperclip
numbered text. The second lookup didn't retrieve the paper. We found the Science
PDF at NSF and read the NSF manuscript of the Nature article to check the
journal title and numbers. The Science supplement returned 403. Further searches
located the article and related work but didn't recover the full pulse sequence.
We stopped with the published curves and explicit approximate paths.

We checked all three bylines and titles, expanded the American Journal of
Physics page range, replaced the Science article code in the pages field with
226–229 and used the July issue date for Nature. The transfer calculation, tests
of the repeated measurements and proposed comparison of the two half paths are
ours.

## The phase of free fall

[Population check](paths/free_fall_phase.md) ·
[Composing steps](paths/composing_a_step.md) ·
[Finite comparisons](paths/finite_phases.md) ·
[Inputs and code](checks/free_fall_phase.md)

- [Dobkowski et al.](https://doi.org/10.1126/sciadv.aec8045).
  [Journal article](https://pmc-oa-opendata.s3.amazonaws.com/PMC13537235.1/PMC13537235.1.pdf),
  [Supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC13537235.1/sciadv.aec8045_sm.pdf)
  and [source archive](https://arxiv.org/src/2502.14535). We checked the byline,
  Figure 3, Equations S16–S18 and the following paragraph, Sections I and J and
  Figure S5. In the manuscript source, see lines 196–216, 687–724, 870–884,
  894–918, 957–959 and 970–992. The population drawing in the journal supplement
  and in the source PDF is byte-identical after decompression. Only the source
  copy of Figure 3 was used for extracting the phase curves. The delay inferred
  from that figure differs from the one in the text.
- [Eberl's proof session](https://isa-afp.org/entries/Hermite_Lindemann.html).
  The
  [Isabelle theory](https://isa-afp.org/browser_info/current/AFP/Hermite_Lindemann/Hermite_Lindemann.html)
  gives `Hermite_Lindemann` under “The final theorem.” We checked the finite
  index set, distinct algebraic exponents and algebraic coefficients. We used
  the Archive of Formal Proofs citation for the software, with protected names,
  TeX spelling of ß and the archive URL. The elementary calculation with
  rational turns does not require this theorem.

For the experiment, INSPIRE-HEP, Crossref, arXiv metadata and PubMed answered.
Scholar and DataCite were silent. The arXiv source archive provided the
manuscript and vector data. The first PMC page returned a browser check and the
direct PDF lookup failed. Europe PMC XML returned server errors. The open PMC
object store supplied both journal PDFs. We stopped with those and the source
archive. We checked all twelve authors against both bylines, kept Fuentes Guridi
together and normalized the month. For the proof we consulted the archive entry,
the theory text and the DBLP volume listing. The archive itself supplies the
theorem and the citation.

The score on later fringes, the alternative treatments of noise, the pulse-shape
comparison and the single-Change and sampling arguments are calculations here.
The published work has its own error analysis.

## Five gaps

[Distance comparison](laboratory/five_gaps.md) ·
[Reproduction](checks/five_gaps.md)

We used [An et al.](https://doi.org/10.1038/s41467-026-78187-4) for a second
question about the apparatus. See Table 1, Figures 2 and 3, the methods, and the
data and code availability statements in the
[article](https://pmc-oa-opendata.s3.amazonaws.com/PMC13737168.1/PMC13737168.1.pdf).
The
[supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC13737168.1/41467_2026_78187_MOESM1_ESM.pdf)
gives the geometry in Figures 1 and 2 and Note 2, the second frequency in Figure
4 and the averaging procedure in Note 4 and Figure 16. The
[peer review file](https://pmc-oa-opendata.s3.amazonaws.com/PMC13737168.1/41467_2026_78187_MOESM2_ESM.pdf)
discusses the spoke contribution on pages 30–31 and why the authors varied the
drive speed on pages 44–46.

Crossref and PubMed answered. INSPIRE-HEP, Scholar and DataCite were silent.
Paperclip supplied the text. The publisher PDF and PMC article PDF matched byte
for byte. The public PMC object store also supplied both supplementary
documents. We stopped there, checked the thirteen authors and article number
11425, and reused the existing bibliography entry. The five-gap integrations,
trial force profiles and possible effect of taking amplitudes before averaging
are our calculations.

## Three marks

[The starting experiment](../rules/three_marks.md) ·
[Proof](../rules/how_the_change_spreads.md) ·
[Finite cases](../rules/carrying_a_change.md) ·
[Checks](../rules/checks/three_marks.md)

[Beceanu and Soffer](https://doi.org/10.1093/imrn/rnad127) describe the
positivity of the free wave response and give the three-dimensional spherical
kernel. See the abstract and lines 717 and 1139 of `1605.07713.tex` in the
[source](https://arxiv.org/src/1605.07713).
[Ivrii's textbook, Section 9.1](https://www.math.toronto.edu/ivrii/PDE-textbook/Chapter9/S9.1.html)
gives the initial-velocity and initial-displacement solutions in Equations 9.1.8
and 9.1.9 and the response to a source in Remark 2. We compared these after
obtaining the three-mark condition. Neither source supplies the proposed scaling
hypotheses, the derivation from three readings or the gravitational
interpretation.

For the paper, arXiv and DataCite answered. The original search by arXiv number
returned no Crossref, INSPIRE-HEP or Scholar record. The source archive supplied
the text and byline. The
[journal record](https://academic.oup.com/imrn/article-abstract/2023/20/17911/7204137)
and
[Rutgers listing](https://www.researchwithrutgers.org/en/publications/a-positivity-criterion-for-the-wave-equation-and-global-existence/)
supplied the journal DOI, 2023 issue 20, October and pages 17911–17952. We
retained the preprint identifier. The experimental comparisons reuse the checked
inputs for the [gold measurement](strength/ruler_limit.md),
[rotating wheel](laboratory/five_gaps.md) and
[three receivers](waves/three_receivers.md).

## The whole step

[Two squares](field/two_squares.md) · [Moving sources](field/the_whole_step.md)
· [Local geometry](field/small_squares.md) · [Wave power](waves/wave_power.md) ·
[Observed strength](waves/strength_of_a_wave.md) ·
[Geometry checks](checks/whole_step.md) ·
[Amplitude checks](checks/strength_of_a_wave.md)

| Source                                                                       | What we used                                                                        | Where to check                                                                                                     |
| ---------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| [Bertotti, Iess and Tortora](https://doi.org/10.1038/nature01997)            | Frequency shift in the Cassini link, fitted radio parameter                         | [Journal copy](https://ilorentz.org/research/vanbaal/DECEASED/ART/gr-test.pdf), p. 374, last lines of the abstract |
| [Lambert and Le Poncin-Lafitte](https://doi.org/10.1051/0004-6361/200911714) | Full-span interference measurement, limit from coordinate uncertainties             | [Source](https://arxiv.org/src/0903.1615), `gammaAA.tex`, lines 42–47, 219, 333–337                                |
| [Brewin](https://arxiv.org/abs/gr-qc/9701057)                                | Squared length of a short leg between radial endpoints                              | `lcb.tex`, lines 132–140                                                                                           |
| [Giulini](https://arxiv.org/abs/1505.01403)                                  | Sum of sectional curvatures and sign of the time component                          | `Giulini.tex`, lines 527–545, 2245–2263                                                                            |
| [Padmanabhan](https://arxiv.org/abs/gr-qc/0409089)                           | Distinguishing a linear relabeling symmetry from assumptions about a nonlinear law  | `0409089.tex`, lines 110, 219 and surrounding discussion                                                           |
| [Balbus](https://arxiv.org/abs/1604.05974)                                   | Source term, averaging, work and normalization of the transverse wave energy flux   | `1604.05974.tex`, lines 142–167, 220–225                                                                           |
| [Cantiello et al.](https://arxiv.org/abs/1801.06080)                         | Stellar distance to the host and its two errors                                     | `ms_sbf_submit_v5.tex`, line 668, before using any information from the wave                                       |
| [Gourdji et al.](https://arxiv.org/abs/2605.11437)                           | Four epochs and brightness information, fixed distance, no wave likelihood          | `main.tex`, lines 323, 357, 396, 401. We used the electromagnetic interval and excluded the joint cosmology result |
| [Mooley, Anderson and Lu](https://arxiv.org/abs/2210.06568)                  | Earlier inclination interval for the same event                                     | `main.tex`, line 249, 90% interval                                                                                 |
| [Damour, Nagar and Trias](https://arxiv.org/abs/1009.5998)                   | Dominant Fourier amplitude of a nonspinning pair through third post-Newtonian order | `BBHs_DNT_paper.tex`, lines 1121–1145, Equation 42, modulus of the complex expression                              |

We reused the [solar inputs](#falling-probes-light-and-source-strength) and
[detector data, geometry and calibration scales](#three-recordings-of-gw170817).
The numerical tests, the integrated ratio of frequency to amplitude and its
two-band estimator are calculations in these notes. They don't report the
collaboration's inference of distance. Our comparison of measured strain to a
predicted strain with fixed inclination is conditional on the fitting procedure.

### Checking the ten records

We searched INSPIRE-HEP, Crossref, Scholar and DataCite for all ten, arXiv for
all except Bertotti and PubMed for Bertotti, Balbus and Mooley. Scholar returned
no usable record. Crossref was silent for Giulini and DataCite for Cantiello and
Bertotti. The other metadata queries answered. For all nine preprints the arXiv
sources and PDFs worked. The numbered extraction for Giulini ended one line
early. We used the LaTeX. Direct PDF requests to the Oxford archive for Balbus
and A&A for Lambert returned 403. We used the arXiv copies and checked the A&A
article details against the journal's indexed PDF. For Bertotti the initial
retrieval returned only metadata and an abstract. We located the Lorentz
Institute journal copy, confirmed title, byline and DOI, and checked the Greek
symbols and exponent on the image of page 374 against the
[Nature abstract](https://www.nature.com/articles/nature01997). The PDF text
layer mangled them.

We checked the titles, author lists and publication details and kept
[the full entries](../references.bib). In particular we used the published title
and pages 331–335 for Lambert, the journal title for Mooley and the published
spelling of nonspinning for Damour. We checked the pages of
[Brewin](https://users.monash.edu.au/~leo/research/papers/files/lcb98-01.pdf)
and [Padmanabhan](https://repository.ias.ac.in/73126/), corrected the
[Balbus pages](https://pubmed.ncbi.nlm.nih.gov/27698143/) to 11662–11666 and
distinguished Giulini's extended preprint from the
[2014 chapter](https://doi.org/10.1007/978-3-642-41992-8_17). We retained
D'Avanzo as one surname, checked the hyphenated names and protected GW170817,
proper names and the symbol for the expansion rate in titles.

## Which source step arrives?

[The six readings](propagation/six_readings.md) ·
[Pulsar check](propagation/moving_pull.md) ·
[Jupiter](propagation/jupiter_motion.md) · [Reproduction](checks/moving_pull.md)

| Source                                                             | Why we checked it                                                                            | Location                                                                                                                                                                                                                                                                                                                                                                            |
| ------------------------------------------------------------------ | -------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Carlip](https://arxiv.org/abs/gr-qc/9909087)                      | Why absence of an aberration torque alone doesn't give a model-independent propagation speed | [Source](https://arxiv.org/src/gr-qc/9909087), `9909087.tex`, lines 166–170 and the discussion beginning at 346                                                                                                                                                                                                                                                                     |
| [Kopeikin and Schäfer](https://doi.org/10.1103/PhysRevD.60.124002) | Moving-source denominator and reception condition                                            | [Source](https://arxiv.org/src/gr-qc/9902030), `covprd.tex`, lines 307–341                                                                                                                                                                                                                                                                                                          |
| [Fomalont and Kopeikin](https://doi.org/10.1086/378785)            | Jupiter deflection, radial subtraction, reference sources, telescope and hourly positions    | [Source](https://arxiv.org/src/astro-ph/0302294), `Fomalont_deflection.tex`, lines 120–144, 166–175, 183–190, 400–405, 449–469, 491–524 and 772–796. [Journal page 709](https://doi.org/10.1086/378785), Table 1 and Figures 4 and 5. [Preprint Figure 4](https://arxiv.org/pdf/astro-ph/0302294#page=14). Marker and bar commands in `Fomalont_fig5.ps`, lines 419–435 and 526–540 |
| [Kopeikin](https://arxiv.org/abs/astro-ph/0302462)                 | The claim that the velocity effect measures a speed of gravity                               | `ms.tex`, abstract line 21. We record the claim and don't adopt that inference                                                                                                                                                                                                                                                                                                      |
| [Will](https://arxiv.org/abs/astro-ph/0301145)                     | Dependence on velocity and parameterized gravity effects at the order of the experiment      | `ms.tex`, lines 98–100, 937–946 and appendix beginning at 1003                                                                                                                                                                                                                                                                                                                      |

We used the earlier
[Double Pulsar data](#falling-probes-light-and-source-strength) and
[JPL mean satellite elements](https://ssd.jpl.nasa.gov/sats/elem/sep.html). The
two data files for the observing geometry were
[DE440s from NASA NAIF](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp)
and the
[ICRF3 S/X catalog from IERS](https://datacenter.iers.org/products/reference-systems/celestial/icrf3/icrf3sx.txt).
In the latter the rows are 0839+187, 0836+182 and 0851+202. Our script checks
their source file, the ephemeris kernel and the figure digest. The coasting
calculation, delayed-direction period estimate and tests of the residual zero
point are our own comparisons to those data.

For the [ten phase points](checks/moving_pull.md#compare-the-radio-phases) we
checked the plotted scales and caption against the journal page. In
`Fomalont_fig4.ps` the markers and bars are on lines 547–548 through 715–716 and
935–936 through 1103–1104. The curves for the missing effect are on lines
757–761 and 1105–1109. We interpolated the curves. We used
[NRAO's April 2002 station table](https://library.nrao.edu/public/pubs/obsstat/VLBAOS_0204.pdf#page=5)
for the latitude, west longitude and elevation of HN, LA and MK. These are
approximate station locations, sufficient to check the projected delays. The
modeled differences and precision bounds are our calculations.

The metadata searches for the five papers used INSPIRE-HEP, Crossref, DataCite,
Scholar and arXiv. Scholar gave no usable records. Crossref was also silent for
the separate Kopeikin interpretation. The other lookups answered. The arXiv
sources and PDFs worked. The numbered extraction for Kopeikin and Schäfer ended
one line early so we used the full LaTeX. We checked the titles and bylines,
including the journal hyphen in
[arbitrary-moving](https://journals.aps.org/prd/issues/60/12) and the spelling
of Schäfer. We protected Lorentz and Jupiter, checked the journal pages and
retained the interpretation as a separate preprint in the
[BibTeX](../references.bib).

## One collision

[The argument](field/one_collision.md) uses our coasting response and
empty-space Rule. The [algebra and arithmetic](checks/collision.md) use no
empirical fit to choose a spatial coefficient.

| Paper                                                 | What we checked                                                                                                                                                             | Location                                                                                                                                                      |
| ----------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Favata](https://arxiv.org/abs/1003.3486)             | Change in the transverse traceless field of unbound massive particles. Used to check the surviving shear.                                                                   | [Source](https://arxiv.org/src/1003.3486), `favata_amaldi09_arxiv.tex` lines 83–88                                                                            |
| [Singh et al.](https://arxiv.org/abs/2212.09407)      | Definition and order of subtraction, interior model, results $6.9\times10^{-16}$ and $7.7\times10^{-15}$, taking five times the worse result, published $3.9\times10^{-14}$ | [Source](https://arxiv.org/src/2212.09407), `apm2.tex` lines 122–146 and 168–191, [journal abstract](https://doi.org/10.1103/PhysRevLett.131.021401)          |
| [Kreuzer](https://doi.org/10.1103/PhysRev.169.1007)   | Cylinder material, two liquids, extrapolation to neutral buoyancy and fractional result $(1.2\pm4.4)\times10^{-5}$                                                          | Publisher abstract, p. 1007                                                                                                                                   |
| [Rainville et al.](https://doi.org/10.1038/4381096a)  | Silicon and sulphur, comparison of a mass difference and photon energy, sign and combined uncertainty                                                                       | Publisher abstract, p. 1096, also [PubMed](https://pubmed.ncbi.nlm.nih.gov/16371997/)                                                                         |
| [Weinberg](https://doi.org/10.1103/PhysRev.135.B1049) | Historical attribution and the assumptions named in the abstract                                                                                                            | First page B1049, also [reproduced on slide 8](https://indico.global/event/13383/contributions/118242/attachments/54701/105054/StevenWeinbergIran.pdf#page=8) |

Paperclip provided complete numbered text for Favata and Singh. Their LaTeX and
PDF copies worked as well. For the other three the automatic search found no
confirmed full PDF. We checked the two experimental abstracts in the publishers'
HTML, the printed Kreuzer result and Rainville's neutron capture description.
The Nature PDF request also gave HTML. The APS full-text API didn't return the
Weinberg paper. We checked its opening page and the OpenAlex abstract, without
claiming to have verified the full scattering proof.

Crossref answered for all five. INSPIRE-HEP answered except for Rainville.
Scholar gave no usable records. DataCite answered for the two arXiv papers only.
We also used arXiv for both and PubMed for Singh and Rainville. In the
[bibliography](../references.bib) we checked the titles, bylines, article
numbers and pages, including Kessler Jr., the two formulas in titles and
Weinberg's B page numbers. The
[atomic inputs](checks/collision.md#the-cylinder-and-the-moon) are independent
NIST data. Neither the isotope extrema nor the seven-view calculation are
results reported by the experimental papers.

## One moving step

The [doubling calculation](propagation/twice_the_track.md) and
[the contributions of the ends](field/empty_at_every_mark.md) follow from the
hypotheses in those notes. The first two references are for context on
preserving constraints in discrete updates. See the
[experimental comparisons](field/fast_source.md) and
[the measured numbers and code](checks/track.md).

| Paper                                                                 | What we checked                                                                                                         | Location                                                                                                                                    |
| --------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| [Di Bartolo, Gambini and Pullin](https://arxiv.org/abs/gr-qc/0404052) | Discrete preservation of constraints in gravity linearized about flat space                                             | [Source](https://arxiv.org/src/gr-qc/0404052), `0404052.tex` lines 27–46                                                                    |
| [Meier](https://arxiv.org/abs/astro-ph/0312052)                       | Commuting derivatives, caveat on truncation in general coordinates                                                      | [Source](https://arxiv.org/src/astro-ph/0312052), `Meier5.tex` lines 86–104                                                                 |
| [Champion](https://doi.org/10.1098/rspa.1932.0108)                    | Inferred incident speeds, one scattering angle and the opening with its uncertainty for each event                      | pp. 632–636, especially Table I, p. 634 and the exception on p. 636. The plates interrupt the pagination.                                   |
| [Bertozzi](https://doi.org/10.1119/1.1970770)                         | Two timed speeds, flight length, absolute error, first meter of acceleration, two calorimeter readings for equal charge | [University scan](https://portal.tpu.ru/SHARED/s/SHUROLE/Education/ETO/FAQ/Bertozzi_experiment.pdf), Fig. 3 and text on p. 553, pp. 554–555 |
| [Dally](https://doi.org/10.1103/PhysRev.123.1840)                     | Different observable. The measured differential cross section doesn't supply the pairs of track angles used here.       | Publisher abstract only. Excluded from the angle calculation.                                                                               |
| [Braun et al.](https://arxiv.org/abs/2504.10942)                      | Proposed experiment, straight-beam approximation, circulating power and predicted signal                                | [Source](https://arxiv.org/src/2504.10942), `arxiveVersion.tex` lines 83–89, 96–103, 118–123                                                |

For the three arXiv papers INSPIRE-HEP, DataCite and arXiv answered. Crossref
answered for both published papers. We checked the complete LaTeX and PDF
sources. Paperclip had all the numbered text except for the end of Meier (252 of
257 lines). For the three older experiments Crossref answered, INSPIRE-HEP and
DataCite did not. Scholar supplied no usable records on any of the six. The
Royal Society PDF request gave a 403. We used the original
[scan via OpenAlex](https://content.openalex.org/works/W2114411880.pdf) and
checked every row visually because the character recognition misread several
decimal points and uncertainties. The first search for Bertozzi and Dally
returned no confirmed PDFs. We found Bertozzi's paper at Tomsk Polytechnic
University and read the page images directly. We used Dally's published abstract
solely to check scope.

In the [bibliography](../references.bib) we checked names and titles, the Roman
numeral in Meier, the beta in Champion and the original spelling of the energy
unit in Dally. We kept the accelerator proposal as a preprint. No electron track
measurement or heat measurement has been entered as a measurement of a beam's
gravity.

## Two sources

[Which source](paths/which_source.md) · [The four readings](paths/one_pair.md) ·
[The delay](paths/before_a_reply.md) · [Three paths](paths/third_path.md) ·
[The atom as a source](paths/a_fresh_copy.md)

| Source                                                                               | What we read                                                                                                                                                                                                                |
| ------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Page and Geilker](https://doi.org/10.1103/PhysRevLett.47.979)                       | [Scan](https://bpfoundations.org/plans/page1981.pdf), pp. 979–982. Geometry at the bottom of 980, decisions, procedure, mean period and ten shifts on 981. Checked the signs and Greek letters visually.                    |
| [Bose et al.](https://doi.org/10.1103/PhysRevLett.119.240401)                        | [Source](https://arxiv.org/src/1707.06050), `Gravity-Entangling-July-2017-19-ArXiv.tex`, lines 119–129 and 172–177. Pair phases, gap, mass, hold and close approach.                                                        |
| [Marletto and Vedral](https://doi.org/10.1103/PhysRevLett.119.240402)                | [Source](https://arxiv.org/src/1707.06036), `two-masses-edited-arxiv.tex`, lines 70–77. Independent two-mass proposal.                                                                                                      |
| [Simidzija, Jonsson and Martín-Martínez](https://doi.org/10.1103/PhysRevD.97.125002) | [Source](https://arxiv.org/src/1803.11214), `antideltaibility_main.tex`, lines 251–283. Single interaction generated by a product, spectral decomposition and entanglement breaking.                                        |
| [Simidzija et al.](https://doi.org/10.1103/PhysRevD.101.036014)                      | [Source](https://arxiv.org/src/1908.07523), `main.tex`, lines 337–397. Capacity argument for transmission through a scalar field.                                                                                           |
| [Sugiyama, Matsumura and Yamamoto](https://doi.org/10.1103/PhysRevD.108.105019)      | [Source](https://arxiv.org/src/2308.03093), `manuscript_editedv2.tex`, lines 36–47, 100–112 and 534–549. Causal geometry and conclusions for a field model.                                                                 |
| [Hanif et al.](https://doi.org/10.1103/PhysRevLett.133.180201)                       | [Source](https://arxiv.org/src/2307.08133), `NonclassicalityGravity_Final.tex`, lines 91–97 and 112. Source disturbance proposal.                                                                                           |
| [Feng and Vedral](https://arxiv.org/abs/2611.12229v3)                                | [Source](https://arxiv.org/src/2611.12229v3), `mian_NS2.0.tex`, lines 30–34 and 549–620. Passive phases and the cost of feedback. Preprint dated December 17, 2026 for this version.                                        |
| [Panda et al.](https://doi.org/10.1038/s41567-024-02518-9)                           | [Manuscript](https://arxiv.org/pdf/2210.07289), Figure 2, Equations 1 and 3, Extended Data Table 1 and reference 43. Lattice spacing, recoil, maximum contrast, reported errors and the change of apparatus for 70 seconds. |
| [Kovachy et al.](https://doi.org/10.1038/nature16155)                                | [Publisher abstract](https://www.nature.com/articles/nature16155), maximum separation and reported contrast only.                                                                                                           |

Page and Geilker, the cesium holds and the half-meter separation are
experiments. The [pair checks](checks/pair.md) use recorded shifts in the first
case and proposed settings in the coherent two-source case. The
[eight refits](checks/minute.md) use the first field of each data row in
[the updated Figure 2 file](https://zenodo.org/records/15227841/files/Fig2%20-%20new.csv).
Both this and
[the earlier file](https://zenodo.org/records/7187202/files/Fig2.csv) match
their Zenodo checksums. The web preview couldn't open the newer record. We used
the Zenodo API, compared the two releases and obtained the files directly.

INSPIRE-HEP returned all ten records. Crossref returned all but Feng and Vedral,
DataCite all but Page and Geilker, Kovachy and Hanif. The arXiv lookup supplied
metadata on six of eight preprints, missing Marletto and Vedral and Feng and
Vedral. PubMed supplied records for Bose, Marletto and Vedral, Hanif and
Kovachy. Scholar returned no usable records. The first search gave no matched
PDF for the two older experiments by Page and Geilker and by Kovachy. We found
the original scan for the first and used the journal abstract for the second.
One PDF request for Bose returned HTML and one for Hanif gave a 403. We obtained
the preprints and sources. The numbered text lacked one line each for Bose and
Marletto and Vedral and two and three lines respectively for the Simidzija
papers. We checked the TeX directly. Panda's submission was PDF only.

We checked the titles, bylines, dates and identifiers in the
[bibliography](../references.bib). The two 2017 Letters use their published
titles, which differ from the preprints. The verification concerns the
statements identified above. The one-way bound, the three-path checks and the
proposed emission Rule are calculated separately in these notes.

## Pulse shape

[Triangle and exponent](stars/pulse_shape.md) ·
[Files, code and fit assumptions](checks/pulse_shape.md)

| Source                                                                     | Location and use                                                                                                                                                                                                                                           |
| -------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Freire and Wex](https://academic.oup.com/mnras/article/409/1/199/1023583) | Equation 9 and the expansion below it. Checked the small-eccentricity logarithm against the PDF and the harmonic form on lines 45 and 54 of the numbered text.                                                                                             |
| [Demorest et al.](https://www.nature.com/articles/nature09466)             | [Preprint source](https://arxiv.org/src/1010.5788), `1614-nature-letter.tex`, lines 57–61. The strong signal in J1614. We used later arrivals.                                                                                                             |
| [Luo et al.](https://arxiv.org/abs/2012.00074)                             | `PINT_paper_draft_AAS_v1.tex`, lines 643–645. Simultaneous timing and dispersion fits. We checked `Phi`, `delayI`, `delayS` and `ELL1delay` in the installed [PINT 1.1.8](https://pypi.org/project/pint-pulsar/1.1.8/) file `ELL1_model.py`.               |
| [Alam et al.](https://arxiv.org/abs/2005.06495)                            | `text/sec_wb_likelihood.tex`, line 96, and `text/figset_summary.tex`, lines 106–108. The older wideband observations of J1614 and the joint likelihood.                                                                                                    |
| [Fonseca et al.](https://arxiv.org/abs/2104.00880)                         | `main.tex`, lines 63, 89 and 108. GBT and CHIME measurements of J0740. We used the PINT example with the 3-day dispersion model.                                                                                                                           |
| [Agazie et al.](https://arxiv.org/abs/2306.16217)                          | `sec_abstract.tex`, line 3, and `sec_timing.tex`, lines 44–72. [15-year release](https://zenodo.org/records/8104459), timing archive 1.0.1. We checked the archive against the supplied MD5 and used the paired wideband files for J1614, J0740 and J1909. |
| [Rafikov and Lai](https://arxiv.org/abs/astro-ph/0512417)                  | `ms.tex`, lines 747–763. Direction and size of the leading displacement of the delay peak in emission phase. We also included the conversion to the arrival angle used in the software.                                                                    |

The seven exact lookups went through INSPIRE-HEP, Scholar, Crossref, DataCite
and arXiv in that order. Scholar supplied no record. The others returned
metadata, as did PubMed for Demorest. Paperclip supplied the abstracts. Its
numbered text was complete for all but Luo (345 of 348 lines). We checked the
original TeX in that case. All seven PDFs were available. The Freire submission
contained only a PDF. All the others included TeX. Those texts settled the
claims without further full-text searches. A direct web preview failed for
Zenodo and for a versioned GitHub code URL. We checked the actual downloaded
files and installed code, plus the
[public module listing](https://nanograv-pint.readthedocs.io/en/latest/_modules/pint/models/stand_alone_psr_binaries/ELL1_model.html).
The fitted powers and tests on later dates are our calculations.

We proofread the [seven records](../references.bib) against the bylines and
titles. We compared the full lists of 16, 100, 70 and 45 authors for Luo,
Agazie, Alam and Fonseca with the PDF title pages, ignoring typography,
affiliations and punctuation in the comparison. We repaired the surname field
for T. Joseph W. Lazio in both NANOGrav entries. We used issue dates for the two
NANOGrav releases and Fonseca, protected the pulsar designation and Shapiro's
name, and used the final journal titles for Freire and Demorest, the journal
page range for Freire and the shorter Nature byline initials for Demorest. No
accent needed to be supplied from memory. The astronomical clock corrections are
versioned separately from the data. The check records the file fingerprints.

## Moving receivers and finite comparisons

For
[phases containing logarithms](paths/finite_phases.md#when-the-phase-contains-a-logarithm)
we needed the statements of two results.

- [Dasgupta](https://arxiv.org/abs/2303.02037),
  [source](https://arxiv.org/src/2303.02037), `2303.02037.tex`, lines 260–271.
  The theorem attributed to Baker on line 268 applies to complex logarithms. The
  exposition says explicitly that the proof it will give is of a slightly weaker
  theorem.
- [Baker, part III](https://www.cambridge.org/core/journals/mathematika/article/abs/linear-forms-in-the-logarithms-of-algebraic-numbers-iii/C3A7D8C6F454E237D6A3FBAD8DBD006D).
  The publisher's extract states the transcendence result in its first
  paragraph. We checked the extract and the page metadata (lines 116–130,
  including `citation_abstract`). We did not inspect the proof.

Both lookups tried INSPIRE-HEP, Scholar, Crossref and DataCite in that order.
The first two returned neither record. Crossref returned both. DataCite and
arXiv supplied Dasgupta. Paperclip had the abstract and 704 of 704 numbered
lines for that article. We checked the original TeX and PDF. For Baker there was
no arXiv record or confirmed PDF. The journal listing and Cambridge's text
settled the citation and the statement we needed, so we stopped there.

We checked the titles and bylines in [both records](../references.bib), joined a
broken title line, protected the names Baker and Waldschmidt–Masser and the part
numbers, and kept A. Baker's printed initial, DOI and pages 220–228. The phase
comparison is our application of the two results.

## Outgoing records

For
[the phase before a reply](paths/before_a_reply.md#what-could-keep-the-record)
and
[the quiet hold](paths/a_fresh_copy.md#what-if-only-the-outgoing-wave-keeps-a-record)
we checked these sources.

- [Sorkin](https://arxiv.org/abs/1107.0698), `1107.0698.tex`, lines 991–1007 and
  1054–1063. The positive part of the Hermitian matrix built from the skew
  response.
- [Danielson, Satishchandran and Wald](https://arxiv.org/abs/2112.10798),
  `arXiv_reupload.tex`, lines 424–453 and sections II–III. The overlap of the
  outgoing states after recombination. They explain this first for
  electromagnetic radiation and also consider gravity.
- [Matsui on matter waves](https://arxiv.org/abs/2607.20867), `manuscript.tex`,
  lines 383–400 and 456–508. The vacuum exponent, the quadrupole coefficient and
  the requirement to include the apparatus. Our bound on two separated windows
  uses the leading approximation in that paper.
- [Matsui on the response](https://arxiv.org/abs/2610.25994), `main.tex`, lines
  59–80, 290 and 368–397. Pairing the difference with the response to the
  average, the distinction between pairwise and joint consistency, and the
  relation to radiated energy.

The exact lookups tried INSPIRE-HEP, Scholar, Crossref, DataCite and arXiv.
Scholar supplied no usable metadata and Crossref had no match for the
matter-wave preprint. The other lookups returned records. Paperclip supplied the
abstracts and complete numbered texts of 169, 137, 297 and 303 lines
respectively. We checked the original TeX. PDFs were available for all four, and
the TeX settled the equations without further searches.

We checked the [four citations](../references.bib) against the bylines and
titles, including Sorkin's last initial and title capitalization, protected
Newton's name and kept the July preprint as a preprint.
[Crossref's record](https://api.crossref.org/works/10.1016/j.physletb.2026.141269)
created on December 15, 2026 gives a January 2027 print issue for the October
preprint. Our source for the equations is the preprint.

For [Panda and colleagues](https://arxiv.org/pdf/2210.07289) see
[the earlier verification](#two-sources). We also checked the text of the PDF in
layout order, lines 62–92 and 138–144 for the opening and the scans, lines
212–241 for temperature and tilt, and lines 534–540 for trap loading. The Zenodo
DOI didn't open in the browser preview. We used the
[downloaded tables with their recorded checksums](checks/minute.md). The finite
row test, bounded-record obstruction, two-window inequality and numerical
comparisons with the scans are our calculations.

The [finite pulse update](checks/wave_records.md) uses the finite differences
from [the orbit](checks/reaction.md) and the overlap test above. Hutchison's
[Paper IV](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/04_planck_to_hubble/planck_to_hubble_full.tex#L1340-L1374)
discusses the information in a traveling shell for a radial wave and the
separate assumption of a joint phase. Our quadrupole application, minimum over
all starting dates, and
[comparison at an unknown frequency](checks/minute.md#compare-the-scans-at-any-common-frequency)
are additional proposals. The latter uses all twenty entries of the scans at
5.11 and 15.05 seconds from the same Panda data, with a second error model using
the third column. [WaveRecords.lean](../checks/WaveRecords.lean) checks the
indicated finite identities. The exact comparison with rational turns uses the
[same result on exponentials](#the-phase-of-free-fall).

## A changing strength

For the
[reciprocal sum](strength/source_strength.md#could-the-rest-of-the-universe-set-the-strength)
we used the following sources.

- [Unzicker](https://arxiv.org/abs/0708.3518), `0708.3518.tex`, lines 285–301.
  The equation on line 293 and the author's attribution to Sciama. We tested our
  own two choices of which bodies to include.
- [Biskupek, Müller and Torre](https://arxiv.org/abs/2012.12032),
  `LLR_arXiv.tex`, lines 248–283. The reference epoch is the start of lunar
  ranging. With separate fits they give $(-5.0\pm9.6)\times10^{-15}$ per year.
  We used the joint fit on line 279. The two derivative estimates have a 70
  percent correlation. Their discussion also reports holding lunar core rotation
  inputs fixed because of strong correlations.
- [Pitjeva et al.](https://arxiv.org/abs/2201.09804), `main.tex`, lines
  618–636, 705. The planetary solution constrains the change of the Sun's
  gravitational parameter. The separate estimate for $G$ includes assumptions
  about radiation, solar wind and infalling material.

All three lookups tried INSPIRE-HEP, Scholar, Crossref, DataCite and arXiv.
Scholar gave no usable record. Crossref missed the identifier originally
supplied for Unzicker. The other searches returned metadata. Paperclip supplied
abstracts and complete numbered text (169, 98 and 116 lines respectively). We
used the original TeX. For the lunar paper we also had the publisher PDF. Direct
publisher PDF requests for the other two gave HTTP 403 and their arXiv PDFs were
available. The planetary journal page also returned 403. We checked the
citations against the three title pages and TeX.

For [the bibliography](../references.bib) we kept Müller's accents, escaped the
planetary journal's ampersand and used C. C. Turygin as in the manuscript and
[the publisher metadata](https://api.crossref.org/works/10.1051/0004-6361/202039893).
Some other citations give S. S. We protected proper names and used the
[Wiley citation](https://onlinelibrary.wiley.com/doi/abs/10.1002/andp.20095210108)
for Unzicker, checked against
[Crossref for that DOI](https://api.crossref.org/works/10.1002/andp.20095210108).
The
[older contents list](https://myweb.rz.uni-augsburg.de/~eckern/adp/contents/contents-2009/1-09.html)
uses volume 18 and DOI 10.1002/andp.200810335. The current record uses volume
521 and DOI 10.1002/andp.20095210108 for the same article.

The [two scale bounds](checks/supernovae.md#can-the-background-set-the-strength)
are our calculations using the
[same distance sources](#galaxy-profiles-expansion-and-stellar-distances).

## Venus and Mars

[The screening test](early_rules/existing_experiments.md#can-one-planet-screen-another)
uses [seven exposures](early_rules/orbital_checks.md#reading-the-planets) from
[NASA's SECCHI archive](https://stereo-ssc.nascom.nasa.gov/pub/ins_data/secchi/secchi_hi/L2/a/img/hi_1/).
Save each under its linked name in `data/`. These are STEREO-A HI-1 Level 2
files with the eleven-day background. See the
[UKSSDC processing description](https://www.ukssdc.ac.uk/solar/stereo/documentation/HI_processing.html)
for the background and star fit, and
[NASA's spacecraft coordinate descriptions](https://sohowww.nascom.nasa.gov/solarsoft/stereo/gen/documentation/stereo_spice.pdf#page=5)
for HAE. The reference range calculation interprets the onboard position fields
using the J2000 ecliptic.

| Image                                                                                                                                                    | SHA-256                                                            |
| -------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------ |
| [20080817_000901_24h1A_br11.fts](https://stereo-ssc.nascom.nasa.gov/pub/ins_data/secchi/secchi_hi/L2/a/img/hi_1/20080817/20080817_000901_24h1A_br11.fts) | `d469a2ca8fe8cae68867dd4e6c66811a02b614994035354105f03d6d028e548c` |
| [20080826_000901_24h1A_br11.fts](https://stereo-ssc.nascom.nasa.gov/pub/ins_data/secchi/secchi_hi/L2/a/img/hi_1/20080826/20080826_000901_24h1A_br11.fts) | `92c815f1583e69f9e956e83e2aab41df450a04dde9f6406b3ee1282f621aa519` |
| [20080904_000901_24h1A_br11.fts](https://stereo-ssc.nascom.nasa.gov/pub/ins_data/secchi/secchi_hi/L2/a/img/hi_1/20080904/20080904_000901_24h1A_br11.fts) | `aee950f705549d97adaada5f3c162e0b4123daad6b570063fcad68b78f40d939` |
| [20080818_000901_24h1A_br11.fts](https://stereo-ssc.nascom.nasa.gov/pub/ins_data/secchi/secchi_hi/L2/a/img/hi_1/20080818/20080818_000901_24h1A_br11.fts) | `bf2549003e73ddbc5f5616d6ef2660ef46aae888c2bd8263ea3edb39d0d39dc4` |
| [20080827_000901_24h1A_br11.fts](https://stereo-ssc.nascom.nasa.gov/pub/ins_data/secchi/secchi_hi/L2/a/img/hi_1/20080827/20080827_000901_24h1A_br11.fts) | `0e9002f925420c501d4f3bd0cf1f71bc65f6b845747d453b80488ab561663d5f` |
| [20080905_000901_24h1A_br11.fts](https://stereo-ssc.nascom.nasa.gov/pub/ins_data/secchi/secchi_hi/L2/a/img/hi_1/20080905/20080905_000901_24h1A_br11.fts) | `b20db4873a8b37b3d7c5654409fae72e904db72fe51f8cf6f4f38981de8c8800` |
| [20080826_120901_24h1A_br11.fts](https://stereo-ssc.nascom.nasa.gov/pub/ins_data/secchi/secchi_hi/L2/a/img/hi_1/20080826/20080826_120901_24h1A_br11.fts) | `2d516151fe180cd7c9692ff3a0f68e11ea6120829827314777a2d8bfa96edb75` |

Use the
[DE440s file](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp)
in `data/`. We used the same copy as for [Jupiter](#which-source-step-arrives).
For stars save the
[VizieR query](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/239/hip_main&-out=HIP,Vmag,RAICRS,DEICRS,pmRA,pmDE&Vmag=%3C7&-out.max=unlimited&-sort=HIP)
as `data/hipast`. It uses the
[Hipparcos Main Catalogue](https://cdsarc.cds.unistra.fr/viz-bin/ReadMe/I/239?format=html&tex=true)
from ESA, magnitude below seven. We used the Harvard service after the
Strasbourg requests returned 404. The query response includes a date and has
15,397 rows with complete numerical data. The
[data check](early_rules/orbital_checks.md#reproduce-the-image-comparison)
advances the positions from epoch 1991.25 with the listed proper motions.

[Park et al. (2021)](https://doi.org/10.3847/1538-3881/abd414), abstract and
Table 3, describe the orbit fit. It included 2,158 Venus Express ranges over
2006–2014 and 8,751 Mars Express ranges over 2005–2020. The periods
include 2008. We have no count of ranges at the specific times of these
exposures. We use the paper to identify what went into the ephemeris, with no
claim of an independent reconstruction of the ranging data.

Crossref returned the citation. INSPIRE, DataCite and Scholar supplied no usable
alternative. We checked the publisher's
[article](https://iopscience.iop.org/article/10.3847/1538-3881/abd414) and PDF.
The four authors, title, DOI and article number agree with the first page. The
[entry](../references.bib) uses the February online publication date for the
March issue.

## Comparing a source at four radii

The [sphere comparison](field/small_squares.md#four-radii-and-one-source),
[Galileo check](stars/solar_and_laboratory.md#a-satellite-on-an-ellipse) and
[electron calculation](strength/source_strength.md#could-an-electron-and-the-expansion-rate-give-us-the-strength)
use three of Luke Hutchison's author manuscripts. We checked the
[repository at 8e99584](https://github.com/lukehutch/gr-qc/tree/8e9958439c13f6d27b6e35a90c4f3454bb8612cd)
against the full TeX files. We found no matching journal records in INSPIRE or
the Crossref results. One Crossref request was rate limited.

- [Paper I](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/01_spectral_gradient_mechanics/sgm_full.tex#L1128-L1140)
  and
  [the scope of the response law](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/01_spectral_gradient_mechanics/sgm_full.tex#L1358)
  give Hamilton's equations with prescribed fields.
- [Paper III](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/03_dynamical_fields/dynamical_fields_full.tex#L762)
  identifies the remaining empirical strength input.
- [Paper IV](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/04_planck_to_hubble/planck_to_hubble_full.tex#L188-L217)
  uses an area per cell, a rate equation and a match to the exterior radius. Our
  finite argument uses a new scaling assumption. For the separate cosmological
  test see
  [H1a](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/04_planck_to_hubble/planck_to_hubble_full.tex#L615-L650),
  [the epoch restriction](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/04_planck_to_hubble/planck_to_hubble_full.tex#L1034)
  and
  [the conditional theorem statement](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/04_planck_to_hubble/lean/PlanckToHubble/HorizonThermodynamics.lean#L800-L823).
  We read the hypotheses in the Lean sources. We ran
  [our own check](../checks/Shell.lean) of the finite equations.

[Delva et al.](https://arxiv.org/abs/1812.03711) give the satellite selection,
orbit and time convention, potentials, daily fit and uncertainties in
`syrte_great_PRL_v5.tex` lines 146–271. Figure 4 on page 4 uses the file
`fig3.pdf`. We checked the plot against two ESA predictions in the
[EUROLAS archive](https://edc.dgfi.tum.de/pub/slr/cpf_predicts/2016/galileo201)
and a second satellite. The GFZ reprocessed products checked for the same dates
omit the two eccentric satellites. The
[calculation](checks/whole_step.md#reproduce-the-comparison-with-the-graph) uses
only the ESA files. [Herrmann et al.](https://arxiv.org/abs/1812.09161) give the
periodic term, preprocessing, choice of maser and two different multipliers in
`Manuscript_arXiv.tex` lines 41–63, 88–106 and 170–176. Use the APS titles. Both
papers have Crossref, PubMed and INSPIRE records.

[CODATA](https://arxiv.org/abs/2409.03787), `submission.tex` line 6366, gives
the classical electron radius.
[Dhawan et al.](https://arxiv.org/abs/2612.05932), `sample701.tex` lines 296,
1099 and 1141, report the supernova result, the overlap test and the sources of
uncertainty. We restored the full author list from lines 217–267. We checked
INSPIRE and DataCite and read the authors' preprint.
[Jang et al.](https://arxiv.org/abs/2612.05933) supply its red-giant distances.
Count this result once.

The
[test at successive marks](cosmology/expansion.md#could-the-expansion-set-the-strength-at-each-present)
extends H1a beyond the epoch specified in Paper IV. We use the
[same DESI DR2 files](checks/distances.md#read-the-desi-measurements) with their
published covariance. The
[calculation](checks/distances.md#allow-either-sign-of-curvature) uses the
volume distance at 0.295 for the flat test only. It uses the transverse distance
at 0.510 for the curvature test instead.
[ExpansionRate.lean](../checks/ExpansionRate.lean) checks the finite argument
under the proposed assumptions on splitting a change and scaling the rates.

For
[changing material clocks](cosmology/expansion.md#could-the-atoms-be-changing),
[Paper IV](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/04_planck_to_hubble/planck_to_hubble_full.tex#L1047-L1082)
gives the common scaling, free momentum and factor of two in the drift. See also
the
[compensating change](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/04_planck_to_hubble/planck_to_hubble_full.tex#L1160-L1162)
and
[the Lean statement](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/04_planck_to_hubble/lean/PlanckToHubble/CosmologyAndRadiative.lean#L958-L1004).
Our [three-mark calculation](checks/distances.md#the-pull-over-three-marks) uses
two means on the links. For the local test we used the
[planetary and lunar analyses](#a-changing-strength) above.
[The slower interval](checks/distances.md#test-for-a-slower-interval) uses the
same DESI likelihood as the expansion test. The fit using angles alone takes the
transverse submatrix of the published covariance.

For the [three-volume test](strength/source_strength.md#three-volumes), Paper IV
line 1034 also considers replacing the present rate by the asymptotic one at a
specified matter fraction. Our
[refit](checks/supernovae.md#can-the-fixed-part-of-the-expansion-set-the-strength)
lets the fraction vary and uses the calibrated Pantheon+ selection and DESI DR2
files documented above. Dhawan et al. lines 834–857 and 1129–1130 give the
low-redshift expansion and its sensitivity test. We use their result for scale
only in this comparison. [Volume.lean](../checks/Volume.lean) checks the
recurrence, contraction and uniqueness under continuity for a fixed coefficient.
It assumes the recurrence and the constancy of the answer.

## Counting electrons

For
[the strength hypothesis](strength/source_strength.md#count-electrons-instead-of-measuring-the-size-of-the-universe)
see [Peng](https://arxiv.org/abs/gr-qc/0405002), `manuscript.tex` lines 59–66,
for the historical orders of magnitude.
[CODATA](https://arxiv.org/abs/2409.03787), `submission.tex` lines 6293, 6329,
6348 and 6419, gives the conversion inputs. The
[executable test and sensitivity checks](checks/supernovae.md#how-many-electrons-fit-the-radio-data)
keep the original scoring procedure separate from subsequent sample decisions.

| Source                                                                                                                                           | What we checked in the text                                                                                                                                                                                                        |
| ------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Macquart](https://arxiv.org/abs/2005.13161), [Connor](https://arxiv.org/abs/2409.16952)                                                         | `CosmicDMarxiv.tex` line 319 and `main.tex` lines 252, 478–485, 1076 and 1123. Dispersion weights, Galactic subtraction choices and exploratory file.                                                                              |
| [Caleb](https://doi.org/10.1126/science.adz2675), [Lei](https://arxiv.org/abs/2612.16024)                                                        | `science_template.tex` lines 68 and 107 for the withheld distant burst. Lei's `main.tex` lines 67, 140–153 and 465–619 for exclusions, Galactic model and every candidate row.                                                     |
| [Wang et al.](https://arxiv.org/abs/2611.25312), [Ocker and Cordes](https://arxiv.org/abs/2602.11838), [Zhuge](https://arxiv.org/abs/2508.05161) | `SM_data.tex` lines 92–114 and 122–303, NE2025 and the alternate model columns in `main_final.tex` from line 597.                                                                                                                  |
| [CHIME/FRB](https://arxiv.org/abs/2502.11217), [Jia](https://arxiv.org/abs/2510.09463)                                                           | `main.tex` lines 478 and 531, `sample_full.tex`, `sample_gold.tex`, `redshifts_table.tex` and `gdmhost3.tex` line 321 for the two repeated sightlines and seven insecure host assignments.                                         |
| [Law](https://arxiv.org/abs/2007.02155), [Wang and Fang](https://arxiv.org/abs/2611.31805)                                                       | `main.tex` line 327 describes photometric redshifts. `sample701.tex` lines 761, 831, 841 and 845 repeat catalog values. Repetition alone cannot verify a spectrum.                                                                 |
| [Keane](https://arxiv.org/abs/1602.07477), [Williams and Berger](https://arxiv.org/abs/1602.08434), [Hanmer](https://arxiv.org/abs/2502.10153)   | `paper.tex` lines 474–481 for the proposed galaxy, the Williams abstract on variability and `Text.tex` lines 153, 266 and 504 on the close pair.                                                                                   |
| [Pastor-Marazuela](https://arxiv.org/abs/2507.05982), [Dong](https://arxiv.org/abs/2609.28629), [Dial](https://arxiv.org/abs/2607.00505)         | `main.tex` line 183, `main_reorg.tex` lines 115 and 155, `Sections/Section2.tex` line 170. MeerKAT spectra, dwarf selection and a repeating source.                                                                                |
| [Hussaini](https://arxiv.org/abs/2506.04186), [Verdi](https://arxiv.org/abs/2609.30616)                                                          | `main.tex` line 122 and the two foreground statistics, `verdi2025.tex` line 333 for the host and scattering correlation. Evidence for intervening gas and varied environments, with no absolute limit on the gas near each source. |

Seven uncertain redshifts are present in
[release v2.3](https://raw.githubusercontent.com/FRBs/FRB/v2.3/frb/data/FRBs/FRBs_base.csv)
but those associations are absent from the CHIME spectroscopy table. The
[updated catalog](https://raw.githubusercontent.com/FRBs/FRB/95501a20e566fbeeb0638861e3ead16ddae9eeb9/frb/data/FRBs/FRBs_base.csv)
leaves those redshifts blank. For the eighth, 20181119A, we couldn't verify the
reported association from the cited release. The first version of the test left
these eligibility decisions to inspection of the sources.

We checked arXiv files and the available INSPIRE, Crossref and DataCite records.
Scholar returned no records. We corrected the order of Peng's name, the CHIME
collaboration byline, the preprint author lists and issue dates. For Caleb, the
final title, year and byline in
[Crossref](https://api.crossref.org/works/10.1126/science.adz2675) and
[the indexed article](https://pubmed.ncbi.nlm.nih.gov/42848911/) differ from the
entries for the preprint. We used the November 2026 issue.

## Balance of two moving bodies

[The pair at a mark](propagation/twice_the_track.md#both-bodies-move) ·
[Calculations](checks/track.md#both-bodies-move)

These are comparisons with analytic solutions in general relativity. The first
post-Minkowskian approximation retains the terms linear in gravitational
strength even at high speeds. We use it for two bodies without spin and do not
count these comparisons as experiments.

- [Blanchet and Fokas](https://arxiv.org/abs/1806.08347),
  [source](https://arxiv.org/src/1806.08347v1) `two-body-relat.tex`, lines
  189–193, 268–285 and 848–861. We compared the two ordered contributions to
  energy and momentum in harmonic coordinates, and the transverse impulse. Their
  $\epsilon_{12}$ is our $q/\sqrt{s_1s_2}$. We take $\chi$ as the common
  strength factor in phase and ruler units. Matching coefficients doesn't set
  its value.
- [Ledvinka, Schäfer and Bičák](https://arxiv.org/abs/0807.0214),
  [source](https://arxiv.org/src/0807.0214v1) `0807.0214.tex`, lines 472–495.
  They calculate the complete encounter in the frame of zero total free
  momentum. With $p=e_1|v_1|=e_2|v_2|$ for opposite motions, substitute
  $q=1+p^2/(e_1e_2)$ and $\sqrt\delta=p(1/e_1+1/e_2)$ in our impulse. This gives
  the three terms in their bracket. The coordinates and canonical momenta during
  the pass needn't coincide.
- [Gralla and Lobo](https://arxiv.org/abs/2110.08681),
  [updated source](https://arxiv.org/src/2110.08681v2) `2pmscattering.tex`,
  lines 781–809. We checked the incoming and outgoing longitudinal first moments
  of the bodies at first order. The later transverse terms aren't part of our
  comparison.
- [Bini and Damour](https://arxiv.org/abs/2211.06340), Appendix D,
  [source](https://arxiv.org/src/2211.06340v1) `RR_PM_11112022.tex`, lines
  1260–1307. The angular momentum of the interaction can remain finite even at
  the ends of a pass. We use their qualitative cancellation. In this version
  line 1288 displays a second power of $G$ in a first-order discussion. Lines
  1293–1303 also equate a ratio of inverse Lorentz factors with a ratio of
  energies, which would require a mass factor for unequal bodies. The numerical
  comparison uses Gralla and Lobo instead.

For the [four entries](../references.bib) we checked titles and bylines in the
manuscripts. The lookups consulted INSPIRE, Crossref, DataCite and arXiv, also
PubMed for Ledvinka and colleagues. Scholar gave no result.

## Balance through a turn

[Four pairs of ends](field/empty_at_every_mark.md#four-pairs-of-ends) ·
[Two collisions](checks/track.md#two-collisions) ·
[Wave comparison](waves/wave_power.md#when-two-turns-send-out-waves)

- [Friedman and Uryū](https://arxiv.org/abs/gr-qc/0510002),
  [source](https://arxiv.org/src/gr-qc/0510002v2) `toy.tex`, lines 172–183 and
  the momentum expression starting at 545. Their two actions use the half sum of
  the advanced and retarded responses. Our calculation of the exchange at a mark
  uses only the records available then. We didn't obtain the four-end formula
  from those actions.
- The wave calculation combines the
  [ordinary memory of moving sources](field/what_the_tracks_require.md#check-the-part-that-can-remain)
  with the
  [work relation](waves/wave_power.md#the-work-done-by-changing-the-comparison).
  The two-front comparison is ours. We have no experimental measurement of the
  separate terms of that example.
- [Mitman, Isi and Farr](https://arxiv.org/abs/2605.27500v2),
  [source](https://arxiv.org/src/2605.27500v2) `paper.tex`, lines 115, 285–287,
  315–328 and `results_macros.tex` line 33. We used the updated preprint
  covering GWTC-5.0. The authors draw a multiplier conditional on each draw of
  the population parameters. Its uncertainty is wider than the uncertainty on
  the population mean.
- [Rosselló-Sastre et al.](https://doi.org/10.1103/brrl-jsb2),
  [source](https://arxiv.org/src/2607.04909v1) `paper_O4a.tex`, lines 892–900.
  The log Bayes factor for O4a uses the full harmonic. The authors discuss the
  memory contribution separately and flag waveform uncertainties.

For the [three new entries](../references.bib) we checked titles and bylines in
the manuscripts. Lookups consulted INSPIRE, Crossref, DataCite and arXiv.
Scholar returned no result. For Rosselló-Sastre, Crossref was also silent. We
checked the journal title, issue and date against the indexed APS record and
corrected a parsing error in the harmonic label.

## The cost of one turn

[Wave proposal](waves/wave_power.md#can-a-whole-turn-take-one-tick) ·
[Reproduce the sums](checks/solar_turns.md)

- [OPAL Collaboration](https://arxiv.org/abs/hep-ex/0210016),
  [source](https://arxiv.org/src/hep-ex/0210016v1) `pr363.tex`, lines 131–139,
  202–208 and 558–570. Center-of-mass energies and single photon resolution in
  the central calorimeter. A selection on visible energy and missing momentum
  would require an event model for a quantitative limit. The
  [whole count test](strength/counting_ions.md#can-we-keep-the-count-through-a-collision)
  uses lines 890–893 and 1080–1082 for the multiplicities. See lines 266–271 for
  a case with a third photon inferred from the two observed. Run
  [the rounding check](../checks/photon_counts.py) with Python 3.12 or newer.
  From `space/lean/ReasonSpace` run
  `lake env lean ../../../physics/gravity/notes/checks/PhotonCount.lean` to
  check the divisibility argument. The lists of allowed fractions are
  hypotheses.
- [Steane](https://doi.org/10.1103/PhysRevD.109.063032), Eq. (8) and
  [source](https://arxiv.org/src/2309.06972v2) `solargw_v6.tex`, lines 506–526.
  The cutoff in that comparison must be low. The extension to a whole jump in
  one tick is ours.
- [García-Cely and Ringwald](https://doi.org/10.1103/gtwg-pr41),
  [source](https://arxiv.org/src/2407.18297v2) `SM.tex`, lines 39–66 for
  screening and `main.tex`, lines 102–116, 156–178 for the rates. The viscosity
  cross section already includes the squared sine. Line 173 displays both the
  angle factor and the weighted cross section. We use Steane's differential form
  with that factor once. Our estimate concerns a different hypothesis about the
  high frequencies.
- [Gonzalez-Garcia et al.](https://doi.org/10.1007/JHEP02(2024)064), Eq. (3.8)
  and [source](https://arxiv.org/src/2311.16226v2) `paper-20.tex`, lines
  588–589, 752–760 and 833–866. The paper gives one standard deviation and wider
  intervals in brackets (99% convention). Releasing the luminosity constraint
  leaves assumptions on reaction chains and neutrino oscillations in the fit.
  Present nuclear production and the observed light needn't track each other
  during rapid changes in the Sun.
- [Vinyoles et al.](https://arxiv.org/abs/1611.09867),
  [source](https://arxiv.org/src/1611.09867v4) `vinyoles16.tex`, lines 271–283.
  The file called `B16-AGSS09` uses the short name for the lower-metallicity
  model. [Bahcall, Serenelli and Basu](https://arxiv.org/abs/astro-ph/0412440),
  [source](https://arxiv.org/src/astro-ph/0412440v3) `ms.tex`, lines 195–211 for
  the two BS05 profiles using OP opacities.
- [Hoof, Jaeckel and Thormaehlen](https://arxiv.org/abs/2101.08789),
  [source](https://arxiv.org/src/2101.08789v3) `solar_axion_systematics.tex`,
  lines 61, 227–228 and 906–907 for electron occupation and the software. The
  [profile archive](https://github.com/sebhoof/SolarAxionFlux/tree/bea5b9c199fc907fa016b0aedc04b2cbabf99978/data/solar_models)
  supplies the numerical tables. Use columns 2, 3, 4 and 7, the
  [NIST constants](https://physics.nist.gov/cuu/Constants/Table/allascii.txt)
  and [IAU Resolution B3](https://arxiv.org/pdf/1510.07674#page=3). The
  [script](checks/solar_turns.md#numerical-calculation) lists the hashes,
  ionization assumptions and units.

We checked the seven titles and bylines against the papers and corrected the
OPAL corporate byline and the issue months of the solar models in the
[bibliography](../references.bib). Lookups used INSPIRE, arXiv, Crossref and
DataCite, plus PubMed for García-Cely and Ringwald. Scholar returned no records.
Crossref was also silent for the neutrino paper in the combined lookup. We
checked the publisher's record separately.

## Binding in a Collection

[Three size readings](strength/bound_sources.md#what-holds-an-atom-together-between-marks)
· [Lean and Python](checks/collision.md#keeping-a-collection-together)

- In the same
  [Hutchison repository](https://github.com/lukehutch/gr-qc/tree/8e9958439c13f6d27b6e35a90c4f3454bb8612cd),
  Paper V gives the
  [stress argument for a proton](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/05_particle_theory/particle_theory_full.tex#L903-L918)
  and
  [the Coulomb term for an atom](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/05_particle_theory/particle_theory_full.tex#L978-L991).
  The Lean statements for
  [stationary stress](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/05_particle_theory/lean/ParticleTheory/FourForcesAndSM.lean#L240-L258)
  and
  [the virial relation](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/05_particle_theory/lean/ParticleTheory/ChiralRotor.lean#L698-L716)
  explicitly take the relevant cancellations as hypotheses. We read the
  statements. We did not run that project's proof suite.
- [Giulini](https://arxiv.org/abs/1808.09320),
  [source](https://arxiv.org/src/1808.09320v1) `LauesTheorem_arXiv.tex`, lines
  953–983 and 1092–1098. Conservation and the boundary assumptions matter to the
  stationary result. Our three-mark argument uses a finite model of energy
  transfer and opposite impulses. It doesn't derive the stresses of nuclear
  matter.
- [Carlip](https://arxiv.org/abs/gr-qc/9909014),
  [source](https://arxiv.org/src/gr-qc/9909014v1) `9909014.tex`, lines 285–303,
  380–405 and 413–430 for the electronic energies, 541–566 and 610–619 for
  cancellation and the ambiguity. His kinetic fractions for beryllium and
  aluminum are $4.6\times10^{-8}$ and $2.6\times10^{-7}$. We used a different
  pair of comparisons and summed the NIST tables.
- [Wagner et al.](https://arxiv.org/abs/1207.2442), Table 3 and
  [source](https://arxiv.org/src/1207.2442v1) `WEP10.tex`, lines 122–123,
  164–174 and 281–295. We use the northward signals and the authors' horizontal
  calibration. The quoted uncertainties combine statistical and systematic
  contributions in quadrature. Their Earth Eötvös parameters use those same
  readings. Neither compares the attractions produced by the test bodies.
- [NIST ASD](https://physics.nist.gov/PhysRefData/ASD/Html/iehelp.html), version
  5.12, accessed December 21, 2026. The
  [calculation](checks/collision.md#weigh-the-electronic-stress) links each
  query and includes all 39 stages, including the semi-empirical values in
  square brackets and theoretical values in parentheses. The two highest
  ionizations alone contribute most of the total for each element. Use the NIST
  standard atomic weights for
  [Be](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ascii=ascii&ele=Be),
  [Al](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ascii=html&ele=Al)
  and
  [Ti](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ascii=ascii&ele=Ti)
  with the
  [atomic mass constant in MeV](https://physics.nist.gov/cuu/Constants/Table/allascii.txt).

We checked titles and bylines of the three indexed papers against the
manuscripts. The [bibliography](../references.bib) uses the published records.
Lookups used INSPIRE, arXiv, DataCite and Crossref. Scholar returned no result.

## Loss over a resolved turn

[One step](waves/wave_power.md#what-comes-back-to-the-orbit) ·
[Checks](checks/reaction.md)

- [Wan, Bihlo and Nave](https://arxiv.org/abs/2106.06641),
  [source](https://arxiv.org/src/2106.06641v1) `CM-ManyBody.tex`, lines 231–241,
  248–258 and 407. The unperturbed midpoint step for the inverse square is the
  relative motion in the two-body specialization of the Greenspan–Labudde
  scheme. The radiation term is a separate proposal.
- [Blanchet, Faye and Trestini](https://arxiv.org/abs/2407.18295v2),
  [source](https://arxiv.org/src/2407.18295v2) `BFT_2024_v2.tex`, lines
  1057–1080 and 1177–1191. We compare the leading energy and angular momentum
  fluxes and the work in the illustrative example. For the smooth reaction
  itself see also [the earlier comparison](#the-turn-and-shrinkage-of-an-orbit).
- A sign needs care in
  [v2, page 17](https://arxiv.org/pdf/2407.18295v2#page=17). Take Eq. (5.5) with
  the displayed Newtonian mechanical energy and **add** a correction as in
  (5.6). Up to the common positive factor, its derivative has to be
  $Q':Q^{(5)}-|Q'''|^2$. The bracket printed in (5.7) differentiates to the
  negative of that expression. We use the sign from
  [direct multiplication](checks/reaction.md#two-balances). This check concerns
  only the example at leading order. The paper's higher-order treatment uses a
  more general split.
- [Kramer et al.](https://arxiv.org/pdf/2112.06795v2#page=20), Table IV,
  [source](https://arxiv.org/src/2112.06795v2) `strong_field_tests_0737.tex`
  lines 990–1004 and 1117–1141. Use the period, timing eccentricity and its
  fitted change. Take the period change attributed to waves after their external
  and mass-loss corrections.
- [Weisberg and Huang](https://arxiv.org/abs/1606.02744),
  [source](https://arxiv.org/src/1606.02744v1) `ms-accept.tex` lines 376–377,
  515–523, 563–573 and 810–832. We use their estimate of intrinsic period change
  with its Galactic correction. The number $-2.9\times10^{-17}$ per second in
  the discussion is **fractional**, $\dot e/e$. Multiplying by their
  eccentricity gives the comparison with the absolute derivative in the timing
  table. The authors expect a contribution from the changing geometry of the
  beam.

We checked the three new [bibliographic entries](../references.bib) against the
titles and bylines. Lookups used arXiv, Crossref, DataCite and INSPIRE. Scholar
was silent for all three. INSPIRE was also silent for Wan et al. The finite
differences, numerical trials and conditional prediction from period change are
our calculations.

The
[second step for the pair](waves/wave_power.md#where-did-the-angular-momentum-go)
uses the [outgoing record](checks/wave_records.md#can-the-energy-fix-the-record)
to check the order of squaring and averaging. The positive mode construction,
the energy and torque comparison, the resulting revised update and the backward
rotation of the ellipse are additional calculations. The
[scale estimate for the Double Pulsar](checks/reaction.md#how-far-does-the-ellipse-turn-in-one-step)
uses the same timing and size inputs as the
[earlier prediction](early_orbits/orbit_and_shape.md#two-more-checks).
[TwoEnds.lean](../checks/TwoEnds.lean) checks the specified algebraic steps,
including the rotation at a fixed pair of radii.

## A transition between two momenta

[What changes in the Sun](waves/wave_power.md#let-the-pair-pay-for-each-emission)
·
[Derivation and numerical checks](checks/solar_turns.md#allow-only-emissions-the-pair-can-pay-for)

- [Boughn and Rothman](https://doi.org/10.1088/0264-9381/23/20/006),
  [source](https://arxiv.org/src/gr-qc/0605052), `0605052.tex` lines 144–167,
  523–567, 604–618, 637–644 and 908–924. We checked the hydrogen wave functions,
  mode count, final rate and the inclusion of the electric field. INSPIRE,
  Crossref and DataCite were consulted. Scholar returned no records.
- [García-Cely and Ringwald](https://doi.org/10.1103/gtwg-pr41),
  [source](https://arxiv.org/src/2407.18297v2), `SM.tex` lines 106–132, 416–428.
  Compare the full distinguishable-particle rate, with $\xi=x$ and $\xi_s^2=y$,
  including terms omitted in their summary table.
  [Transfer.lean](../checks/Transfer.lean) checks the algebra from the mixing
  step and the two squares through the endpoint identities. The wave
  quantization and the transition probabilities are physical inputs.
- [Steane](https://doi.org/10.1103/PhysRevD.109.063032),
  [source](https://arxiv.org/src/2309.06972v2), `solargw_v6.tex` lines 766–811,
  for the unscreened spectrum, integrated coefficient and warning about small
  outgoing momenta.

Use the same [solar files and constants](#the-cost-of-one-turn). Our selection,
test with the interaction part omitted and screening bound are calculations
within the stated model. No direct measurement of this gravitational spectrum
enters.

## What leaves the Sun

[Does the Sun pull less when it shines?](strength/source_strength.md#does-the-sun-pull-less-when-it-shines)
uses two published fits and our own estimates of the outward flow.
[Run the calculation](../checks/wind.py) with Python 3.12 or later. To fetch the
39 data files in a fresh directory and check their digests, run these commands
from the notes directory.

```sh
set -e
folder=$(mktemp -d)
base=https://spdf.gsfc.nasa.gov/pub/data
for year in $(seq 1990 2008)
do
    curl -fsSL "$base/ulysses/plasma/swoops/ion/hour/hourav_$year.asc" -o "$folder/hourav_$year.asc"
    curl -fsSL "$base/omni/low_res_omni/omni2_$year.dat" -o "$folder/omni2_$year.dat"
done
curl -fsSL https://lasp.colorado.edu/lisird/latis/dap/sorce_tsi_24hr_l3.csv -o "$folder/sorce.csv"
python3 checks/wind.py "$folder"
```

**Wind.** Thanks to the Ulysses SWOOPS team and NASA's Space Physics Data
Facility for the
[hourly files](https://spdf.gsfc.nasa.gov/pub/data/ulysses/plasma/swoops/ion/hour/).
The
[ion guide](https://spdf.gsfc.nasa.gov/pub/data/ulysses/plasma/swoops/ion/swoops_ion_users_guide_update_20030214.txt)
sections 5A and 5B give the columns, velocity frame and quality selection.
Multiply each hour's density by that hour's radial speed before averaging,

$$
W_i=4\pi(r_i\,\mathrm{au})^2 v_{r,i}(m_p n_{p,i}+m_\alpha n_{\alpha,i})\,10^9 .
$$

Here $r_i$ is in astronomical units, $1\ \mathrm{au}=149597870700$ m. The factor
$10^9$ converts km/s and counts per cubic centimeter to SI. Use the
[NIST proton and alpha masses](https://physics.nist.gov/cuu/Constants/Table/allascii.txt).
The flow speed is already mass weighted. Omit electrons, heavier ions and small
energy corrections to the wind. The 150,189 hours yield 1.455 billion kg/s.
Giving every year equal weight including the two partial ones gives 1.423. No
spacecraft observes a whole sphere in one hour.

- To give equal areas equal weight, divide the sine of heliographic latitude
  into 1, 2, 4, 8 and 16 equal intervals. Average within each band and give each
  band one vote. For each choice use the eight 11.2-year windows starting each
  January from 1990 through 1997, retaining available hours. The 40 answers run
  from 1.416 to 1.525 billion kg/s. This is a sensitivity check. It does not
  bound the error from missing latitudes at particular stages of a solar cycle.
- Use NASA's
  [OMNI2 files](https://spdf.gsfc.nasa.gov/pub/data/omni/low_res_omni/) near
  Earth as a check.
  [Fields 24–28](https://spdf.gsfc.nasa.gov/pub/data/omni/low_res_omni/omni2.text)
  give the proton density, speed, two flow angles and alpha fraction relative to
  protons. Skip fill values. Take the radial component using both cosines and
  approximate the radius by one au. The 116,865 complete hours give 1.484
  billion kg/s. Equal years give 1.571. This samples mostly one latitude range.
- [Pitjeva et al.](https://arxiv.org/abs/2201.09804), `main.tex` lines 421–471,
  use Ulysses too. Their fractional wind estimate is $(4.8\pm1.8)\times10^{-14}$
  per year at $3\sigma$. Converting **after** the test with the NIST balance
  gives $3.02\pm1.13$ billion kg/s. We can't reproduce their central value with
  the averaging choices above. We don't know the reason. Substituting that
  central value changes the EPM estimate of $G$ to $5.80\times10^{-11}$ SI and
  makes it depend on the laboratory calibration.

**Radiation.** Use the
[SORCE total irradiance monitor](https://lasp.colorado.edu/sorce/data/tsi-data/)
daily series at one au, column 2. The 5,882 positive daily entries from
2003–2020 average $1361.12\ \mathrm{W/m^2}$. For neutrinos use the fit by
[Gonzalez-Garcia et al.](https://arxiv.org/abs/2311.16226), `paper-20.tex` lines
749–821. This releases the solar luminosity constraint while keeping the pep/pp
relation, oscillation model and CNO ratio assumptions. Multiply by the mean
neutrino energies in [Vissani, Table 2](https://arxiv.org/abs/1808.01495),
`ws-procs9x6.tex` lines 347–376, also checked against the PDF. We get
$34.08\ \mathrm{W/m^2}$. This counts the energy in the escaping neutrinos. The
[fusion energy inferred using neutrinos](#the-cost-of-one-turn) answers a
different question. Assume the measured intensities represent all directions and
the sampled dates represent the longer span of the orbital solution.

**Orbits.**
[Genova et al., Table 2](https://www.nature.com/articles/s41467-017-02558-1/tables/2)
gives $\mu=132712440042.2565$ in $\mathrm{km^3/s^2}$. Use this scale in both
rows. Check the heading and note on the three reference ephemerides as well as
the first and last rows. The largest difference between solutions is separate
from the covariance estimate. In the Pitjeva source see lines 213–227, 302–313
and 604–610. The fit uses 1913–2017 observations and solves for asteroid masses
separately. An infall at their upper estimate would add about 0.63 billion kg/s
at laboratory strength. The two orbit solutions use relativistic equations of
motion. We compare a fitted slow drift under those assumptions, using 31,557,600
seconds per year. We have not refitted the range observations with our own
propagation Rule.

The Genova lookup found INSPIRE-HEP, Crossref and PubMed records. DataCite and
Scholar gave no record. Vissani had INSPIRE-HEP, Crossref, DataCite and arXiv
records. Scholar gave no record. The other papers were checked above.

The
[count for the Sun](strength/counting_ions.md#how-many-entities-would-the-sun-need)
uses this same value of $\mu$. It needs no estimate of solar losses. For the
second comparison use the
[microwave temperature](#light-elements-and-laboratory-gravity) and
$u=\pi^2(k_BT)^4/[15(\hbar c)^3]$. Both calculations in
[the script](../checks/helium.py) use the [return test](#looking-for-a-return).
For comparisons after deriving the limits, take
[the NIST strength](strength/source_strength.md#what-do-strength-measurements-tell-us).

## An outgoing flash

[Light as a source](propagation/twice_the_track.md#light-as-a-source) takes the
unit-speed limit of our moving response at fixed energy. Two independent
calculations for a spherical shell provide a check on the leading radial term in
[the remnant's drawing](propagation/moving_pull.md#why-the-radial-answer-stays-the-same).
Both predict an effect. Neither reports a measurement of it.

- [Olum, Pierce and Siemens](https://arxiv.org/abs/1305.3881), `paper.tex` lines
  218–244. The stationary receiver has inward velocity $m/r$ immediately after
  the shell passes in the calculation with a flat interior.
- [Kodwani, Pen and Yang](https://arxiv.org/abs/1605.05399),
  `Neutrino_memory_JHEP.tex` lines 161–173. Keep only the term linear in
  $\delta M$ in the radial motion with respect to the remnant. Our finite sum
  for a balanced set of rays and the subsequent checks are given
  [separately](checks/track.md#light-as-a-source).

Both searches found INSPIRE-HEP, DataCite and arXiv records. Crossref also
returned the Olum paper. Scholar returned neither record.

## Light elements and laboratory gravity

[Calculation](checks/abundances.md) · [Interpretation](cosmology/abundances.md)

The primary comparison uses two estimated abundances. We used the authors'
number ratios, leaving out their conversions to cosmic matter density. All line
numbers below refer to the arXiv source files.

| Source                                                                                                        | Input or check                                                                                                                                                                                                                                                              |
| ------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Aver et al.](https://arxiv.org/abs/2601.22238)                                                               | `Tables/yTable.tex` lines 11–25 and `main.tex` lines 702–717, 745 and 1079–1098. The [unflagged systems](https://arxiv.org/pdf/2601.22238#page=22) give total helium by number. We reproduce the mean, repeat the cut with the 15th system left out and try the regression. |
| [Cooke, Pettini and Steidel](https://arxiv.org/abs/1710.11129)                                                | `ms.tex` lines 1029–1035. Seven logarithmic deuterium abundances with errors.                                                                                                                                                                                               |
| [Yeh et al.](https://arxiv.org/abs/2601.22239)                                                                | `main.tex` lines 155–157, 195–203 and 211–216. Adopted neutron lifetime, local power laws for comparison and caution about stellar lithium.                                                                                                                                 |
| [Yanagisawa et al.](https://arxiv.org/abs/2506.24050) and [Guarneri et al.](https://arxiv.org/abs/2402.05586) | `main.tex` line 449 and `deuterium.tex` line 463. Alternative helium and deuterium estimates. The deuterium compilation overlaps the seven systems.                                                                                                                         |
| [Yue et al.](https://arxiv.org/abs/1309.2623) and [Fuwa et al.](https://arxiv.org/abs/2412.19519)             | `tnshort.tex` line 139 and `main.tex` line 328. Use the two beam lifetimes separately to test sensitivity to the normalization of the neutron and proton conversion rates.                                                                                                  |
| [Sbordone et al.](https://arxiv.org/abs/1003.4510)                                                            | `13282_final.tex` lines 169–180 and 1219–1225. For the plateau stars on their three-dimensional temperature scale, the mean logarithmic lithium abundance is $2.199$ and the dispersion $0.086$. Other reductions give different values. The dispersion is among stars.     |
| [Fixsen](https://arxiv.org/abs/0911.1955)                                                                     | `CAL3.tex` lines 44, 57–61, 364–365 and 469. Use the combined microwave temperature $2.72548\pm0.00057$ K for the electron count. The distinct volume assumption is the same as in [the radio comparison](#counting-electrons).                                             |

[Barrow and Scherrer](https://arxiv.org/abs/astro-ph/0406088), `barrow.tex`
lines 128–148, give different weights to bosons and fermions in the expansion
rate. See also [Alvey et al.](https://arxiv.org/abs/1910.10730) lines 205–209
for a strength fit without a microwave background density prior. We use neither
paper's numerical strength.

[Burns, Tait and Valli](https://arxiv.org/abs/2307.07061), `main.tex` lines
368–369, 391–401 and 451, describe the extended network, log errors in the rates
and the thermal integration. In the
[code used here](https://github.com/vallima/PRyMordial/tree/725d8a8db3ad5ea2630580d825c9d0d69ed76533/PRyM)
we checked the following.

- `PRyM_init.py` lines 132–167 contain the default gravitational and
  cosmological inputs. The mass unit in line 157 is still used by the network.
- `PRyM_main.py` lines 48–58 calculate the rate of expansion. Lines 99–114
  evolve the extra species when present. In the call in line 102 we passed the
  common active neutrino temperature to both arguments, as is already done in
  each of the other two calls on that line. Lines 240–302 give the baryon
  density, lines 611–621 the abundance conventions.
- `PRyM_eval_nTOp.py` lines 423–463 and 612–639 show the dependence of thermal
  corrections on the neutrino temperatures and the two stored tables. We
  repeated the calculation with both tables removed and the integration enabled.

In `PRyM_nuclear_net63.py`, lines 192 and 197 use quadratic splines for
`anpLi6g` and `Li7dLi8p`. The latter forward and reverse calls in lines
1139–1148 use the constants in `PRyM_init.py` lines 414–416. We evaluated the
two splines directly against the respective `.txt` files in
`PRyMrates/nuclear/other_nucl_rates`.
[The sign check](checks/abundances.md#check-the-signs-before-integrating)
explains the two interpolation changes in our temporary copy.

[Giovanetti et al.](https://arxiv.org/abs/2408.14538), `main.tex` lines 284,
495, 655–675, 827–829 and 1054–1058, describe the LINX conventions and overlap
in input physics. In the
[second implementation](https://github.com/cgiovanetti/LINX/tree/1e31cbb79e9709a52babeac911983692715e17a9/linx)
we checked `const.py` lines 82–127, `background.py` lines 141–222 and 281–304,
`abundances.py` lines 319–355 and 671, and the output conversion in
`pytest/test_abundances.py` lines 45–66.

For the
[tungsten geometry](laboratory/atom_experiments.md#reproducing-the-estimate) use
the same Rosi sources as above, $516$ kg in two equal platforms and
[the rubidium wavelength](https://ohmori.ims.ac.jp/wp-content/uploads/2023/05/5.4-Rubidium-87-D-Line-Data.pdf#page=15).
For [Herbst et al.](https://arxiv.org/abs/2611.08619), use the same plotted
intervals as in [the shape test](laboratory/gold_spheres.md). The
[source](https://arxiv.org/src/2611.08619v1) gives the alignment procedure and
fit in lines 271–284, drive in line 807 and masses in lines 821–824. See
`anc/si.pdf` pp. 7–8, Table I for systematic uncertainties. We compared the
nominal prediction with the fifteen points before inspecting the relative
normalization of the two reference curves.

For the twelve additional articles we found INSPIRE-HEP and DataCite records.
Crossref returned records for all except Fuwa. Scholar returned none. The arXiv
metadata lookup returned Cooke, Fixsen and Giovanetti. We obtained the primary
source texts from arXiv for all twelve.

### Changing particle populations

[Hutchison's Paper IV](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/04_planck_to_hubble/planck_to_hubble_full.tex#L1199-L1205)
relates entropy and number for freely traveling blackbody radiation. Applying an
inverse square root of a population during pair conversion is our proposal.
[Burns et al.](https://arxiv.org/abs/2307.07061), `main.tex` lines 203–221 and
245–250, give the two energy equations and the entropy balance. For the electron
occupation use the denominator $\exp(E/T)+1$ in the implementation. The
parentheses in the displayed density in line 208 of the source would give a
different integral.

- At the PRyMordial revision above, see `PRyM_thermo.py` lines 20–137 for
  pressure, energy and the two collision functions. Compare `PRyM_main.py` lines
  59–89 and 162–215 with the
  [replacement history](checks/abundances.md#follow-the-changing-populations).
- At the LINX revision above, see `abundances.py` lines 285–292 and 337–410 for
  the supplied histories and the call to the weak rates. In `weak_rates.py`
  lines 235–247 and 550–574, the signs of the chemical potential are opposite
  for the two directions of the reaction and the thermal tables assume zero
  asymmetry.
- [Yanagisawa et al.](https://arxiv.org/pdf/2506.24050#page=16), `main.tex`
  lines 618–623, describe the effect of the asymmetry on the neutron abundance.
  We varied the input ourselves, using the abundances above.

## Readable messages

[When both participants can reply](paths/two_messages.md) ·
[Proof, assumptions and data extraction](checks/two_messages.md)

| Source                                                                                                                                                             | What we used                                                                                                                                                                                                                                                                                                                                                                        |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Hutchison, Paper III](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/03_dynamical_fields/dynamical_fields_full.tex#L1579-L1586) | Discussion of measurement, feedback and the exchange of classical records. We do not use the numerical bounds on diffusion quoted there.                                                                                                                                                                                                                                            |
| [Altamirano et al.](https://arxiv.org/abs/1612.07735)                                                                                                              | [Source](https://arxiv.org/src/1612.07735), `Altamirano_LOCCgravity-v6.tex`, lines 258–280 and 334–355. Prior continuous pair model, minimum loss rate and half-meter comparison.                                                                                                                                                                                                   |
| [Plávala](https://doi.org/10.1103/87dc-qt73)                                                                                                                       | [Source](https://arxiv.org/src/2508.03052v4), `paper_v5.tex`, lines 142–152, 181–210 and 468–491. Assumptions about swapping bodies and changing masses, four conditional coherences, example geometry and numerical threshold. The numbered text had an earlier title. We used the source and checked the title and publication date against the journal.                          |
| [Kovachy et al.](https://doi.org/10.1038/nature16155)                                                                                                              | In addition to the abstract used [above](#two-sources), checked [Figure 4](https://www.nature.com/articles/nature16155/figures/4) for the contrast versus recoil number and [Extended Data Figure 2](https://www.nature.com/articles/nature16155/figures/7) for the timing control. Last panel, trials 1–20 and 22–41. Both image links and their checksums are in the calculation. |
| [Stamper-Kurn, Marti and Müller](https://doi.org/10.1038/nature19108) and [Kovachy et al.](https://doi.org/10.1038/nature19109)                                    | [Comment](https://arxiv.org/pdf/1607.01454), p. 1 and numbered text lines 6–13, and [response](https://arxiv.org/pdf/1607.03485), pp. 1–2 and numbered text lines 5–8. The distinction between correlations within one cloud and phase stability over repeated shots.                                                                                                               |
| [Asenbaum et al., 2017](https://doi.org/10.1103/PhysRevLett.118.183602)                                                                                            | [Source](https://arxiv.org/src/1610.03832), `curvature.tex`, lines 130, 140–160 and `fig2.pdf`, panel b. The plotted gradient scale, five measured averages, path spacing and timing. We used the plotted units directly.                                                                                                                                                           |
| [Asenbaum et al., 2020](https://doi.org/10.1103/PhysRevLett.125.191101)                                                                                            | [Source](https://arxiv.org/src/2005.11624), `main.tex`, lines 66–84 and 93, `suppl.tex`, lines 53–73, `epfig1v14.pdf` panel b. Pulse timing, 12-recoil path separations, discussion of eight-recoil sensitivity and contrast, horizontal asymmetry and relative port gain.                                                                                                          |

For the six additional papers INSPIRE-HEP, DataCite and arXiv supplied records.
PubMed supplied both papers by Asenbaum and the comment and reply. Crossref
matched all except the reply. We checked the latter's title, DOI and date
against Nature. Scholar supplied no usable records. For the comment and reply we
checked the PDFs. The other four have manuscript sources. For the earlier
Kovachy paper we obtained the public figures directly from the publisher. The
controls and the five gradients are separate measurements. We have no
corresponding gradient scan from the launch with the 54 cm separation.

## Numerical checks

Run this block with Python 3 using the standard library. The atom-cloud
calculation checks the reported curvature first. It then converts the gradients
into a difference in acceleration relative to the midpoint. The other
calculations compare the rule of
[Gravity from Similarity](../../../gravity_from_similarity.md) with the distance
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
