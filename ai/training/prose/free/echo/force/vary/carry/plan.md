# Can the same training origins carry the next 36 positions?

The [two-origin experiment](../plan.md) asks what to supply when the first three
positions of G recur. Here we keep the contexts that supplied an alternative.
Can they continue writing? Use no author words after this first decision. This
test was planned after the small pilot of the two-origin comparison, before
development scoring on full data.

## Select opportunities by earlier decisions only

From the disjoint h = 3 population take the first changed answer per article
separately for Same and Aligned, using the two-article gate and the
single-witness gate. Each change must actually alter the first three positions
of Combined whole, counting its End or abstention. If a panel exceeds 4,096
articles, take 4,096 by a fixed independent ordering of article ordinals. Keep
separate counts of changes, first changes and the selected subset. The panels
may overlap and answer different questions. Their accuracy cannot estimate the
rate on all article openings.

## Continue without another hint

Stop at the first End, abstention or 36 positions. Compare at the same opening
and with the same three-position cadence, except where explicitly identified.

- **Ordinary** is Combined whole, reopened after every three positions on the
  words generated so far.
- **Restart** writes the selected reply and then uses Combined whole at the same
  cadence, on that reply and its own subsequent words.
- **First** writes the entire suffix of the earliest winning training
  occurrence.
- **Keep** writes the selected reply, then restricts the original training
  occurrences to the ones with exactly that continuation. Elect their next three
  positions as one answer through End, giving one vote per training article per
  distinct proposed answer and breaking ties by earliest origin. Renew the
  restriction on the surviving positions. Allow an uncontested answer from one
  article after the initial intervention.

All three alternatives have identical initial wording. Include a one-time replay
of the initial placement and its article count, and compare First and Keep
directly. Every answer from First is a continuous training passage. Keep can
change its leading witness and still has the same property. Inductively the
winning set for the next block is a nonempty subset of the current set, each
retaining the entire written passage. The final surviving witness must contain
all generated positions. This is the same constraint as in the
[continuation paths study](../../../../../paths/). Restart may lose the initial
origins.

Measure complete endings, article effects at fixed lengths, correct stopping,
length, repeats through matched lengths and continuations that first diverge
after position three. Compare the same metrics separately when the initial
revision corrected the first block, when it broke a correct block and when
neither block matched. In the last two groups the initial revision already
prevents any subsequent exact recovery. Judge later continuations on paths still
agreeing with the author separately from what a writer actually produced.
