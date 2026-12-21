# Does a floating cylinder still pull?

> **[Traditional physics and experiments](../README.md)** · The treatment of
> pressure and support supplies the source terms for a floating body.

[Gravity](../../../README.md) ·
[What changes when it arrives?](../../topics/field.md)

[One collision](one_collision.md) ·
[The calculation](../checks/collision.md#the-cylinder-and-the-moon)

A cylinder sits in liquid. If the liquid it displaces weighs just as much as the
cylinder, we can move the cylinder and the total weight in each part of the tank
stays the same.

Now put a sensitive balance **outside** the tank. As we slide the cylinder back
and forth, will anything happen to the balance?

It depends on what makes something a **source** of gravity. We could imagine two
materials that weigh the same in the pull of the Earth but exert different pulls
of their own.

## An experiment

[Kreuzer](https://doi.org/10.1103/PhysRev.169.1007) moved a Teflon cylinder
through a liquid mixture. He measured the buoyancy and used a torsion balance to
detect changes in the attraction. He extrapolated to the point where the
cylinder and the displaced liquid weighed the same. A remaining signal could be
expressed as the fractional density difference it would take to produce it.

The result in parts per million was **$12\pm44$**. Within that uncertainty the
outside balance saw no difference.

[The collision argument](what_the_tracks_require.md#which-bodies-can-we-compare)
gives zero if the bodies have the same source strength per unit inertia and the
same acceleration in the Earth's field. That prediction uses no absolute value
for the strength of gravity.

## Try counting

Give every proton and neutron the same pull. Give the electrons no pull. Keep
the ordinary measured inertia of a neutral atom and let weight in the Earth's
field track that inertia.

For an atom with $A$ protons and neutrons together and mass $m$ in atomic mass
units, the pull per unit weight is then proportional to $A/m$. For a compound,
add the counts and divide by the sum of the masses. We neglect chemical binding,
polymer ends and impurities. The masses already include the electrons and
nuclear binding.

If all we know is the formula, we can still put bounds on this quotient. Try
every choice of the stable isotopes in the
[NIST tables](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl). A
mixture has a mass-weighted average of the constituent quotients.

| Material                                                                             | Formula used                 | Smallest |  Largest |
| ------------------------------------------------------------------------------------ | ---------------------------- | -------: | -------: |
| [Teflon](https://physics.nist.gov/cgi-bin/Star/compos.pl?matno=227), per half repeat | $\mathrm{CF}_2$              | 0.999997 | 1.000064 |
| [Dibromomethane](https://webbook.nist.gov/cgi/cbook.cgi?ID=C74953&Units=SI)          | $\mathrm{CH}_2\mathrm{Br}_2$ | 1.000754 | 1.000863 |
| [Trichloroethylene](https://webbook.nist.gov/cgi/cbook.cgi?ID=C79016&Units=SI)       | $\mathrm{C}_2\mathrm{HCl}_3$ | 1.000546 | 1.000695 |

Even the strongest solid pulls less than the weakest liquid. Normalize by the
larger pull to make the difference as small as possible. Using the unrounded
numbers gives

$$
1-\frac{1.000063878}{1.000546392}\simeq0.00048225.
$$

That is **at least 482 parts per million**. Whichever sign convention we use,
the nearest prediction misses the measured value by more than ten times the
quoted uncertainty. We can drop this counting Rule without knowing the
proportions of the liquid or how many atoms were in the cylinder.

## A check on a different scale

The Moon is less direct. If one part of it pulls harder per unit weight than
another, the two internal pulls needn't cancel. A model for the Moon's
composition and shape then lets us look for a change in its orbit.

[Singh and colleagues](https://arxiv.org/abs/2212.09407) used lunar laser
ranging to put a conservative limit of $3.9\times10^{-14}$ on the difference
between the ratios of active to passive mass for aluminum and iron in this
model. Use one count per atomic mass unit as the reference ratio. Every stable
isotope of iron exceeds aluminum's quotient by at least $4.35\times10^{-4}$. The
lunar test relies on a model of the lunar interior. The floating cylinder
doesn't.

## What this leaves open

An atom is a Collection. We have tested **one** identification of a count that
might determine its strength. Even a nucleus with the same numbers of protons
and neutrons can store different amounts of energy in different arrangements.

An independent [mass and gamma-ray experiment](https://doi.org/10.1038/4381096a)
on silicon and sulphur found $1-\Delta m c^2/E=(-1.4\pm4.4)\times10^{-7}$. We
use that comparison to check the connection between an inertial mass difference
and energy released. The experiment did not measure the pull of the escaping
light.

The problem for an Entity model is to say which properties of an arrangement
give its inertia and its pull, and how both change when some of the stored
energy gets out.

[What binds a Collection?](../strength/bound_sources.md) ·
[How hard does a kilogram pull?](../strength/source_strength.md) ·
[Sources](../verification.md#one-collision)
