# Will the preference help on ordinary unseen inputs?

The [same-input comparison](roles.md) showed an advantage for varying material
outside the exchange. The two required alternatives occurred on only 45 inputs.
They sometimes had very little support. This is a final test of using that
preference as a practical rule **without** requiring paired alternatives to
exist.

Use the Brown and Books test files. We have seen the earlier results and other
studies have used these files. We have not applied this search to them. Remove
normalized word sequences appearing in either Brown or Books training or
development, as well as Tatoeba training. Use the
[original sampling rule](plan.md), dropping from Books any source also offered a
change in Brown. Record coverage on all eligible rows and draw the first 64
proposals per file in the same digest order.

For each such input, apply the original rule. Independently try that same rule
restricted to cases where **the new Collection does not cross any other**.
Prefer this new answer when available, keeping the original answer otherwise.
Use a fresh round of four blind agent readers with the same
[rubric](reader.txt), two per distinct display and at most one answer per source
per reader.

The primary comparison is whether the preference improves the number of
agreements on the same Meaning or a corresponding assertion and question across
all proposals. Also report those where it changes the answer, and the results if
choosing to abstain on all inputs without the preferred type of change. Separate
questions from other changes and check readability.
