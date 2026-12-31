# Does the highlighted word change the passage decision?

This extra check was designed during prediction, after freezing the
[main plan](plan.md) and before looking up the test answers. It uses the same
[reading packets](reading.md) and changes no selection, display, rating or
prediction in the main study. Its purpose is to distinguish two questions that
can otherwise be easy to confuse. Is a proposed word a good local
correspondence? Does finding that particular correspondence make the whole
passage recognizable?

In each selected question, keep the exact occurrence of x and the proposed
partner y. Consider the permission to match that x to the spelling y at **any**
position in **any** offered passage. Keep other occurrences of x and all literal
agreements unchanged.

1. Remove this permission from Gap. Does the reference score fall? Does it lose
   unique first place?
2. Add just this permission to literal order. On Recovered, which never has any
   literal share of first place, does this bring the reference to unique first
   place? Some words could be essential in combination yet insufficient on their
   own.

Re-optimize the paths in all affected comparisons. The added or removed word
permission can change the best alignment by at most its own individual weight.
If the resulting upper bound for an answer already falls below the reference,
its rank relative to the reference is known. Check this shortcut against a
complete scan in one case in each panel. Report the frequencies separately for
the panel and the cases where both judgments are M. This is a conditional,
descriptive check on a deliberately chosen set of correct answers.
