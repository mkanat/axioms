# One more source for the ending rule

After inspecting the two new Tatoeba panels and the screened PG-19 books, we
chose to check the **right piece alone** on WikiText-103. We already knew the
[original results](../wordspaces/README.md) for WikiText, including the large
difference in using just one side of each proposed division. We had not tried
this ending rule on WikiText. The letter divider itself used WikiText
development during its design.

Use only WikiText training observations. Project all its rows with the same
[stream helper](../wordspaces/stream.md) used on Tatoeba and PG-19. This caps
the first alignment at 400 million letters in complete rows. Use the inferred
units in **all** training rows to count the pieces. Keep the frequency proposals
and the [combined edge comparison](edge_plan.md) exactly as before.

For each proposed division `AB` → `A B`, count how often `B` appears at the end
of other, longer inferred training units. Divide by the number of times it
appears as a complete unit. Prefer lower ratios. Keep as many divisions as
possible up to the closest total number of training occurrences to the combined
rule, rounding to the smaller number if equally close. Keep every member of a
tied group or none. Both methods choose from the same fixed positions.

Compare whole-word F1 after this decision with the initial cuts, accepting all
proposals, and using both edges. Check the right piece against the initial cuts
on individual articles. Use the two official held-out splits without changing
any choices after either result. This further check concerns recovering spaces.
The separate following-word experiment uses Tatoeba and PG-19.
