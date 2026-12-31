# Does counting after an origin help beyond frequent spellings?

On calibration openings with
[tied literal continuations](refine.md#open-continuations-on-a-tied-first-column),
counting occurrences directly after Y gave a large improvement. A frequent Mass
might win this comparison just by appearing in many columns. This is a
supplementary control motivated by that result.

Keep exactly the original tied alternatives. Break each tie using one of the
following counts across both training editions. When a count also ties, use the
original literal order.

- Use the count of all positions occupied by each Mass, wherever it occurs.
- Count the Mass one position before Y, or two positions after Y.
- Count the Mass one position after Y. Check this reproduces the already issued
  decision.
- Retain the earlier alternative counting responses after the matched ending
  with its first token removed.

Count End once per training paragraph when counting positions throughout the
text. End can appear after Y and cannot precede it. Keep the subset without End
among the alternatives for a separate comparison. Use the same unpaired held-out
openings and the first position only. The main comparison asks whether counting
after Y gains more answers than counting anywhere on eligible Simple English
openings. Report both directions of change and articles helped and hurt. This
check measures the effect of a position among already observed answers. It makes
no attempt to place an unfamiliar word.
