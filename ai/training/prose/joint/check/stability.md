# Can agreement with a smaller Collection guide a change?

In the [single-position checks](constraint.md), one development comparison stood
out. Require the primary choice to survive a joint vote using **only X and the W
last positions**. Keeping One on disagreement gave 852 hits on 4,096 sampled
changes against 738 for the primary choice and 544 for One. We chose this
comparison after seeing those development totals. Here we specify the
comparisons before measuring the controls on that sample and before any test
outcomes. It follows the paper's
[change of origin](../../../../symbols.md#3-changing-the-origin) and
[alignment of Collections](../../../../symbols.md#alignment-of-collections).

## Decisions

Retain all settings from the constraint study. The smaller Collection's vote
uses the same K and F comparisons over a subset of visible positions, then the
same vote count and earliest-address tie decision. It cannot pass the ordinary
threshold. Use its raw word to check the intact primary choice. Keep that choice
only when the words agree. Otherwise keep One. Agreement does not require the
same address.

Use the fixed sample of **original primary changes**. Every ordinary choice here
passed with K ≥ W+2 and F ≥ 1 and differs from One. Compare the agreement check
with each of the following on exactly these openings.

- One and the [twelve policies](../select.hpp) from the original writer, using
  their preserved ballots and One as fallback. Also compare every raw ballot,
  keeping One only if the vote was silent. These comparisons use training
  intervals already extracted by the independent scan.
- The raw smaller vote itself and the
  [two single-removal decisions](constraint.md). For comparison with requiring
  more matches, retain the ordinary choice only when K ≥ W+3.
- The [five reflection checks](follow.md) and the
  [six witness removals and repetition conditions](deletion.md).

Use paired gains and losses, article directions and the first sampled change per
article. Report how many decisions actually differ. These comparisons give no
information about cases where other policies could change the answer but the
primary policy kept One. Thus they cannot rank the writers on all cuts.

## Same ordinary evidence

As in the [reflection check](follow.md), measure the expected net gain over the
primary choice from keeping One equally often within each group of openings with
the same W, d, K, F, winning count, total support, tie and number of choices.
Also divide those groups according to whether One's first column was tied and
whether its winner had a single vote. Compute for each rule that can only retain
the original change or defer to One. Show separately how often the rule selects
some but not all members of a group. This is a check on which evidence the rule
uses, computed after writing.

## Stronger literal choice

When the [strongest literal control](../../literal/controls.md) and
[combined choices](../selection.md) become available, use their issued files to
repeat the primary versus agreement comparison with that stronger literal reply
as fallback. Include the selected earlier-origin, single-gap and combined
choices on the same unchanged sample. Every sample was selected against **One**
and may include proposals equal to the stronger literal choice. Retain them all.
Do not let these follow-ups change any selection.
