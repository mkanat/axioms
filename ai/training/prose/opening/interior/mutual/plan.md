# Can two unresolved sets of proposals constrain each other?

This follows the [fallback check](../resolve/plan.md). On 2026 development, when
the original two-ended alignment and One both tied, the interior rule recovered
574 exact sixes to One's 374. These decisions resolved each tie separately. This
experiment aligns the **sets of possible replies** to see whether each contains
useful evidence for the other. The
[paper](../../../../../symbols.md#alignment-of-collections) allows the same
positions to be considered in different Collections. Here they are possible
continuations of one visible prompt. This application to two votes is our
extension.

The plan predates reconstructing the sets and measuring the new choices on
either split. We have seen the earlier results, the count of double ties,
lengths, support and exposure totals. The new test remains closed.

## Two sets at one cut

Use the same active ties as [the paragraph transfer](../plan.md). Require a tie
in One as well, on complete replies through six or earlier End. Number the next
six positions +1 through +6. The held-out words at those positions are
unavailable until the final scoring pass.

- Let A be the complete set of leading literal continuations at the longest
  observed suffix W. Count every training occurrence. Resolve an ordinary
  remaining tie by earliest training occurrence.
- Let G contain all co-leading proposals of the two-ended alignment. Keep
  returns of X as position symbols when counting votes, then use their surface
  spellings when comparing the two sets. Distinct symbolic proposals can give
  the same spelled reply. When choosing among a subset of G, use the existing
  interior rule Tie on the supporting sites in that subset. Retain an
  earliest-site control in G.
- A physical observation can belong to both searches. For the main check,
  require a literal co-leader to have at least one supporting site **in a
  training article outside every retained alignment article**, including those
  of the lower-ranked proposals. Let D be those co-leaders. Keep the original
  literal winning count fixed. Do not promote a lower-ranked reply. Use the
  earliest qualifying outside supporter when choosing from D. This controls
  direct reuse of the same article as evidence on both sides. Related and
  duplicate wording can still occur in different articles.

## Choices and controls

The primary comparison requires the entire surface reply of a member of G to
appear in D. Restrict G to those proposals and resolve with Tie. If none meet
the condition, keep the original Tie answer. Compare this with unaltered Tie
over all double ties. The overall reference rule is `both_tie` in the
[fallback check](../resolve/plan.md). Other cuts remain unchanged.

Compare also in the reverse direction. Among D meeting the same requirement
choose the earliest outside supporter, keeping One if there is no common answer.
The reference on these cuts is One. Repeat with A in place of D, allowing both
votes to come from a single physical training observation. Also check the effect
of taking the earliest available outside literal irrespective of any agreement.

For a secondary comparison allow **partial** agreement. Among pairs of offers
maximize the number K of consecutive equal positions from +1. A complete match
through any earlier End receives K = 6. Retain every proposal participating in
at least one maximizing pair, without a bonus for appearing in many such pairs.
Resolve on each side as above. Zero agreement leaves the original choice alone.
When K = 6 this gives the complete comparison. Inspect the intermediate case
`0 < K < 6` separately.

Use the same outside restriction while reversing the real words of each literal
reply, keeping any End at the end and restoring the original order for writing.
Separately count shared Masses with multiplicity regardless of position. Count
End once when present. For the latter comparison also give full credit for equal
multisets. Include the earliest alignment contributor on the forward comparison.
Keep the control on each side when agreement is zero. We compare rules on the
identical writing opportunities.

## Measures and checks

Report exact sixes on requests with six real positions left, paired gains,
losses, direction by article, first double tie per article before imposing
length, first and later paragraphs, and the usual overlap screens. Also count
agreement at the first position including End, two and three real positions and
through End or six. Assess availability of the author's answer in A, D and G
after the decisions are written. Report changes in the subsets admitting outside
agreement. They may be rare and are selected from the visible evidence. Complete
exact agreement necessarily chooses an observed sequence. Accuracy alone cannot
identify Meaning or establish that similar words reflect independent facts.

Recount all W occurrences, including high-support endings. Reproduce the earlier
winners before using either set. Check the procedure on small inputs and
directly replay a sample of real votes in Python. Use the common scorer to check
overall changes of the main comparison.
