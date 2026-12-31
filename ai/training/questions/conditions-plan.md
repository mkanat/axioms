# Does the new placement require another Mass?

This test follows inspection of the [family results](family.md), including cases
in which keeping `any` worked and replacement lost. The direction of the
asymmetry, the thresholds and the choice of counts were informed by those cases.
We explored support levels 3 through 100 and ratios 1 through 4 there. The next
test uses new references. Its primary method, denoted `realigned`, was fixed
before they were requested.

## Align, then restrict the earlier positions

At each End separately, take training rows with exactly one member of the
discovered family. Consider one beginning P at a time, either V or W in the
[triangle](family-plan.md). For each earlier Mass A count rows with P following
it and rows with either of the other two beginnings following it.

1. Admit A if P follows it at least three times and more than twice as often as
   the others put together. Count a repeated A just once per row.
2. Repeat the count, starting at Start and stopping **at and including the first
   admitted A** in each row. A later word might have borrowed its apparent
   relationship from A. Apply the same admission rule to the new counts,
   allowing both gains and losses.
3. If any of these newly admitted words precedes P in a strict majority of rows
   with P and a strict minority of the other family rows, consider P dependent
   on such a position. Measure those proportions on the full earlier spans.
   Check the actual output of the combined writer. Keep its existing word unless
   its beginning is dependent and lacks any of the required anchors before it.
   In that case switch V and W, under the same restrictions on a single site and
   witnessed spelling as before.

With full training counts, only W (`any`) in statements qualifies. This can
still make mistakes. A dependence affecting a majority is no universal
requirement. Test sensitivity to the ratio and minimum support, the sign of the
position, removing CK from the count and using only the initial question word.
Test the first pass alone and its positions under the dependency decisions of
the second pass. Keep earlier `base`, `signed`, exchange and `oriented`
procedures as controls.

## New requests

Use the [usual English filters and group winners](methods.md). We exhausted the
first set of eligible held-out W questions. For a replication take development
groups excluding the 160 earlier requests. The group IDs differ from the
previous panels. Development data had already been used for the original
experiments, so keep the replication distinct.

- Take all 570 remaining questions with W and a discovered initial mover.
  Include 150 with V, 160 statements each with V and W, and 80 rows per
  direction without the family. Require the mover on every input question.
- Also use questions from the same 59 PG-19 books as the
  [placement test](placement.md). Take every distinct eligible question
  beginning with a mover with one W, and fill to 160 with rows having no family
  word. Exclude whole sequences found anywhere in Tatoeba or among the altered
  questions below, normalizing as for the Tatoeba split.
- **Paired intervention**. In the W questions from development, try extending an
  initial mover to another learned mover. Require the second to be a second-pass
  anchor for W in statements and the first to lack that status. Use only
  extensions of the exact letters by an ending seen in at least three distinct
  such pairs. The training result is `n't`. Hold all following words fixed.
  Exclude duplicates and any normalized row in Tatoeba and take 160. Some of
  these synthetic questions may be unnatural.
- Sample with prefix `repeat/` on IDs as in [the script](replicate.py). Mix all
  natural inputs with prefix `repeat/file/`. Send altered ones to separate
  writers who never saw the originals. Use the same
  [blind writing task](guidelines.txt), two responses and complete-string
  scoring. No ratings or writer answers enter the evidence.

## Comparisons

For each source and type, give all rows, agreed responses, attempts, exact
matches and paired gains and losses. Compare against the earlier `oriented`
procedure, which changed every W to V in the new statements and every V to W in
the new questions. For W questions, check how often the new method **protects a
correct retention** and how often it loses a correct change. Show the ceiling if
the system could choose perfectly between keeping and exchanging the family word
in its existing output. For interventions require agreement on both versions and
count pairs with **both** exact. Report the independent book questions
separately, including the number of books.

### Reading logistics fixed before any new assignments

To keep the intervention inconspicuous, replace displayed IDs by hashes. Mix the
160 originals with the first 640 unpaired natural rows from the file order and
their altered versions with the other 560. Reorder each block with
`repeat/read/`. Use fresh writers in the second block. No writer sees both
members. Only the order and visible ID differ from the frozen predictions.
