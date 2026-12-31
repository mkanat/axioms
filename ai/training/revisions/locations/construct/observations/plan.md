# Did the earlier wording persist on other pages?

The [construction](../plan.md) and [return](../confirmation-plan.md) rehearsals
exposed a problem. An earlier paragraph can supply an interval perfectly
consistent with its old position, even if the actual later writer omitted it.
Can we use the natural observations on the training pages to help decide which
intervals to leave empty? This supplement follows the first development results
of those comparisons and precedes reading any test examples or training this
procedure.

## Evidence

Use all earlier and later first paragraphs in the
[shared training corpus](../../../../corpus/revisions/README.md). There are no
artificial omissions in either training version. Each page contributes at most
one observation per comparison. Use full exact Masses, including punctuation,
capitalization, Start and End. Count ordered Collections at their observed
positions.

Let `D` be an earlier Collection that the primary writer proposes in a gap. Let
`L` and `R` name its earlier adjacent origins. The two competing observations
are the filled interval `F = L D R` and the empty interval `E = L R`. In a
second comparison extend `L` to include one more preceding position and `R` one
more following position when available, stopping at Start and End. The extended
context comes entirely from the earlier paragraph. Record widths one through
four for `D`. Outside those widths keep the primary proposal in the main
comparison. Earlier text and already issued gap positions identify the requested
Collections. No later spelling that was concealed, treatment name, expected
answer, date or score enters a query.

1. Count pages where `F` occurs exactly once and `E` is absent in the earlier
   version. Count **retention** where the later version also has exactly one `F`
   and no `E`. Count **contraction** where it has exactly one `E` and no `F`.
   Keep all other outcomes separate. Count identical and changed lead versions
   separately among retentions.
2. Reverse the direction. Count pages changing from exactly one `E` with no `F`
   to exactly one `F` with no `E`. Reversing the direction tests whether
   frequent **expansion** would have been just as informative a reason to
   suppress a proposal.
3. For a position-free control, count pages with one occurrence of `D` in the
   earlier text. Record its disappearance from the later text and its survival
   anywhere in that text. Independently check a control on the same pages as
   step 1 where the endpoint requirement is removed only for the later text.
   This distinguishes evidence about a spelling's disappearance from evidence
   about a change to a particular interval.

Writing the training comparisons as a compact list of ordered local IDs permits
identical recounts for new input requests. The procedure consults only training
observations. A requested Collection appearing in two evaluation questions has
exactly the same training record as it would have if requested alone. No
evaluation page updates that record. Case-sensitive spellings are now needed to
identify the same Mass on training pages. The transfer rules of the
[original blind writer](../write.py) stay fixed.

## Decisions

Run this supplement on each of the **four first-paragraph presentations**, the
same unit as the training material. Do not pool these presentations. The primary
writer is the [original first greatest alignment](../plan.md). Keep the
early-to-later direction fixed and permit each of its transfers to be declined
independently. No new transfer can be added.

- **Primary check**. Suppress the proposed span if at least one training page
  shows contraction and none shows retention of the narrow interval. Unobserved
  intervals supply no reason to change the decision.
- Separately require two occurrences, use a majority of contractions over
  retentions, or use any contraction. Repeat the original check on the wider
  interval and require both the narrow and wide checks in another comparison.
- Use only changed leads for the retention count, or replace contractions with
  the reverse-direction count. Compare the two spelling-only disappearance
  checks on the same no-counterexample principle. Demand at least one prior
  retention in a separate, deliberately restrictive control. It can withdraw new
  intervals and those outside the observed widths.
- Also apply the primary suppression to just the proposals on which all greatest
  alignments already agree.

Compare entire paragraph accuracy, gains and losses against the original methods
on all rows and both-copies-wrong rows. Keep changed and unchanged versions
separate. On untouched presentations count exact damage. On gap decisions count
proposed spans, support, disagreement, exact missing runs withdrawn, wrong
proposals withdrawn and insertions in clean gaps withdrawn. These questions use
the same previous version and the same visible later paragraph. They differ only
in how a prior use of the interval on another page is allowed to constrain a
transfer. A date is available only to the scorer. Evidence of editing,
formatting and differences of extraction are all possible sources of the
observed changes.
