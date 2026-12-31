# Recounting omitted words after resolving ambiguous positions

This is a planned follow-up to the [initials writer](../../plan.md). The
[symbols paper](../../../../symbols.md) proposes aligning Collections by their
observed positions and using what we infer to revise the alignment. Here we ask
whether an improved assignment of initial letters also teaches us which words
can occupy an interval without supplying a letter. A set of words with that
property can in turn affect how we write the next Mass.

The rules below were fixed after inspecting the training counts and the parent's
development results, before scoring this extension. The test articles were
already used by other studies, including the original writer. Treat these as
paired descriptive comparisons. No test answers select a rule.

## What changes

Keep all 1,481,975 training positions with a successful projection. Assign each
one once per method, using the [parent's readings](../learn.py).

- **near** takes the nearest possible words reading backwards from the final
  neighbor.
- **keep** uses the largest number of contributing words outside the omission
  set learned from all training examples with just one possible alignment. Ties
  retain the first backward choice.
- **cross** resolves each ambiguity using the unambiguous positions and omission
  marks learned on the other half of the training articles. Use the first pass
  only.

For each method, count which interior words contributed an initial and which did
not. Keep the original criterion of ten or more omissions and strictly more
omissions than contributions. Only a word beginning with an ASCII letter can
change a sign. Use the new set throughout the last eight visible positions. Stop
after this recount. No subsequent writing or scoring can alter an omission set.

Cross all three choices of contributing positions with all three sets of signs.
The first name always gives the positions, the second the signs. This keeps
position selection separate from learning new omission marks. Derive each
pattern's total on **all 40,287,470** training marks, including positions that
produce no initial form. Recompute the most frequent exact first token, pair,
and set of contributing positions under each treatment. Ties take the first
spelling in ascending order. Check the complete original training columns and
the three sets of outputs under old signs against the earlier calculations.

## Tests

Use only the prefix through the opening parenthesis to write. Preserve the
[original writer's rules](../../plan.md) for choosing a literal continuation,
switching to a generated one, and checking other occurrences of the preceding
word. Rebuild Literal's pattern fallback under each set of signs. It can change
only when no repeated final literal Collection is available. Save all answers
before scoring. Count an empty answer as a miss.

The **primary comparison** is **cross-cross against cross-near** on exact
two-position Prefer completions after every opening. A gain would show an effect
of recounting beyond changing the assignment. Compare keep-keep against
keep-near, cross-cross against keep-keep, and both against near-near. Repeat at
one position and without Prefer's extra check. Report Literal alone and the
diagnostic restricted to actual short forms. To separate effects of the new
signs on the fallback, rerun keep-keep and cross-cross with the old literal
alternatives and shares. Also compare proposed letters on each assignment's
original two-position Prefer occasions, keeping the old Literal elsewhere or if
projection fails.

Report gains, losses, and evidence of concentration by article. For two-position
Prefer also separate ordinary continuations from actual short forms, the first
opening on each page, articles' body paragraphs, and the existing passage and
spelling checks. Separate actual forms absent in training after folding case
from unprompted proposals with that property. Count the latter even when the
author wrote something else. Distinguish changes due to switching, replacement
letters and the literal alternative itself.

Check the omission sets directly on every distinct **position** in the interior
of an evaluation example having exactly one legal projection. Exclude words
whose first character is outside ASCII letters. The trial is a visible word and
its contribution or omission within that sole projection. Score a marked word as
predicting omission, an unmarked word as predicting contribution. Compare near,
keep, cross, the unambiguous training set alone, and a simple lowercase test.
Also count one example per word and short spelling in corpus order, and repeat
on examples outside the flagged paragraph or 32-token overlaps. These are checks
of positional consistency. A unique match can be accidental and says little
about the intended meaning. The changed words may be rare or repeated chiefly in
a handful of names.
