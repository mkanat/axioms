# Checking the omission rule on disjoint article and abbreviation groups

The [primary plan](plan.md) stays fixed. The development portion of its
independent omission check contained just 25 interior positions at which a
recount changed the prediction. We therefore add this larger check using the
**training** material only. Its design follows the development check and
precedes calculation of the results below. It makes no changes to the writer,
its signs or the evaluation articles.

Partition alignable training examples by the first or second pair of article
portions and by the parent [two-way split of short spellings](../predict.py).
Use each of these four groups as a source. Check it only on the group having
**both** the opposite article half and the opposite spelling half. Each interior
position can supply at most one answer. A source group cannot use the short
spelling or the article of its check. A word under test can itself occur in the
definitions or other positions of a source article. The same page or spelling
can appear on opposite sides of different comparisons, and overlapping passages
can remain.

Learn near, keep, and cross omission sets afresh on each source group. Within
the group, let the two article portions provide the two banks needed for cross.
Omission sets used to resolve ambiguity have the same scope as their
corresponding positions. The keep rule can use both portions' unambiguous
observations, while the cross rule can use only the other portion's unambiguous
observations. Keep the threshold of ten in every group. Training on a quarter of
the original data reduces support for ordinary words as well as for repeated
names.

For all unique projections in each check group, inspect every interior token
beginning with an ASCII letter. The main contrast is omission accuracy of cross
versus near after recounting. Also compare cross with keep and the
unambiguous-only omissions, and report a lowercase control. Show each group, the
total, and one trial per word and abbreviation in corpus order. Count omission
predictions, correct omissions, all correct decisions, changes, gains and
losses, and concentration by page and word. Do not tune any treatment on these
comparisons. These are positional checks, with no evidence on novel writing
beyond what the separate primary study supplies.
