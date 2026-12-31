# Could one exchange have written the missed sixes?

This is a development follow-up. The [first counts](results/dev/exposure.tsv)
found 7,735 exact replies among 23,850,686 six-position targets absent from
training, earlier paragraphs and the visible opening. Every hit could be covered
with two or three available pieces. This is expected if a writer can insert one
supplied Collection in a training passage and copy the left and right
remainders. What fraction of the misses can that procedure even reach? Does a
change of width matter if the writer can also choose another location?

These are **upper bounds for this particular procedure**. The analysis is
allowed to ask whether a known target can be written. It cannot be used to
select an answer at a real opening. It measures a limitation of these
experiments in using the
[paper's placements and Collections](../../../../symbols.md).

## A sequence of necessary conditions

Take every actual six absent from T, E and P. Keep intact every paragraph
boundary and never make a later word of the target available for reuse.

1. Every Mass must be available. Two or three previously observed contiguous
   pieces must cover the six.
2. Write the target as `D X B`, where X is one to five contiguous Masses already
   available in the article and each nonempty D and B is present in training.
   Either D or B may be empty. X can end at the sixth position even if a writer
   would have inserted a longer Collection. This step ignores whether the
   training fragments came from one passage.
3. Let C be the actual final **three** supplied Masses. Require a training
   occurrence of `C D` as one passage. B can still come from anywhere. The
   three-position condition is shared by the [return](../../returns/plan.md),
   [opening](../../opening/plan.md) and [slot](../../history/follow.md)
   interventions.
4. Restrict to two ways of obtaining a change. For a **return**, the complete
   recipient X must be wholly before C in this paragraph. Require alphabetic
   endpoints and at least one alphabetic Mass with fewer than 1,500,000 training
   occurrences. This is a conservative ceiling for the three published rarity
   limits, even for training of up to 2³² positions. For X cut short by the
   sixth position, try all lengths up to five in the visible paragraph. For a
   **slot**, require the two One ballots to agree on `D Y B` with X and Y
   different single alphabetic Masses and a real position in B. Require Y absent
   from the article supplied so far, X already there twice and at least one X in
   the observed article with the required immediate neighbors. The left one can
   be the final supplied Mass.
5. For each possible return, require one exact earlier passage `C D Y B` in
   training with **all** of Y occurring before C in that training paragraph. Use
   the same alphabetic and rarity screen for Y and all widths from one through
   five. The exchange may narrow, preserve or widen the slot. Keep the slot
   cases from step four, whose One answer is already an actual training witness.
   This deliberately lets a qualifying return use any earlier X and Y, without
   the remaining alignment, support, tie, voting or End constraints of the
   writer.

Report opportunities, hits and distinct articles. Count cases possible only with
a change of width. For the strongest interpretation, also exclude any case
permitting a placement with no visible B. A necessary difference between two
lengths within the first six is most informative when the recipient itself has
ended by +5 and at least one later position must be realigned.

## Checks

Try all placements in the author target. Since the target is absent from T, any
matching training passage `C D Y B` must have Y different from the proposed X.
The same clause protects the case of a truncated X. Keep links to the recorded
placements in the [forward check](flanks.md) and verify that **every** correct
combined fresh reply has such a witness. Original site verification and this
search for alternative sites answer different questions.

Use exact widths only to reject impossible D, X or B. For the remaining
alternatives, use postings of three contiguous Masses in the fixed parts to
reach every candidate site. Test full equality of both fixed parts, paragraph
boundaries, earlier occurrence and the alphabetic and rarity conditions before
accepting each witness. Compare with an independent enumeration on the small
rehearsal, including every membership and width class. If the full search is too
costly, report every earlier screen and use a predetermined one-in-101 sample of
request numbers divisible by 101 for step five. In that case retain every
success for validation separately from the sample.

## Reproduction and pilot checks

This section follows the pilot. The pilot search found 188 possible cases among
59,178 fresh targets. Sixty required an exchange of unequal widths. Sixteen of
those still required some word following the exchange by position six. These are
especially small counts, and the two hits in the latter group are adjacent
openings.

After [the main checks](reproduce.md), run these commands from the repository
root.

```sh
d=ai.training.prose.combined.checks
sha256sum -c ai/training/prose/combined/checks/bound.sha256
python3 -m unittest "$d.test_bound"
python3 -m "$d.bound" dev --pilot
python3 -m "$d.bound_pilot"
python3 -m "$d.bound" dev
```

For the final test replace `dev` in the last command with `test`. The default
checks **all** cases. `--mode screen` stops at step four. `--mode sample` tests
the stated sample plus every exact hit for verification and writes the
restricted sample's scores separately. Each mode uses its own names.
`--step calculate` and `--step validate` allow counting before the donor audit
has finished and matching against its results afterwards.

The [independent pilot check](bound_pilot.py) lists all possible three-piece
partitions. Every two-piece cover also admits a three-piece partition. It
enumerates earlier Xs and every occurrence of C in the training text for each
eligible placement. It compares all 59,178 cases, including 106,721 donor
visits, with the faster [posting search](bound.hpp). [Unit tests](test_bound.py)
also remove a supporting occurrence, expose the original Y and disturb a
required neighbor separately.

In the output, `recipient` and `slot` correspond to step four and `screen` is
their union. `returned` counts the step-five return cases, `possible` their
union with the slots. `with_B` and `no_B` can overlap. `requires_B` and
`only_without_B` exclude that overlap. A slot by definition keeps B and uses
equal widths. `must_shift` excludes every eligible equal-width alternative.
`must_shift_with_B` additionally excludes every case with a possible unobserved
B. A narrower Y means the writer would have to insert a wider X.
