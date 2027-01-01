# Which two uses of the same word go together?

Plan before grading. The
[earlier study of 16 spellings](../../../../senses/README.md) already found that
joint placements sometimes distinguish readings. This experiment changes the
sampling and the question. It uses a new examiner on the previously studied
Brown texts.

Use the five outer folds of full Brown. Match SemCor annotations to the same
Brown document by a unique five-word window in its alphabetical text. Keep
unambiguous single-word noun and verb tags with one positive sense number.
Require four documents, equal observed lowercase spelling, lemma and tagged part
of speech, two uses apiece of two different senses. For each pair of senses take
a deterministic collection of disjoint quartets within that pair. A use can
recur for another sense comparison. Separate questions where all four immediate
contexts are disjoint in words. Keep the same questions for all training sizes.
Neither tags nor any of the four documents can supply training placements.

There are three ways to divide four uses into pairs. Compare the sum of the two
within-pair Similarities and split credit equally among tied leaders. Random
pairing scores one third. Use exact comparisons. The score gives no advantage to
guessing the most frequent sense. It does supply the two-plus-two structure, so
this does not discover the number of meanings.

For each occurrence center the matrix on its spelling. Compare two uses by the
common fraction of the union of **other** words that fit their immediate
surroundings. Test the two sides separately, their intersection regardless of
source occurrence, and joint witnesses in one row. Also count identical
neighbors in corresponding positions. Compare the following fixed orders, using
the next score only on ties.

- Intersection, separate sides, literal matches.
- Joint witnesses, then the entire previous rule.
- As a control, use the joint witnesses of the reversed neighbors first, then
  the same fallback.

Directly report coverage, wins and losses relative to the first order and score
per spelling as well as per quartet. The key question is whether observing both
sides together improves performance on the same cases, especially those without
a common immediate word. Compare all five Brown excerpts' training sets
separately on those full held questions, full Brown training and a larger
independent set of books. Use the first 1,218 training books in the local PG-19
order (roughly 100 million supplied tokens), omitting exact normalized test
rows. Treat the books as a change of source as well as scale. Report fold
variation and the number of separate spellings moved. A convincing gain would
survive the unrelated-neighbor control, appear in a majority of folds and span
multiple spellings. No result is fed into training.

## Replication after the first book sample

On the subset with no shared immediate neighbor the first book sample gave
37.21% with joint witnesses and 36.33% with independent intersection. Check the
next two batches of 1,218 books each, separately on exactly these questions. As
a conservative confidence check, require the three sources to select the same
unique answer without fallback. For the joint rule also require positive joint
overlap for **both** chosen pairs in all three batches. Compare with the
separate-side rule on the same cases and report abstentions. These are new
training books and previously inspected test questions. No labels are used to
form or select an alignment.

## Sensitivity after the book replication

Because several questions can involve the same spelling, average results at the
spelling level across folds as well as by question. Check how much is lost when
dropping the single most favorable spelling. Also record how often the joint
rule and the separate sides independently give the same unique decision in all
batches with positive joint evidence for both pairs. This is an exploratory
diagnostic on the same questions.
