# Which short answers depend on the supplied paragraph?

A common test for writers using
[the positions in two English rows](../../../symbols.md#alignment-of-collections).
One row is the first prose paragraph of a Wikipedia article. The other is a
separate publisher description on the same page. Neither row was composed for
the experiment. Some descriptions recur on thousands of pages. Others make a
distinction the first paragraph does not express. Recovering the exact wording
and conveying the same Meaning are different questions.

The [shared source](../../corpus/descriptions/files.md) preserves article order,
blank rows and existing partitions. Use the first 75,000 training pages and
first 1,000 development pages for a small rehearsal. Recompute those development
cases in the full trial. All trial choices in this file precede seeing any
development responses to these new tasks. Compare rules and refine hypotheses on
development. Freeze before releasing the final pages.

A source check before development scoring found `. mw-parser-output` in 448 of
71,624 raw development descriptions. They accounted for 228,274 of 556,102 raw
prefix requests. Use the supplied `.clean.txt` throughout, for training and
assessment alike. Never use the raw description as a clue. Also check the subset
marked untouched in `.clean.meta`. An initial draft of development prefix
requests made from raw labels was withdrawn before scoring any full trial. The
first paragraphs did not change.

## What is visible

**Whole description.** Issue a request at Start for every page, including pages
with no prose or no description. Supply only the paragraph. Expect a complete
short row through End. The writer has no candidates, length, title, link labels,
article identity, missingness signal from the description field or later prose.
A row number addresses a reply. It cannot be used in choosing an answer. Writers
may have learned from all paired training rows, including their division into
long and short and which rows belong to the same article.

**Continuation.** After whole answers are sealed, also supply a nonempty prefix
of the actual short row. Ask at every cut independently. This includes the cut
after the last token, where immediate End is correct. No information about the
next request can enter the current decision. There is no continuation trial for
pages lacking a description.

[Request files](requests.py) are UTF-8 without a header. Each line has four
tab-separated fields in order.

1. The zero-based ordinal in the split.
2. Number of visible tokens in the short row. Zero denotes Start.
3. First paragraph. Empty means unavailable.
4. Visible beginning of the short row. Empty for Start.

Respond with the same first two fields in the same order, then two other fields.
The third field is `end` when the writer actually chose End, `limit` when
delivery stopped at a cap or without a decision to end, or `pass` for
abstention. The fourth is the proposed **remainder** in space-separated tokens.
Keep the fourth field even when empty. No End token is inserted. A pass has no
tokens. An immediate End is an empty fourth field with status `end`. Reusing an
opening is allowed. Reusing the ledger of later openings to predict a
continuation is prohibited.

## Comparisons

Keep case-folded token order and punctuation. The main question is exact
agreement **through End on all complete pairs**. A pass or cap counts as a miss.
A correct short row with an extra word also misses. Separately give correct
first positions including End, and two, three and six real positions where
available. For continuation, distinguish the terminal from nonterminal cut and
count differences per article to avoid treating each cut as an independent
article. Show cases with no matching source and those with no reference answer.
Do not count an unavailable label as a correct empty description.

For a change, count gains and losses on identical requests. Check the
sensitivity to answers repeated across articles. Weight distinct complete
descriptions equally, count the first case per wording and exclude the ten most
frequent training answers. Ask what survives on less familiar labels. Preserve
another screen for a paragraph observed in full in training or sharing a
contiguous run of 32 tokens with a training paragraph. Report results with this
screen and on the full population.

Compare direct controls which never have to propose new text. Give the most
frequent whole training description among nonempty pairs, in general or with the
same paragraph length, early or late Masses or both edges. Break ties by an
earliest training observation. Use the same visible evidence on the new page.
Never group by **target** length for writing. Compare with the
[writer's own paragraph retrieval, transfer and source-copying controls](../write/plan.md).

Also ask how much a proposed description depends on its particular article. Keep
whole answers unchanged and reassign them between articles selected by evidence
at the edges and the visible length. Do this without observing successes or
conditioning on the proposed wordings. Repeatedly choosing the same useful short
label can work on both assignments. Preserve the number of wrong-article
assignments that earned the same answer.

## New combinations

For the author row and the proposed row independently, record these different
observations.

- How many training descriptions match from Start through End?
- Does the row occur anywhere inside a training description, or in a training
  paragraph anywhere in the [3.39 billion positions](../../corpus/links/index/)?
- Does it occur as one contiguous Collection in the supplied paragraph?
- If absent from all three, is it a new arrangement of Masses from the prompt?
  Are one or more needed letters or words absent? Which of its positions could
  be supplied by one or two shorter Collections, and does even an adjacent pair
  require an exchange?

All matches are case-folded, exact, whole-token and inside one original row. The
stricter exposure check includes every training paragraph, far more than the
writer receives. The small rehearsal uses only its 75,000 first paragraphs in
this check. Report both opportunity and performance. Counts of _new output_
alone can reward nonsense. For continuations, distinguish a new completed short
row from new material in the **remaining** suffix, and keep cases with an
immediate End separate.

These checks concern the visible Mass and its positions. A new appearance can be
a copied name in an otherwise familiar form. For a different question, try the
[blind readings](reading/) and [controlled exchanges](move/). A reader may
recognize a plausible alternative or a false assertion missed by exact agreement
with one short answer.
