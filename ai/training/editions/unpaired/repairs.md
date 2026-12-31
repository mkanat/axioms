# Which exact requests did a repair rescue?

The [plan](plan.md) compares totals along three paths from Second to Oracle. The
net difference can hide very different changes on individual prompts. We added a
[cross-tabulation](repairs.py) after fixing that plan and before scoring the
complete pilot or opening either new text.

Use the original saved answers for Strong. Match the original scorer's totals
for each method before making any new comparisons. For each direction and each
of the seven named panels, divide the requests by whether First, Second and
Oracle were correct. For example, `1 0 1` means that Second lost a correct First
answer that is recovered using the full editorial pairings. Within each group
count the eight possible outcomes under three different repairs.

- **Verified** keeps only the correctly discovered pairs.
- **Source** keeps every discovered source row, repairing incorrect assignments.
- **Target** keeps every discovered target row, repairing incorrect assignments.

The columns following `n` are disjoint. For example, `source` means a success
with that repair alone and `source_target` means that those two succeeded while
Verified failed. The `none` column restricts to requests missed under all three
repairs. The sum of the eight counts is always `n`.

This lets us see when replacing a wrong partner suffices to fix the wording. If
none of these changes suffices but Oracle gets it right, a larger collection of
true pairs helped on that request. It does not tell us that every missing pair
was needed or that adding any more data would help. Some correct replies can
disappear when more evidence becomes available.
