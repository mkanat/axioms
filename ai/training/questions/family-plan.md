# Can changing End call for a second, distant change?

The [previous position test](placement.md) revealed 22 cases involving `any` and
`some` among 26 statements that could never match by moving a single word. This
follow-up is **motivated by that observation**. We explored training alignments
looking for such a relation. The family, edge criterion and thresholds were
chosen with knowledge of that earlier result. Here is the plan after exploring
training, before requesting any new references.

## Evidence

1. Apply [alignment by Mobility](../../symbols.md#alignment-by-mobility) with H
   from the earlier shared openings, excluding the insertion and
   spelling-changing heads. Look for `A H B X C .` next to `H A B Y C ?`
   anywhere in training. A spans one to four words. X and Y differ, X differs
   from H, and B and C may be empty. Also try `A B X C .` for the leading
   insertion with one word in A. These rows can differ in Meaning.
2. Align X and Y on their longest common ending of two or more letters or
   characters, leaving nonempty alphabetic beginnings. Require a pair of
   beginnings on its own and with at least two distinct endings.
   [The resulting graph](families.tsv) has exactly one triple U → V → W with U →
   W also present. These are `no`, `some`, `any`. Inspect controls including
   changed thresholds, dropping CK, removing as many rows at random, shuffling
   End with both rediscovered and fixed movers, and breaking the X/Y
   correspondence by permutations.
3. **Hypothesis**. V and W can express similar Meaning in different positions of
   these two constructions. U is a foil. Pool the endings across all three
   edges. Permit only resulting words witnessed in statements. The additional
   endings `body` and `where` were never observed in the V → W contrasts. This
   tests whether letter alignment from other pairs transfers. It does allow
   positions of these words within the two forms in training.

## Predictions

Run the [combined procedure](construct.py) unchanged. Require exactly one family
word in the input and the same one as the only family word in its output. Only
consider switching V ↔ W while retaining the ending. Keep the output unchanged
when this is inapplicable.

- **Primary `signed`**. At each other Mass in the output, including Start and
  End, compare counts of V and W forms in the same signed position in training
  rows with this target End. Include every occurrence. Pool endings and require
  at least three total positions. Choose the column maximizing the absolute
  count difference divided by the sum. Break ties by more total observations,
  then preserving the original. Follow its more frequent choice, retaining the
  earlier output if there is no decision.
- **Comparisons**. Keep the earlier spelling (`base`), always exchange, or
  choose W for questions and V for statements (`oriented`). For `direct`
  restrict that last rule to endings actually seen in V → W. `restricted`
  imposes the same restriction on `signed`. Other controls use the same ending
  only, omit that ending entirely from counts, omit CK from counts, pool
  distances, ignore sign, use only the boundaries, align with the opposite End
  or vote once per deciding column. Also try replacing with U when attested.
- Assess the two directions separately. Expect gains for questions containing W
  turned into statements. The reverse may often produce a second acceptable
  wording or change the implication of the question.

## New blind sample

Apply the [same filters and group selection](methods.md). Remove the 1,920 group
winners used in four earlier test panels. For statements to be written, require
a question beginning with an observed mover. Rank with the usual ID hash
prefixed by `family/`. In each direction draw

- 476 cases in the proposed direction, taking all additional endings first.
  These exhaust the remaining 476 eligible W questions. Select from 2,827 V
  statements.
- 164 in the other direction. These use V questions or W statements and test
  preservation.
- 160 without a family word, to mix the blind batches and measure ordinary
  performance.

Reorder using the prefix `family/file/`. Two AI writers per item get only
[the existing task](guidelines.txt) and the ID and text. Use the same exact
agreement, exclusion, coverage and paired comparisons as before, now with `base`
as comparator. Report additional endings separately. Check CK, training overlap
and the position immediately after H in questions, excluded from the training
discovery. Replaying the motivating sample is exploratory.

## Separate acceptability reading

Before inspecting ratings or exact answers, take 120 in the proposed direction
and 40 in the other direction per task where the original, exchanged and U
proposals are distinct. Rank by the ID hash with prefix `sense/`. Other agents
will see the source and the three proposals in hidden order with new IDs. Rate
each for English form and preservation of the proposition, allowing multiple
acceptable responses. Summarize how often both readers accept each. This is
evidence about possible uses. It shares the language model's biases.
