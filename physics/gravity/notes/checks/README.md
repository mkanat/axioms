# Reproducing a result

[Where the research stands](../README.md) ·
[Source locations](../traditional/verification.md) ·
[Bibliography](../references.bib)

The calculation notes are filed with the arguments they check. The runnable
files stay here. Select a subject below for the inputs and commands. A proof
verifies a consequence of its stated hypotheses. It does not establish those
hypotheses as physical laws.

## Axiomatic derivations

[Geometry and finite constructions](../axioms/#check-the-arguments) ·
[Records and body identity](../axioms/checks/current.md#a-pair-changing-places)

The file for the lists also tests a proposed square experiment. The score,
cutoff and record checks include conditional applications with extra
assumptions. Only the underlying comparisons and construction limits enter the
axiomatic argument.

**Files** · [AtThePresent.lean](AtThePresent.lean) ·
[CollectionLoss.lean](CollectionLoss.lean) · [Current.lean](Current.lean) ·
[Cut.lean](Cut.lean) · [FinitePull.lean](FinitePull.lean) ·
[PairMotion.lean](PairMotion.lean)

## Proposed Rules

[Rules and thought experiments](../rules/) ·
[Checking three marks](../rules/checks/three_marks.md) ·
[Examples of switches and motion](../rules/checks/recorded_motion.md#switch-settings)

**Files** · [CountingGaps.lean](CountingGaps.lean) ·
[FiveReadings.lean](FiveReadings.lean) ·
[FourDistances.lean](FourDistances.lean) · [Gates.lean](Gates.lean) ·
[OlderRecord.lean](OlderRecord.lean) · [OneRelease.lean](OneRelease.lean) ·
[ReadingIntervals.lean](ReadingIntervals.lean) ·
[RulerLine.lean](RulerLine.lean) · [RulerOrbit.lean](RulerOrbit.lean) ·
[SharedSteps.lean](SharedSteps.lean) · [ThreeBodies.lean](ThreeBodies.lean) ·
[ThreeMarks.lean](ThreeMarks.lean) · [TwoTickBand.lean](TwoTickBand.lean) ·
[check_counting_gaps.sh](check_counting_gaps.sh) ·
[release_trials.py](release_trials.py)

## Traditional physics and experiments

[All the physical comparisons, with their calculation notes](../traditional/).
For the [cutoff and cylinder test](../traditional/checks/cut.md) and the
[one-turn test](../traditional/checks/reaction.md#one-turn-that-cannot-be-written),
the geometric obstruction is independent of the physical formula being tested.

## Find a calculation by subject

| Subject                                           | Calculations                                                                                                                                                                                                                                                                                                                                                                                                          |
| ------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Present](../topics/present.md)                   | [Retrieving positions](../axioms/checks/current.md), [halfway](../traditional/checks/cut.md), [stretch](../traditional/checks/stretch.md), [charged particles](../traditional/checks/showers.md)                                                                                                                                                                                                                      |
| [Propagation](../topics/propagation.md)           | [Three marks](../rules/checks/three_marks.md), [moving step](../traditional/checks/track.md), [Double Pulsar and Jupiter](../traditional/checks/moving_pull.md)                                                                                                                                                                                                                                                       |
| [Field](../topics/field.md)                       | [Two squares](../traditional/checks/whole_step.md), [collisions](../traditional/checks/collision.md), [echoes](../traditional/checks/cloud.md)                                                                                                                                                                                                                                                                        |
| [Strength](../topics/strength.md)                 | [Alloys and light](field_tests.py), [lead ions](lead_ions.py), [helium](helium.py), [solar losses](../traditional/verification.md#what-leaves-the-sun)                                                                                                                                                                                                                                                                |
| [Laboratory](../topics/laboratory.md)             | [Gold](gold_spheres.py), [silicon](../traditional/checks/five_gaps.md), [neutrons](../traditional/checks/neutron_scans.md), [cylinders](../traditional/laboratory/reading_the_cylinders.md#reproduce-the-reconstruction)                                                                                                                                                                                              |
| [Paths](../topics/paths.md)                       | [Atom paths](../traditional/checks/atom_paths.md), [free fall](../traditional/checks/free_fall_phase.md), [two sources](../traditional/checks/pair.md), [messages](../traditional/checks/two_messages.md), [cesium contrast](../traditional/checks/minute.md)                                                                                                                                                         |
| [Stars](../topics/stars.md)                       | [Pulse shape](../traditional/checks/pulse_shape.md), [three falling stars](../traditional/checks/triple.md), [Galactic center](../traditional/checks/stellar.md)                                                                                                                                                                                                                                                      |
| [Waves](../topics/waves.md)                       | [Flashes](../traditional/checks/pulses.md), [polarization](../traditional/checks/polarization.md), [amplitude](../traditional/checks/strength_of_a_wave.md), [solar collisions](../traditional/checks/solar_turns.md), [wave records](../traditional/checks/wave_records.md), [orbital losses](../traditional/checks/reaction.md), [tides](../traditional/checks/tides.md), [merger](../traditional/checks/merger.md) |
| [Galaxies](../topics/galaxies.md)                 | [Rotation](../traditional/checks/galaxies.md), [streams](../traditional/checks/streams.md), [lenses](../traditional/checks/spirals.md)                                                                                                                                                                                                                                                                                |
| [Expansion](../topics/cosmology.md)               | [Elements and laboratory pulls](../traditional/checks/abundances.md), [distances](../traditional/checks/distances.md), [supernovae](../traditional/checks/supernovae.md), [free motion](../traditional/checks/free_expansion.md), [coasting](../traditional/checks/coasting.md), [growth](../traditional/checks/growth.md)                                                                                            |
| [Early Rules](../topics/early_rules.md)           | [Ruler and counting proofs](check_counting_gaps.sh), [release](release_trials.py), [orbits](../traditional/early_rules/orbital_checks.md), [screening](../traditional/early_rules/orbital_checks.md#which-pairs-get-through)                                                                                                                                                                                          |
| [Early orbital models](../topics/early_orbits.md) | [GW170817](../traditional/checks/GW170817.md), [GW190425](../traditional/checks/GW190425.md), [earlier turns](../traditional/checks/returns.md)                                                                                                                                                                                                                                                                       |

## Code for the physics comparisons

**The present and finite Changes** · [GroupedSteps.lean](GroupedSteps.lean) ·
[ProbeList.lean](ProbeList.lean) · [Stretch.lean](Stretch.lean)

**First proposals for attraction** · [Bend.lean](Bend.lean)

**Source strength and inertia** · [BoundMatter.lean](BoundMatter.lean) ·
[PhotonCount.lean](PhotonCount.lean) · [Repeat.lean](Repeat.lean) ·
[Volume.lean](Volume.lean) · [field_tests.py](field_tests.py) ·
[helium.py](helium.py) · [lead_ions.py](lead_ions.py) ·
[photon_counts.py](photon_counts.py) · [wind.py](wind.py)

**When a change reaches another body** · [Arrival.lean](Arrival.lean) ·
[Balance.lean](Balance.lean) · [Flash.lean](Flash.lean) ·
[Receive.lean](Receive.lean) · [SixReadings.lean](SixReadings.lean) ·
[Track.lean](Track.lean) · [balance.py](balance.py) ·
[four_ends.py](four_ends.py) · [receiver.py](receiver.py)

**The field equation** · [Bound.lean](Bound.lean) ·
[Collision.lean](Collision.lean) · [FallingCloud.lean](FallingCloud.lean) ·
[Shell.lean](Shell.lean) · [TenVelocities.lean](TenVelocities.lean) ·
[WholeStep.lean](WholeStep.lean) · [galileo.py](galileo.py)

**Laboratory measurements** · [OrderedLevels.lean](OrderedLevels.lean) ·
[gold_spheres.py](gold_spheres.py)

**Interference and quantum measurements** ·
[JoiningPaths.lean](JoiningPaths.lean) · [Pair.lean](Pair.lean) ·
[Quiet.lean](Quiet.lean) · [TwoMessages.lean](TwoMessages.lean) ·
[UniformForce.lean](UniformForce.lean)

**Light, orbits and stars** · [Ray.lean](Ray.lean) ·
[three_bodies.cpp](three_bodies.cpp)

**Gravitational waves** · [Ends.lean](Ends.lean) ·
[Reaction.lean](Reaction.lean) · [Transfer.lean](Transfer.lean) ·
[TwoEnds.lean](TwoEnds.lean) · [WaveAtAMark.lean](WaveAtAMark.lean) ·
[WaveRecords.lean](WaveRecords.lean) · [radiating.py](radiating.py)

**Expansion and structure** · [BurstCount.lean](BurstCount.lean) ·
[ExpansionRate.lean](ExpansionRate.lean) ·
[ExpansionShape.lean](ExpansionShape.lean) · [burst_count.py](burst_count.py) ·
[burst_sample.py](burst_sample.py)

**Early models of orbital decay** · [FrequencySweep.lean](FrequencySweep.lean) ·
[SidewaysStep.lean](SidewaysStep.lean) ·
[orbit_and_shape.py](orbit_and_shape.py) ·
[projection_bounds.py](projection_bounds.py) · [round_trip.py](round_trip.py) ·
[rounded_orbit.py](rounded_orbit.py)
