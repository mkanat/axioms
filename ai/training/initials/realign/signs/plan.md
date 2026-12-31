# Does the omission mark hide case evidence?

This is an **exploratory check after all the original results**. In
[the title comparison](../README.md), 38 of 39 losses to the single-word `of`
rule began at `Order`. The interior counts marked `Order` and `of` alike. Case
alone also tied or slightly exceeded the marked rule on other tasks. We set
these additional checks before scoring the new sign choices. We reuse the
earlier training articles and make no change to the earlier proposals.

[Similarity from Symbols](../../../../symbols.md) considers similarities in Mass
and in Mobility. Our earlier implementation replaced one observation of Mass,
the case of a word's first letter, with an observation about Mobility, whether a
word frequently lies **between** contributors without supplying a letter. Can
retaining both improve a decision about a different position?

## Fixed comparisons

Keep the unique-path observations, omission thresholds, same eight preceding
positions, longest supported suffix, complete bit strings and nearest tie order
from the [main study](../plan.md). Change just the representation of the case of
an ASCII initial when it has been marked.

| Word               | Case | Merged | Separate | Lower only | Upper only |
| ------------------ | ---- | ------ | -------- | ---------- | ---------- |
| Ordinary uppercase | U    | U      | U        | U          | U          |
| Marked uppercase   | U    | s      | S        | U          | S          |
| Ordinary lowercase | l    | l      | l        | l          | l          |
| Marked lowercase   | l    | s      | s        | s          | l          |

Compare **separate with merged** on exact Reverse boundaries, expecting some
gain from distinguishing `Order` and `of`. Also require an advantage over
**case** to argue that retaining the omission evidence itself helped. **Lower
only** and **upper only** isolate the two marked groups. Compare nearest,
avoiding literal `of`, avoiding marked words, and avoiding only marked lowercase
words. Count the changed answers, paired gains and losses, effect by short
spelling, and exact hits. Treat small differences as descriptive. Extra signs
may also split previously populated columns.

## Separate roles for source, query and witness

Use the original four article portions. For each ambiguous query with different
possible starts, read it from the opposite article **half**. Find literal
Reverse or paragraph Start witnesses only in the _other quarter of the query
half_. Require one distinct matching width per channel, in the original case.
Use no query or witness article in the position counts. Examples are
observations of the type explained in the
[independent boundary study](../witnesses/plan.md).

Count all Reverse labels, each query portion separately, the first exact
spelling plus folded name in corpus order, names beginning with literal `Order`,
the complement, and all names whose reference first word is a marked uppercase
word in the source. Also check Start independently. Label the readings before
comparing with witnesses. As a further control, rebuild each half's marks and
counts from the opposite hash group by short label, excluding all examples
labeled with the query abbreviation. No source filter on incidental words of the
surrounding text is implied. These splits reduce the evidence.

## Writing

Keep the [larger reversal comparison](../transfer/plan.md) unchanged except for
how **cross** assigns the ambiguous examples used to construct its source names.
Each source quarter reads from the opposite quarter in the same half. Recompute
that assignment with the five sign choices and verify that merged reproduces
cross. Retain the direct-phrase exclusion, literal tie rule and original unseen
author continuations. Compare whole names and Prefer pairs, including any losses
relative to merged. An improvement with visible initials need not transfer to a
majority vote on source names.
