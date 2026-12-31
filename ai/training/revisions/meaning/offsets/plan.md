# Does a change elsewhere make an exchange more informative?

This follow-up was planned **after** the [initial protocol](../plan.md) and
inspection of its dictionary scores, **before** obtaining test articles,
editorial destinations or reading judgments. It leaves the initial choices and
scoring programs intact. The hypothesis comes from
[positions relative to the sentence boundaries](../../../../symbols.md#direction)
and [alignment of Collections](../../../../symbols.md#alignment-of-collections).
A paragraph is the containing Collection.

## Observation motivating the test

One of many initial diagnostics was to count pages where the position of the
replacement relative to Start differed between versions. For 353 original
spellings this preferred a Wiktionary synonym over an antonym 61.55% of the time
when averaged within spelling with half credit for ties. Counting isolated
changes instead gave 43.69%. When both alternatives had equal total page
support, there were 94 wins, 105 ties and 53 losses by the Start count. These
observations helped choose this follow-up and cannot validate it.

One possibility is that isolated changes include corrections of fact or time and
larger rewrites preserve more of the earlier claim. Another possibility is that
movement of the occupied interval relative to the paragraph boundaries provides
more specific evidence, even after controlling which parts of the paragraph
changed. Test these separately.

## Fix contrasts in the training observations

Consider a change of a word or Collection X to Y. Record the length of the
preceding part of the paragraph and the length of the following part, once for
each version. Thus a wider Y by itself changes neither measurement. Compare the
full text before and after the span separately. Equality includes case,
punctuation and word order. The two exterior words immediately before and after
the span are already identical under the
[original extraction rule](../plan.md#finding-two-different-masses-in-the-same-positions).

- **Displaced** means at least one exterior length changed.
- **Aligned** means both lengths stayed the same but the exterior text changed.
- **Isolated** means the entire exterior text stayed the same.

For a given original X, consider both X to Y and X to Z, or both Y to X and Z to
X. Require each exchange to occur **exactly once** in the training inventory, on
different articles and with all words lowercase. Each of the three spellings
must pass the strict screen against both others. Y and Z contain the same number
of words. Require at least eight ordinary pages for each term, total ordinary
pages of Y and Z within a factor of two, and exactly the **same positive number
of shared signed positions** with X for each, after removing pages common to
each comparison. A development feasibility check considered scores differing by
up to a factor of two. Exact equality left enough comparisons and removes a
positional advantage for either side.

| Group    | First alternative Y | Second alternative Z | Interpretation                                                                                |
| -------- | ------------------- | -------------------- | --------------------------------------------------------------------------------------------- |
| position | Displaced           | Aligned              | **Primary**. Require exactly the same sides of the text to have changed in both observations. |
| other    | Aligned             | Isolated             | Does changed exterior text alone help at fixed distances?                                     |
| joint    | Displaced           | Isolated             | Does the combination help?                                                                    |

Choose one match per X and group by a fixed hash of X's ID and the sorted
observation addresses. The matching side is relative to the written order,
regardless of the chronological role of X. Change of distance can accompany many
other changes. These are comparisons of evidence, with no causal claim.

## Two outcomes

1. **Preservation of the assertion.** Use the
   [original blind protocol](../reading_protocol.md) and [rubric](../rubric.md),
   changing the packet directory in each task to
   `tmp/symbols/revisions/meaning/offsets/test.panels/`. Use fresh sessions.
   Draw up to 128 items in each group in table order. Exclude all source pages
   and all constituents of the three expressions of every primary reading item.
   Never reuse a constituent or a source article across the follow-up groups.
   Never reuse either acquisition article. Select unseen uses by the same
   lowercase, repetition and immediate-neighbor screens as in the initial study.
   Use the same paired tally. The primary outcome counts two readers' E
   judgments for Y versus two readers' E judgments for Z, with both alternatives
   judged in the same context by different readers. In these reading tables
   `proposal` denotes Y, `positions` denotes Z and `full` indicates that Y and Z
   had at least 64 ordinary pages each before joint-page removal. Every item
   passes the `matched` twofold frequency check by design.
2. **Transfer to new positions of X.** For every selected training comparison
   predict signed positions of X using Y, separately using Z. Compare with new
   independent ordinary occurrences of X. This includes origins unavailable for
   reading and can reuse expressions from the readings. Exclude all article
   sources of both reading studies. The **new** row in **position** is the main
   transfer comparison. No dictionary, destination or reader decision enters
   this calculation.

For transfer, collect Y's and Z's ordinary columns from the initial independent
training samples. Remove each donor page also sampled for X. Before reducing
exposure, verify the original tie on shared positions, excluding shared pages
from both halves of each comparison. Keep the same number of pages per donor, in
the original sampling order, at least eight and at most 64. Take each observed
pair of a Mass and a signed position once. Remove every position present in X's
own full ordinary sample or at **any** exchange involving X, in either
direction. The original signed match includes the Start and End markers. Exclude
these markers from possible forecasts because the target has two actual
positions on each side. Also exclude any single-word X or alternative for that X
from the forecast vocabulary, since the site filters preclude those occurrences.
Record the two resulting sets before reading test text.

On the held-out articles use only unchanged paragraphs clear of known
repetitions. Require a single lowercase X with at least two actual positions on
each side, an immediate-neighbor pair unseen in exchanges of X and no occurrence
of any proposed alternative for that X. Keep the first such use per page, then
at most 64 pages by the original transfer study's sampling hash. Count
confirmations of each proposed set among X's observed distinct signed positions
at −2, −1, +1, +2. Give each X one win, tie or loss by the larger count, ties
receiving half credit. A spelling with no eligible use has no outcome.

Recheck with all available donor pages, all positions including the previously
observed, reflection, and by proposing each donor word at every offset before
removing known positions. The last control can score the same word at multiple
positions. Match the number of offered new positions exactly by removing common
proposals then thinning each side to the smaller count by hash. Repeat on full
samples of 64 for all three terms, where neither donor lost any page to X, and
on a panel disallowing any repeated constituent, acquisition article or held-out
article within each group. Ordinary training sample articles can still overlap
between comparisons. In the latter panel select eligible comparisons by the
comparison hash and remove previously used held-out articles before scoring the
next comparison. Report exposure and transfer to words outside all the readings
separately.

The first outcome tests substitutability in context. The second tests Mobility
at a different set of uses. Success in one need not imply success in the other.
