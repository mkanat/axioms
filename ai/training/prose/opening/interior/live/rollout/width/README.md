# How much literal support remains after the first disagreement?

Two sets of leading offers agree on a beginning of length k. At the next
position they diverge. Does taking the alignment's next word leave all earlier
observations behind? That question differs from asking if the writer is
producing a sequence never seen in training.

## Three observations about support

[Pair](../../../mutual/columns/README.md) compares an alignment choice in G with
literal leaders from outside all retained alignment articles, D. Its selected G
reply reaches an agreement of length k. Suppose 1 ≤ k ≤ 5.

1. At least one outside literal site offers the first k words. Once these are
   written, the longest matching literal suffix grows from W to **W+k**. Each
   new exact witness is one of the old ones, advanced by k.
2. No outside literal **leader** on this branch supplies the next word from G.
   If one did, that same pair would have survived every preceding comparison.
   The agreement could not have ended here.
3. A literal leader in a retained article might still supply that next position.
   A lower-ranked offer could do so too. If every literal site belongs to a
   leading proposal, however, the complete set of literal leaders A settles the
   question. Otherwise the literal column vote gives one additional check and
   unresolved cases remain possible.

All three points concern the proposals available before writing. The joint
agreement ends when the required pair of leaders runs out. This alone says
nothing certain about the existence of an ordinary literal witness for the next
position.

The [lower-ranked replies](witnesses/README.md) offer a direct way to resolve
those remaining cases. A four-document example lets the writer use one such
observation for exactly one further word.

## A separate check on the author's words

Use the [literal path argument](../../../../../paths/argument.md) on the actual
author text for evaluation. After j real positions let W(j) be the new longest
literal match. It grows by at most one per step. The first drop below W+j loses
the entire original set of exact witnesses. The strongest surviving match might
still include the reply and part of its earlier context. When W(j) = j it
includes just the reply. Only after W(j) drops below j is the reply itself
absent everywhere in training.

For example, if an opening had a literal width of five and the next widths were
six, seven, five, four, four, then the entire initial context survived two
steps. On the third, two earlier words could still be kept. On the fourth the
reply by itself still occurred. On the fifth the five-position reply was new.

This is a [diagnostic](plan.md) of decisions already made. At the first
unsupported position we ask the writers again only after all their shared words
matched. We never use a future width as evidence for any decision. See
[reproduction and report fields](reproduce.md).
