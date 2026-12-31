# Can a change of origin improve writing?

[Similarity from Symbols](../../../symbols.md) lets a visible Collection supply
an origin for placing additional Masses. Begin with adjacent positions in a
paragraph. Keep all rows witnessing the whole alignment together. This stronger
restriction is a choice for this experiment. The paper also considers placements
separately, displacements, changing origins and other ways of aligning. We ask
where a writer subject to our restriction can go, then try a particular way to
change it.

This design follows the earlier development results for
[literal writing](../literal/). It precedes our new counts. Use the
[shared openings and training data](../files.md). Rehearse on the small pilot.
Repeat on the full development and reserved test sets. Record any changes before
the reserved run.

## Bounds from the author's continuation

After writing, use the widths of the exact observed endings at every cut to ask
whether **any** choices among attested placements could give the author's next
1, 2, 3, 6, 12, 18, 24, 36, 60 and 120 ordinary positions. Count punctuation.
Use every cut with enough real positions left and repeat on the clear paragraphs
without complete overlap or a shared run of 32. Align these denominators with
the [survival study](../combined/chains/plan.md). Its exact scores measure what
writers achieve. Our bounds measure what even _perfect_ choices among their
admitted rows could achieve. No author data is used to propose a reply.

1. Start from the longest visible ending on at least one or three training
   articles. For each threshold split the author's extensions into a silent
   start, joint support with the entire initial ending, support with a shorter
   positive part of it, support for the extension alone with no preceding Mass,
   and insufficient support even for the extension alone. Check the independent
   [six-position search](../overlap/) at threshold one.
2. For Three also count what can be written when a **single** site suffices
   after the threshold is applied to the visible ending. Compare committing the
   whole requested length, one Mass at a time and six at a time with a shorter
   last block. Check both gains and losses when opening the rows again.
3. Allow changing to _any_ positive suffix at any step. Keeping the threshold on
   both the old and the new Collection, count which extensions become possible,
   the minimum number of changes needed, and the minimum number of older
   positions relinquished. Count the effects of committing six together.
4. Place the actual One, One Column, Three and Three Column exact sixes within
   these bounds for both strides. Count steps until the initial evidence goes
   away. Compare with the [combined decisions](../combined/) to identify gains
   that require changed alignment or evidence. Separate the first cut where the
   original width loses three articles from the first where even a single site
   cannot be retained.

The derivations, assumptions and finite checks are [here](argument.md).

## A writer requiring three articles for the new Collection

The occurrence test in Three concerns only the visible alignment. Try applying
it also to what we propose. For the next-position arm require three articles
supporting the aligned ending followed by the same next Mass or End. For the
six-position arm require three for the ending followed by the same **whole**
reply of six positions or through earlier End.

Begin with Three's width. If no proposal qualifies, release the oldest position
and repeat until the first width that admits one. Never discard the last
position. Among qualifying proposals take the most sites then the earliest
supporting position, including End as a choice. Stop if none qualifies. This
method uses only exact matches, sets of training positions, article equality and
the existing vote. It has no learned weights. At each decision the rule
relinquishes the fewest old positions compatible with **some** supported reply.
This fact alone makes no prediction about success.

Use all pilot cuts. On each full split take request numbers i such that the
highest ten bits of i times 11,400,714,819,323,198,485 modulo 2^64 are zero.
This fixed subsample of about one cut in 1,024 limits the independent reissues.
Read only training and visible positions before scoring a response.

- Primary comparisons are next position including End against Three Column and
  exact six real positions against Three Whole. Also score through earlier End.
  Silence fails. Give paired gains and losses, article directions and the clear
  restriction. Give One as a reference on the same openings.
- To separate changing widths from filtering candidates, include ordinary voting
  at the chosen shorter width. As a second control require three sites instead
  of three distinct articles for the reply, still starting from the same Three
  width. For both controls keep the same silence rule when there is no
  qualifying width. Count cases requiring zero, one, two or more released
  positions, including silence as a separate group.
- Issue the next-position rule successively from its own words through six or
  earlier End or silence. Compare with repeated Three Column and the whole-reply
  arm. Locate the first loss of the original three-page and single-site support
  for generated words. Inspect support for the reply by itself. A new sequence
  can fail to describe the intended relation.
- Verify by independent direct counting on tiny rows and pilot evidence. Test
  the formulas separately from the vote code. These are descriptive comparisons
  on heavily overlapping cuts. The available articles do not establish which
  unseen placements would still preserve Meaning.

## Additional controls after the pilot

The small pilot showed different signs for a release of one position and a
release of several at the next-Mass vote. It also lost correct answers to
silence. Before the new full development trial, add three direct controls using
the same issued decisions. Retain the ordinary Three answer unless the joint
rule found a qualification at the original width, within one position of that
width, or at any positive width, respectively. These are exploratory. They test
how much changing the origin contributes and how much the choice to stop costs.
Keep the strict comparisons above as primary.
