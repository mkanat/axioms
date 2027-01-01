# Coverage of combinations unseen at any distance

Before counting or grading, freeze the two exact maps and the title sample. Use
the [Brown map](../plan.md) with minimum overlap 0.05 and the
[PG-19 map](../books/plan.md) with both directions of all 606 reciprocal pairs.
These are separate experiments with different training units. Require that none
of the three proposed word pairs ever occurred **anywhere in the same training
unit**, at any distance or in either order. Index all supplied tokens
case-sensitively, without crossing the original Brown sentence or PG-19
paragraph boundary. Equal proposed words require two occurrences in the same
unit to count as witnessed.

After 200 million PG-19 tokens use book IDs at zero-based positions 11000
through 12999 in the shared SHA-256 order of `next-book/` plus ID. Use whole
6–45 token paragraphs with an initial capital letter and a separate final
period, question mark or exclamation point. Exclude repetitions anywhere in this
slice and verbatim matches in either training source. Use three distinct source
words. Count each qualifying paragraph and book once per map with and without
requiring adjacent changes. For each paragraph summarize the shortest qualifying
span (last minus first token position) within each condition. Also count books
by their shortest available spans.

If at least 400 titles qualify for a map, use one opportunity per title in the
first 600 qualifying books in the fixed digest order, or all if fewer. Require
at least one adjacent pair if that condition also supplies 400 titles. Otherwise
keep all spacings. Minimize the closest gap, then span, then the digest of book
ID, paragraph index and change indices. Never use a judgment to choose a title,
paragraph, word or substitution.

Do not start review until coverage is reported. The intended outcomes are the
grammar of all three changes together without knowledge of any single edit and
the rate of any combination failure after all three singles passed, with all
eight variants counted under the
[original rubric](../plan.md#reader-instructions). A complete census of
designated opportunities has no sampling uncertainty within that set. Report
uncertainties and reader sensitivity separately.

## Amendment after counting and before grading

The initial Brown panel would include one triple with the same target twice.
Require three **distinct target words** for the final panel and retain the
original coverage counts separately. This leaves 1,640 titles with adjacent
changes. Use the first 600 and measure all outcomes. A purely prospective
binomial calculation for independent books gives 99.575% power against 10%
failures and 99.9996% against 1% with 600 titles and a 5% benchmark (2.5% per
tail). Even 320 qualifying titles would give 92.30% and 99.46%, respectively.
Use these for design only. Report designated census counts without inferring an
English population rate.

The PG-19 map has just four hit paragraphs in four titles. None have adjacent
changes. Review all four as a separate descriptive census, hidden among the
Brown-map cases. Never pool the results. Each initial paragraph is automatically
exact. For each of the other seven variants, use a different pair of independent
GPT-6.2 Sol readers at high effort, with randomized IDs and only the full
proposed text. Use a separate blinded GPT-6.3 Astra reader at medium effort per
pair for any disagreement or uncertainty. Keep readers outside generation.
