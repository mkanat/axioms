# Do positions inside an unfinished interval distinguish its continuations?

The [paper](../../../symbols.md#changing-the-origin) allows each Mass to serve
as an origin. If the position of a word varies relative to two anchors but stays
fixed relative to a third word, can we align on that word instead? This plan
follows the [earlier results](../structure/README.md) and a known failure after
a return on [Bjerringbro FH](../after/checks/README.md). The 2023 pages and some
of their outcomes have been used before. We compared the new procedures on
development, then fixed them here before running their test forecasts. Ranking
donors, voting, clipping the interval and deciding ties are our constructions on
the paper.

## What can the writer see?

Use the [original prefix experiment](../plan.md) on tokenized, case-folded
Wikipedia introductions. Positions start at zero and include punctuation. At
each eligible cut, the opening is `X P` with `P = B G C`. The writer has the
visible words and training observations. Each training witness has `Y P′`, where
B and C occur at the same ends of P′, and a candidate reply. Keep the opening
width, B, C, proposed returns of X, and all the prior eligibility choices fixed.

1. For each witness, extend the left and right matches into G without crossing
   the other required anchor. If the two extended matches have lengths u and v,
   they match `min(u+v, |P|, |P′|)` distinct positions. Prefer exact P′ = P,
   else the **largest** such total L. Retain every tied witness. This is
   [Exact first](../structure/comparison.md).
2. Each witness gives one complete reply through six positions or an earlier
   End. Where a full Y first returns starting in those six, vote for the
   corresponding **positions** of X, stretching or shrinking the interval and
   shifting later words. Keep literal words elsewhere. Count whole proposals
   before spelling out X. The comparison called Edge takes the most supported
   reply, favoring the earliest contributor in a tie.
3. Keep the [single-occurrence switch](../single/plan.md) **fixed**. Use the
   aligned vote only if L exceeds the width W of the longest observed literal
   suffix, or the original Edge winner uses X. Everywhere else take One, the
   most frequent complete literal reply at W. This includes every request with
   no eligible frame. Also report all eligible requests using aligned votes
   unconditionally and the sensitivity `independent`, which uses the new Tie
   winner's return in this switch.
4. Remove the first `a = max u` positions and last `z = max(W, max v)` from P
   and from each P′. Maxima run over all retained witnesses and may come from
   different rows. Overlapping removals leave an empty interval. Compare
   **only** the remaining J and J′. Neither the matching edges in any retained
   witness nor the entire suffix used by One can supply a prompt position to
   this comparison. The original searches could still have examined a failed
   extension or made a choice involving this region.

## Changing origins

Superimpose J and J′ at a shared spelling. For each possible translation d,
count how many positions `i` in J have the same spelling as position `i+d` in
J′, within the two intervals. A pair of equal spellings determines one d.
Repeated spellings at different positions can count at the same d, but a given
position can count at most once at that d.

Let S be the largest count over all d, F the count at d = 0 (relative to B), R
the count at `d = |J′| − |J|` (relative to C). An empty interval gives zeros
throughout. The joint comparison maximizes

```text
(S, max(F,R), min(F,R))
```

in that order. The second and third quantities favor witnesses with additional
evidence from the old origins. The signs are relative to the beginning of each
interval. That preserves both older displacements because the same widths a and
z were removed on both sides.

**Primary rule, Tie.** If different complete proposals share the largest vote,
consider only sites supporting these co-leaders. Keep all sites maximizing the
joint comparison, count the proposals again, then favor the earliest retained
supporter in an unresolved tie. A unique winner or an empty J keeps the same
words. Measure the change against Edge in exact sixes with all six real tokens
remaining. A changed winner can itself be literal. One, Edge and Tie have access
to the same training source.

**Key controls.** Within the same co-leaders, count the largest shared number of
Masses disregarding positions (sum of minimum counts for each spelling), or
reverse J′ alone before the joint comparison. The second preserves all lengths,
spellings and multiplicities, but changes the order used for alignment. Neither
control alters the continuation itself. A gain over Edge alone is insufficient
for a claim about order. Repeat these three rules one position farther inside
each boundary (`deep`), excluding the immediate mismatches.

Additional comparisons use each part of the ranking alone, nearest total length,
latest supporter, or as many of the earliest co-leading sites as Tie kept. As a
stronger rival, rank co-leaders by counts of their first one, two, three, four,
then five positions among **all** aligned votes, using each criterion to settle
remaining ties. Compare that rule by itself and with the same Mass, joint and
reversed choices where still unresolved. Compare prioritizing positions **ahead
of** whole support on the same sites. Check agreement after restricting first by
shared Mass count and then by closest length. In this last check compare S then
the greater of F and R among the survivors, with the analogous reversal.

## Further readings

- Keep first-position results including End, two and three real tokens, whole
  answers through six including End, and paired gains and losses and pages with
  a net gain or loss on the first and sixth horizons. Count the first eligible
  request per page before imposing length, and the first with a genuine decision
  about the interior. Overlapping requests and similar pages are dependent.
  Examine first changes, repeated support, far interiors, common edge lengths
  and whether the original vote proposed X.
- Use the [earlier screen](../plan.md) excluding introductions copied entirely
  or for at least 32 consecutive tokens anywhere in training. Also check P
  absent and the author's six positions absent from all 3.56 billion training
  tokens. These are retrospective checks. The exposure and answer files are
  unavailable to the writer.
- On the subset with a real tie and choice of interior, count if the reference
  occurs among **any** proposals, and among the co-leaders. For Tie's earliest
  surviving supporter, ask whether S is at least two and strictly above both F
  and R. Then a strongest match must use a new origin. Further require that
  every strongest match needs separated positions or at least two distinct
  alphabetic Masses, or both. Compare on cuts where selected witnesses for the
  controls share the same count of Masses with J, and on cuts where they share
  exactly the same multiset with J. Such subsets depend on the writer's choices.
- [Post-return comparisons](../after/plan.md) reuse all Observed and Generated
  openings. Keep all earlier words fixed. On available Renew pools, compare
  Again with extending its two edges by the same Exact first procedure among
  immediate returns, then testing the positions between those extensions. Here P
  includes any generated D and ends immediately before the return. There is no
  One override, so use W = 0 in the trim. Compare the interval left by just the
  original renewed B and C as well. Keep Again where renewal was unavailable.
  For Generated, all preceding generated words including X must have been right.
  Check the known example separately.

## Development that informed this choice

Among 234,165 eligible openings with six real tokens remaining, the stronger
switch gave Edge 28,682 exact continuations. Choosing by the joint ranking ahead
of support gave 28,704, with a gain of 132 on ties and a loss of 110 on sole
winners in the interior panels. Restricting the ranking to co-leaders instead
gave **28,818**, with 226 gains and 90 losses. This is why we chose the tie
intervention. There were 61,555 actual tie opportunities with a nonempty
interval, but only 1,331 had the reference among co-leaders. Edge got 511, Tie
647, the Mass control 617 and the reversal 565. On each page’s first such tie,
chosen before checking remaining length, the two rules gave 244 and 243 exact
sixes.

Choosing by earlier columns gave 28,715 exact sixes, and then using the joint
ranking gave 28,797. The corresponding first-position results were 136,438 and
136,647 out of 274,823, against 133,599 for Edge and 134,395 for Tie. The `deep`
version gave 28,821 exact sixes and allowing a new return to affect the switch
gave 28,822. We keep both as sensitivity checks.

After an observed return on development, Again, the extended edges and Tie gave
253, 269 and 269 exact answers. After a generated return they gave 936, 947
and 948. The results give little reason to expect an appreciable effect from the
residual there. We will report these outcomes even if they reverse.
