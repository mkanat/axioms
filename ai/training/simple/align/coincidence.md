# Does an unusable search still carry evidence?

In calibration the [disjoint inventory](disjoint.md) almost always failed to
propose the right page. That comparison asks a great deal of a projected
vocabulary of fewer than 500 spellings per edition. A simpler question is
whether these words provide **any** grounds for preferring the genuine alignment
to an unrelated one.

Use all new cases of each title cohort and projection separately. Keep the six
correspondence lists fixed. For each known pair count the shared correspondence
indices, and the distinct pairs of indices present on both sides at the
specified offsets. Keep the same first occurrences, signs and maximum distance
of three as in the disjoint search. Remove its document frequency limit
throughout. Even very common observations now count. Count the full word set
independently of the near-pair rule. Preserve the projection, reflected tests
and rotations.

For exact comparison to unrelated alternatives, use **every** wrong counterpart
in the same split and title cohort. For the main comparison further require
equal numbers of projected distinct ordinary spellings, and equal numbers of
projected distinct Simple spellings in the two linked pairs considered. This
refinement uses the labels and so is available only during evaluation. Report
the number in singleton groups which lack this control. In one comparison block
with `m` cases, the contribution to the expected count of a given placement in a
wrong pair is the product of its two edition counts, less the actually paired
occurrences, divided by `m − 1`. Sum over placements and blocks. This gives each
actual case weight one. Keep queries with no surviving spelling and compare also
within the full cohort without grouping by count.

The primary check asks if shared signed placement of two correspondence indices
occurs more often on actual visible pairs in the first unpaired table. Check for
more common single words, reflection, and the same measure after rotating
partners. A characteristic of a topic, genre or introductory formula can favor a
true pair without identifying any one subject. There is no claim that typical
wrong alternatives resemble the subject as closely as the most plausible
alternatives in the full search.

This refinement was designed after looking at calibration and development
results under the disjoint projections, before making any such unrestricted
counts or opening the two held-out samples.
