# Test plan for exchanging opening Collections

I inspected the 134 ambiguous training pairs before this plan. A preliminary
check found that the two learned roles resolved 133 of them. Of these, 124
exchanged `this` with `is`. Prior reports on the same sources and the fixed
writing panels were available. This is an exploratory follow-up. I fixed the
tests below before finding new pairs in development or test, withholding
training Masses, or scoring these writers.

Use [the same letter projection and movement search](../motions.py). A witness
is a pair of strings `A H T .` and `H A T ?`. Spaces in this notation only mark
the hypothesized cuts. Require a change of letters, at least five letters
overall, 1–24 in A, 1–12 in H and at least two in T. Use the earlier
`Inventory.shared` rule on uniquely cut training pairs only. A qualifies as an
opening when it moved with at least two distinct H. Those H qualify as movers.
The positions are relative to the beginning and to one another. The spelling
supplies Mass. The proposed reuse of positions tests Mobility. Word breaks and
independent rewrites supply checks on where the analysis could support an
interpretation. They cannot establish Meaning by themselves.

## When both strings are available

Discover pairs separately within Tatoeba development and test using the first ID
for each distinct body and terminal mark. Keep all cuts of each observed pair.
Count the pairs and the number having several possible cuts. Compare those
ambiguous cases with the ambiguous training diagnostic. Count overlaps with
training witnesses. Check the two cuts on **both** sides against projected
spaces only after predictions. Keep cases with zero or multiple valid
explanations. Report concentration by exchange where exactly one is valid.

Try all cuts, the shortest or longest unchanged tail, an observed A–H pair,
either learned role alone, both spellings in the pooled inventory, and both
roles in their observed directions. Treat empty selections as abstentions.
Report single correct decisions, ties, and credit for a uniform choice among the
remaining options. Abstentions receive zero. Inspect the effect of removing the
dominant `this`/`is` exchange from the training diagnostic.

## When only the source is available

Offer a writer just one unspaced body and its final mark. Test each direction
independently. Enumerate the same allowed exchanges at the start. Compare
observed pairs, observed pairs surviving the role rule, the cross product of
learned roles, and two copies of the pooled inventory. Prefer the longest
exchanged prefix, then greater observed pair count, then the alphabetically
first output. Also admit the role writer's result only if applying the writer
again recovers every input letter and the original terminal. Test on the natural
development and test pairs. Their very selection guarantees a reachable partner.
The writer never sees the partner.

For a stricter training diagnostic, withhold all unique training observations of
each **combination** (A, H) in turn. Also exclude every witness sharing a
complete body with any held pair. Recompute roles and counts each time. Score
the two directions separately, including every withheld witness once. Count the
cases in which both roles remain available. A writer restricted to seen pairs
has no way to recover the unique exchange here. The pooled comparison tests the
value of preserving direction.

Next withhold the entire **first spelling** of each source wherever it occurs as
A or H, and again exclude shared bodies. This removes that Mass from both role
inventories. It may still occur inside a larger Collection. Do not supply its
value or length to the writer. Let any first piece move with a known second.
Compare the expected role for that second piece with the opposite role and the
union. Prefer its earliest start, then its greatest length at that start, then
alphabetic output. Count cases retaining the correct second piece. For both
withholding tests report accuracy over all witnesses and the mean of the
within-group rates, giving each withheld combination or spelling equal weight.
These are controlled tests on selected pairs.

Finally use all 480 earlier Tatoeba test prompts and 320 Brown and Books
transfer prompts. Selection and the two independent writers' answers are
inherited from [the previous study](../writing.md). Use the full training
inventory and include the three second-piece rules. After freezing predictions
count agreed answers geometrically reachable by **any** allowed rotation. Report
attempts, exact full-letter agreement including terminal on agreed answers, and
attempts on joint declines, by source and direction. Disagreements have no
reference. An exact match is one possible successful rewrite. Other outputs may
also work, and letter agreement erases word boundaries.

No tuning on these tests. Publish aggregate counts, decision checksums, commands
and fixtures. Use no translation labels, supplied grammar, word inventory or
external estimator in any writer.
