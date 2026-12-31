# What changed during development

These checks used calibration and development while designing the
[experiments](protocol.md). They explain the choices fixed before the reserved
evaluation. They are not independent confirmation. All counts below use the main
publication order, with ordinary English as the single-unit source and Simple
English as the two-unit source. Both directions are evaluated.

## How much of the agreement is local?

| Population                                              | Calibration | Development |
| ------------------------------------------------------- | ----------: | ----------: |
| Paired pages                                            |       8,806 |       1,795 |
| First ordinary unit eligible                            |       8,439 |       1,720 |
| First two Simple units eligible                         |       6,498 |       1,345 |
| Both eligible                                           |       6,355 |       1,314 |
| Unique placement with agreement on both sides           |       1,212 |         248 |
| Same words all the way to both ends outside that change |         139 |          29 |

Supplying the first English unit does not identify a unique intended split. As
one check, **Across** chose both the exact interval and the exact words
introduced there 411 times in calibration. Only 41 of those outputs matched the
entire Simple rendering. The remaining 370 sometimes reproduced just a small
part of an opening that disagreed elsewhere.

Counting the site alone gave 515 hits, and counting the replacement alone
gave 434. When the true site was supplied, the same procedure recovered the
exact replacement 614 times. The ceiling for a procedure that only repeats
observed changes was 788. The other 424 changes had never occurred in the
observations.

| Source of evidence                                                      | Exact splits / 1,212 | Exact joins / 1,212 | Both on the same page / 1,212 |
| ----------------------------------------------------------------------- | -------------------: | ------------------: | ----------------------------: |
| Left flank                                                              |                  133 |                 266 |                            72 |
| Right flank                                                             |                  332 |                 265 |                           137 |
| Prefer both flanks in one observation (Joint)                           |                  389 |                 564 |                           364 |
| Allow different observations (Across)                                   |                  411 |                 564 |                           378 |
| Ask the reverse writer to restore the input                             |                  371 |                 439 |                           309 |
| Joint with additional observations on unpaired pages                    |                  384 |                 525 |                           331 |
| Across restricted to full agreements and protected spellings (Conserve) |                  135 |                 138 |                           126 |

Across gained 36 and lost 14 splits compared with Joint. The equal join totals
hide 28 wins each. Development gave Across 77 splits and 87 joins, Joint 70
and 92. These outcomes led us to retain **both** as the primary direct
comparison. Requiring an inverse when possible and adding more observations
proved unreliable here. Restricting the evidence was costly on local matches. We
kept Conserve as an alternative for asking readers about complete claims.

### Why we screen for reuse

The same exchanges with nearly the same immediate neighbors contributed many
successes. For example, 362 of the 411 exact calibration splits occurred among
520 cases with a four-neighbor frame seen in paired training. New frames gave 49
exact splits in 692 cases. The alternative screenings below are defined in the
[protocol](protocol.md).

| Screen                                                                | Calibration splits | Development splits |
| --------------------------------------------------------------------- | -----------------: | -----------------: |
| All unique placements                                                 |        411 / 1,212 |           77 / 248 |
| Single, pair and both component units new                             |           95 / 717 |           22 / 158 |
| First fresh frame, removing ten frequent changes                      |           59 / 675 |           16 / 157 |
| Also require unseen component units and frames absent from both banks |           14 / 553 |            4 / 124 |

This motivated separating transfer to a new occupant from exact recovery of a
recurring editorial pattern.

## Does the signed position of an earlier word help?

The observations yielded 56 kinds of exchange where the **first opening word**
varied and at least two alternatives occurred on three or more pages each. We
used another 97,854 training pages on which one of the relevant words opened a
later unit. They supplied no unambiguous direct exchange. Giving the true change
except for that first opening word isolates a small decision.

| Evidence for the missing word                      | Calibration / 309 | Development / 71 |
| -------------------------------------------------- | ----------------: | ---------------: |
| Common alternative for this change                 |               247 |               52 |
| Earlier word anywhere                              |               256 |               54 |
| First earlier word alone                           |               266 |               56 |
| Earlier words at signed distances from either edge |               279 |               60 |
| Reverse the signs                                  |               241 |               54 |
| Shift all earlier words by one with wraparound     |               263 |               60 |

The signed decision gained 28 cases and lost 5 against position-free evidence on
calibration. It tied the displacement control on development. The narrow
diagnostic also did little to solve a full request. Adding the contextual
opening to Conserve moved exact calibration splits from 135 to 134. Falling back
to Conserve's original word when signed evidence was absent gave 136.

## What can be constructed with recurring positions?

Three observations changed the direction of the investigation.

1. **A short passage can change order.** The most frequent reordering with both
   markers present in training moved `B` in `A ( born B ) C` to the end of a
   second unit. The construction applied to 540 calibration openings. In 539,
   neither `A` nor `B` had been used in that role in the 88 observations. All
   540 outputs returned to the original wording when the placement was learned.
   Inserting at the first occurrence of the common beginning of `C` also
   recovered all 540. Inserting at the most frequent earlier length
   recovered 216. Exactly one proposal using the signed opening matched the
   other full account.
2. **A repeated word can have a new spelling.** Eleven observations placed a
   word immediately before `(` and repeated it after the new boundary in an
   exchange of `who`. The immediate neighbors of `who` in those observations
   licensed 215 calibration splits. Other occupants of the same changed position
   supplied enough additional neighbors to license 444. Reversing the flanks
   licensed none. The 444 included 147 repeated spellings absent from the
   training introductions. All 444 splits returned exactly. They yielded no
   exact local rendering in the other publication, a reason to check acceptable
   alternatives separately.
3. **The order of two changes can matter.** Repeating the earlier occupant, then
   moving the inner Collection, produced 132 triples. The reverse order removed
   the original anchor. Using the first position after the unchanged `A` in its
   place produced 119 triples. All 119 recovered their source uniquely without
   the order supplied. The two paths then agreed up to exchanging the final
   units. Choosing a context-dependent opening instead of copying left 112 such
   agreements. A fixed ordinal also recovered all 119 through its own decoder,
   and 67 through the transported-position decoder. None reproduced the
   corresponding three units of the other account.

Finally, the best observed relative position for repeating a word recovered 161
of 245 actual next words when an uncommon repeat was known to occur and the
anchor was present. The first supplied word alone got 66. On **all 8,439**
openings the same relative-position proposal got 165 and the first word got 440.
That reversal made it important to report complete denominators alongside the
narrower questions.

We exercised the anonymous reading assignment with 257 calibration and
development subjects and 865 distinct proposed texts. Each packet contained 72
or 73 different subjects. No reading judgments from this exercise entered the
final study.
