# Where do the next 36 positions come from?

In [Similarity from Symbols](../../../../symbols.md), an observed Collection can
serve as the origin for a new placement. What happens if the writer uses its own
words as that Collection? We followed the [free drafts](../plan.md) all the way
to End, abstention or the cap, even after the text differed from the author's.

## How to read a witness

We search case-folded positions, including punctuation. A witness must fit
within a single paragraph in **T**, the training corpus, **E**, the complete
earlier paragraphs in this article, or **P**, the originally supplied part of
the current paragraph. Write **A** for E or P. The draft never joins those
sources. A matching phrase might have many witnesses. The particular site named
by the writer is a separate observation.

Let W be the longest ending of the current text witnessed in training. After one
more Mass the width can grow by at most one. Deleting the last Mass from the new
witness proves this. Consequently a writer that always selects a continuation
from the widest ending can keep choosing different origins while its **entire**
passage remains available at one original site. This
[projection argument](../../paths/argument.md) also lets us tell when a writer
lost part of its original alignment or wrote a passage with no single training
witness.

## Checks and reproduction

The [primary plan](plan.md) covers membership, aligned width, pieces,
comparisons at shared lengths and the sources of later decisions. Three
follow-ups address [changed widths](shift.md),
[necessary source changes](routes.md) and
[reopening after a correct new six](restart.md). The
[implementation and design hashes](before.sha256) precede these full development
counts. The [table guide](tables.md) gives the commands, denominators and file
formats. The pilot exercises the same workflow on a smaller corpus. Its counts
stay separate.
