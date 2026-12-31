# Independent checks on the blind readings

These checks follow the [single-paragraph](../plan.md) and
[paired-paragraph](../identity/plan.md) plans. The verifier imports no code from
the writers, sampler, packet issuer or scorer. It reads the same input ledgers
and private packets. It supplies no evidence to a writer.

## Running the checks

Run from the repository root with Python 3.12 or later. The tests need only
invented examples. They include changes to the private key, altered report
counts, an extra field on a card and a repeated paragraph order, even after
recomputing the packet digests.

```sh
python3 -m unittest ai.training.descriptions.checks.reading.replay.test_replay
python3 -m ai.training.descriptions.checks.reading.replay dev packets
python3 -m ai.training.descriptions.checks.reading.replay dev packets --identity
```

The last two commands need the split files, writer outputs, exposure table and
issued packets under `tmp/symbols/descriptions`. Use `test` in place of `dev`
only after release. The `packets` stage leaves judgments unopened. After
recording, replace `packets` with `archive` to verify the published tables
against the anonymous ratings, or `originals` to also compare every rating with
the individual reader sheets. The verifier reports counts only. It never edits a
file or dispatches a reading.

## What is checked

- Reconstruct the primary sample, depletion of each group and every control. The
  [control search](sample.py) uses a shared first or last word to find possible
  single-word substitutions. A label of length at least two must retain at least
  one of those positions. Test every remaining difference directly.
- [Read training labels](ballots.py) sequentially and assemble substitutions
  from left to right. Recompute the widest-site votes, unchanged donor, changed
  winner, tie order and reporting groups on sampled pages.
- [Recover primary tickets](delivery.py) from the displayed paragraphs and
  descriptions. Reconstruct the private aliases including separate End and
  cutoff states. Check the digest list, packet order, load balancing, two
  distinct readers per displayed text and one display per article per reader.
- [Check paired articles](contrast.py) against the main reservations and the
  hash order for retaining unique sources. Verify the single alphabetic
  difference, the presence of each fixed word, the literal evidence margin and
  the full matching flanks including coincident boundaries. Search alternate
  positions on the chosen articles for a stronger alignment. Verify frame order,
  quotas and article isolation.
- [Recover both orientations](paired_delivery.py) from the two paragraphs on
  each card. Check that each reader sees at most one suggestion across all
  subjects sharing a frame.
- [Check every rating](records.py) before recomputing
  [single-paragraph](results.py) and [paired](paired_results.py) counts.
  Agreement counts distinct displays. Writer denominators include the eligible
  abstentions. Reader omission removes entire articles, pairs or matched frames
  from the relevant comparisons.
- For the single-paragraph scores, join the page and revision identifiers in
  `tmp/symbols/links` to the first paragraph's overlap entry in
  `tmp/symbols/prose/overlap`. The ordinary, changes and novel subsets labeled
  `clear` have neither a whole-paragraph match nor a shared 32-position span
  with training. This check runs after packet verification.
- Recheck the `selected` writer's exposure file separately for
  `ordinary_selected_novel`. Limit that count to ordinary articles already
  drawn. The original novel panel uses the `repeated` writer's file.

## Scope

The exposure search outside the supplied paragraph and the reverse-movement flag
come from the original ledgers. The [site audit](../trace.py) checks training
paragraphs and the [identity draw](../identity/draw.py) enumerates other frames,
alternate article groups and ties. This verifier checks the supplied witness
pool and the chosen identity groups. It cannot establish reader independence,
correctness of any judgment or representativeness of the enrolled articles. The
number of articles checked measures audit coverage. The outcome tables measure
how often the writers met the reading criteria.
