# Can a movement expose a word?

This is a follow-up to [Wordspaces](../wordspaces/stream.md),
[unspaced exchanges](../unspaced_rewrite/README.md) and
[changing End](../questions/README.md). Their results and selected examples were
already known. Here we change the unit of the _movement itself_. We looked at
training strings, scores and examples on development, and the supply of test
inputs including counts by initial inferred spelling. We have not scored a new
rule on the test divisions or writing panels. The additional 800 inputs are
selected. They have no references yet.

## What can supply evidence?

Keep the [Tatoeba split](../corpus/tatoeba.md). Only lowercase ASCII letters and
row boundaries enter the first divisions. For movement and writing add just the
period or question mark at End. A row with another ending can still supply
evidence about letters. Use no internal marks, reference spaces, translations or
tags in the primary methods. A separate control provides the original word
boundaries.

Look for `A H T .` and `H A T ?` by trying **every** cut in those letters within
limits of 1–24 for A, 1–12 for H, at least two for T, at least five letters
overall. A and H are each one run, possibly spanning many unknown words. Keep
one copy of each spelling per final mark. Reject identical bodies and any pair
with ambiguous cuts. Require an A to trade places with more than one H. Admit
every H seen with such an A. This is an extension of
[alignment by Mass and observed Mobility](../../symbols.md).

## Primary comparison

Keep the initial inferred divisions as the reference procedure, `inferred`. Use
the new roles to change the first inferred unit only, then learn to write on the
revised corpus (`extend`). Apply the same divisions to each prompt. For `turn`,
allow a cut separating A and H, in either order. For `extend`, also allow A
followed by at least three letters already placed after at least two different A
at Start. In that second case require one adjacency of the parts and at least as
many occurrences of the second part alone as of the fused unit. Both use the
same earliest version of
[the question writer with a second search](../questions/methods.md). Discarding
apostrophes removes the evidence for its attached-form rule.

1. Count new cuts, correct cuts, exact word interval F1, and entire rows right
   among **all** nonempty projected test rows. A word requires both correct
   boundaries and no extra cut.
2. Use the original 240 statements and 240 questions in
   [the first independent writing panel](../questions/plan.md). Score against
   the exact answers, where both writers agreed before projection, separately in
   each direction. Count a match of the whole letter sequence and final mark.
   Also count matches requiring every projected space. Show paired gains and
   losses, coverage and proposals on requests both writers rejected. Check
   literal reuse and concentration in a few spellings.

### Why these choices?

On development `turn` added 14,969 correct gaps and zero wrong ones. Moving the
same proposed cuts everywhere hurt many occurrences inside a name. Extending the
initial cuts added 26,880 right and 16 wrong. Initial trials allowed shorter
fragments, omitted the adjacency and frequency checks or changed the position
filter. Errors included dividing `theyre` after `they` and `itold` after `it`.
Development suggested keeping the three-letter and adjacency conditions. We also
noticed that divisions can replace the leading insertion `didyou` by `do`.
Simply requiring the proposed insertion to have moved elsewhere could explain
part of the result.

On the development answers from one writer, questions rose from 39 to 57 correct
letter strings out of 76, reverse statements from 24 to 34 of 38. Only 29 and 16
of those also recovered all the spaces. A control choosing frequent first Masses
matched 57 and got 29 reverse statements.

## Comparisons and further checks

- Vary just the cuts in training, just the input cuts, or just the final
  presentation. Change just the insertion to the leading mover among observed
  insertions, then also give that rule the revised input.
- Try observed pairs only, the same revisions everywhere, and shifting the
  additional cut in the first unit. Also try ordinary adjacency without
  requiring roles (`close`), common first units per mark matching the sizes of A
  and H (`frequent`), reversing the sequence of inferred lengths, and dividing
  every four letters.
- Try the longest raw exchange on the actual letters, swapping the first two
  revised units, or using the direct exchange and first-pass writer from the
  question experiment.
- Try revising a cut that falls _inside_ A or H by reconsidering the first two
  old units (`across`). Treat the position after H as another possible opening
  and examine whether the A itself contains two A and an intervening Mass
  (`nested`). Taking three old units tended to merge words on development. The
  two-unit and nested attempts raised word F1 to 80.77 and 80.95. The nested
  control `positions` uses frequent first units instead. Two more controls drop
  the requirement for the same tail (`no_tail`) or retain only changes learned
  from the initial inferred units (`prior`). See [the code](controls.py).
- Check the [fresh challenge](../questions/position-plan.md) and the
  [Brown and Books transfer](../questions/transfer-plan.md) using their existing
  references. These panels differ in how they were drawn.

## A separate challenge on new components

Use the same one-row-per-component Tatoeba test pool. Remove all IDs from test,
challenge, revision, fresh and family in the question study. This leaves 142,668
rows. Before producing answers, compare the initial divisions as in
[sample.py](sample.py), in this order.

1. `nested` differs from `across`.
2. `across` differs from `extend`.
3. `extend` differs from `close`.
4. Both agree on a change.
5. Both retain the old cuts.

Take 160 rows per condition, 80 from each mark except in the second condition
where only 22 questions are available. Use 138 statements there. Rank by a
digest of ID, then mix the five conditions before sending ten 80-row batches to
two new agent sessions each. Give them only the source ID and original English
with the same [instructions](../questions/guidelines.txt). Report the available
and selected counts, disagreements, offers and exact changes. Compare `nested`
with `across`, `across` with `extend`, and `extend` with `close` on their
respective disagreements. Report all methods on the large unaffected group too.
This design deliberately oversamples differences. A pooled count across these
800 rows cannot estimate ordinary accuracy.
