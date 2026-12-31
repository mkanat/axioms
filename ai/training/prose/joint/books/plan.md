# Do the same alignments help on books?

The [prose writers](../README.md) were chosen using English Wikipedia
development positions. This additional question is whether the **same
decisions** work when all their training observations instead come from books. A
writing sample from the same book can be a valuable clue. Here the caller
supplies only the visible prefix of the current paragraph.

Use the [PG-19 preparation and held-out paragraphs](../../books/README.md).
Index only the training books. Neither words nor counts from Wikipedia enter a
vote. We have seen results for the prose development openings, the smaller
rehearsals and the work elsewhere in this repository on PG-19. This is a
transfer of fixed decisions across corpora. Keep the book development and test
results separate.

## Decisions

At every cut use the same earlier-origin search, one-free-position search,
posting limits, tie procedure and fallback on silence as in
[the full construction](../reproduce.md). Always compare against **One**. This
makes the two literal baselines directly available in both sources and separates
the effect of the extra positions. Three is another independent literal
comparison. Use the column answer for the first Mass and the whole answer for
six real positions. The original studies' principal comparisons are

1. the [earlier origin](../plan.md) at one
2. [Firm](../gap/plan.md) at one and Main at six
3. the [development choices](../selection.md) at one and six

For the third, retain each of the two individual components and the combination
with priority for one free position. Keep the Wikipedia choices made against the
stronger literal comparator. The fallback here changes to One. Results on books
cannot select a policy. No draft answer supplies evidence for a different
request.

## How much comes from one work?

Measure these same decisions against One on both sources. On Wikipedia also keep
the stronger literal fallback for the selected decisions, as in the original
comparison. For each horizon report the number of author matches, paired gains
and losses and the number of works ahead or behind. A work is a book here, and
an article in Wikipedia. Near-duplicate prose can still occur across works.

Also compute the following checks.

- Every work with one or more eligible openings gets one equal vote. Average its
  change in exact hits divided by its number of eligible openings. Show how much
  this average varies across works. Report the minimum and maximum pooled change
  after leaving out any one work. Remove the three works making the largest
  positive contributions to the total separately.
- Count only clear paragraphs with no complete or 32-position match. Separately
  require alphabetic author positions. Keep the screen for the author's next six
  real positions absent from training. No direct six-position decision here can
  match such a reply.
- Count one fixed set of nonoverlapping answer intervals for the longer horizon
  by taking cuts after visible positions 1, 7, 13 and so on within each
  paragraph. Earlier paragraphs and other words before these cuts are supplied
  by the author. This addresses one source of dependence between scores.
- Report the first changed choice per work, chosen before requiring that enough
  actual positions remain. Also isolate the changes after an unknown final
  spelling.

The effect of a common procedure can differ across books and pages because of
style, the distributions of words, the amount of training support and the
selection of paragraphs. This study cannot isolate those causes.

For books separately, compare the
[opening switches](../../opening/books/plan.md) on the same cuts as the selected
combination. Count distinct assignments and the cases where the two writers
agree, differ or only one offers a reply. Use the corresponding column and whole
choices. These counts address complementarity without choosing another rule.
