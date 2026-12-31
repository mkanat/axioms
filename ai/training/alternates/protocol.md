# How we will check the alternatives

[The original design](design.md) preceded our first use of link labels. We saved
[the first forecasts](positions.sha256) from the training paragraphs, including
both directions of the donor exchange, before opening the development labels.
The tests below include follow-ups prompted by development. Especially important
were the small number of candidates with no shared article anywhere, and the
many apparent synonyms that seemed to play the same role while naming different
things.

We also saved [the additional training results](extensions.sha256). We fixed
this protocol and the code before reading the 2026 test partition for this
study. The [initials study](../initials/README.md) had already reported the
first-letter arrangement and examples from the 2023 article split. We consulted
it after writing the search for that arrangement. Its earlier snapshot shares
the page assignment rule. The new question here concerns the **other** spellings
found in those positions.

## What the editorial evidence can check

Use a printed link only when its complete token span is an inventory entry.
Require every link seen for that exact spelling in this partition to resolve to
a unique page, always the same one. Disagreement or even one unresolved link
disqualifies the spelling. Require at least one witness outside paragraphs
repeated from either training snapshot or, in test, from development. We still
count conflicts in those repeats. Exclude repeated paragraphs from all the
writing checks too. Reject source pages whose IDs appear in both the earlier
training text and this partition.

A proposal is **checkable** if both spellings qualify and we can take their
witnesses from different source articles. An **agreement** means the destination
ID is identical. Count the number of distinct destinations too. Check the
stricter requirement of two or more source articles per spelling separately. A
change of name, a translation, a role in a work or even a related event may lead
to the same destination. Different pages can describe closely related things.
This check gives us a particular observable relation between uses, with no
guarantee of equivalence.

The open forecasts are fixed for both partitions. On test report separately
those pairs checkable for the first time, those previously checkable and the
subset of the latter with either destination changed. Also count the pairs for
which neither current destination occurred in **any** eligible development link,
even on repeated pages or among conflicting labels. Apply these checks to the
main near searches, the direct spelling and position comparisons in the forward
direction and the pairs winning in both written orders.

## Search without a list of alternatives

Follow the [original inventory and position rules](design.md). Give a positive
score only for shared observations. Search among all eligible spellings and keep
only a unique highest positive answer. Each query can supply one agreement. In
the output, `verified` means checkable, `same` means agreement and the trailing
`2` denotes the two-article requirement. Count opportunities for an agreement
before and after excluding spellings on a common sampled page. That ceiling
applies even to a search which could know the destinations.

The main comparison uses the near columns with a limit of 16 occupants per
unordered pair, both with and without exact positions. Show every abstention
through the totals and tie counts. Check support of at least two and seven
shared pairs. A single occurrence supplies at most six different pairs. Also
remove the most repeated origin from the evidence for a proposed partner. A
score of two or more can still disappear entirely.

## Same-paragraph choices

Find two linked spellings B and C with different destinations in one held-out
paragraph. Find every qualifying A pointing to B's destination on other pages.
A's witness set must exclude the paragraph's page. Repeat the procedure with the
sides exchanged. If both have alternatives, also ask whether A and D should be
assigned to B and C in that order or the opposite order. Require disjoint
witness sets for A and D. Require pairwise disjoint case-folded words among all
three or four spellings. Collapse repeated identical choices.

Give the position reader only the **sorted set of spelling IDs** or the
unordered pairs from such sets. It sees no links, target IDs, paragraph
contents, choice order or indications of the correct roles. Compare

- the counts for A with B and A with C, or
- the sum for A with B and D with C against the sum for A with C and D with B.

Both orientations of a four-way question contain the same terms, so an additive
preference for frequently seen spellings cancels. Give half a point for a tie
and show wins, ties and losses. The balanced percentage gives equal weight to
each destination of A, or each unordered pair of destinations in the four-way
task. These choices overlap heavily. They are descriptive comparisons, with no
assumption that individual rows are independent trials.

The first comparison requires the original 64-page samples to be disjoint on
every possible assignment. The strict condition applies the letter restriction
in the design to **every** offered assignment. The matched subset additionally
requires B and C to agree on number of words and initial capitalization, and to
have lengths, page counts and occurrence counts within a factor of two. More
restrictions exclude shared adjacent letters or even individual letters between
each origin and both rivals. `new_targets` in test excludes either destination
seen among eligible development link spans.

Check against shared letters, adjacent letter pairs, similarity of length,
training exposure and counts of training pages containing the two spellings
anywhere or in a single paragraph. In each case count an article only once. For
the distance comparison, the near and far windows use the same subset of
observations with both windows complete.

### Withholding pages with two spellings

Direct joint exposure is common. In a separate comparison remove **any** sampled
training page containing another offered spelling anywhere in the article, even
outside the sample. Require at least 32 surviving observations per spelling. Use
the same fixed random order to choose 32 rows with and without removal. This
comparison starts from all questions, including those excluded for joint sample
pages above.

Compare individual neighbouring Masses, pairs of neighbours and pairs passing
the original occupancy limit. Only that last measure retains a selection
condition computed before removal. Count distinct shared origins or origin pairs
on the same signed columns, in either position, or in reflected columns. The
single-origin and unrestricted pair counts have no dependence on the earlier
group sizes.

## Learning an arrangement, then exchanging its occupants

From every eligible two- or three-word spelling take the first letter of each
word, including its case. Ask if the result equals another inventory entry. Find
the two printed forms in the same training paragraph in either order with one
through eight intervening positions. For the second form record its immediately
preceding and following Masses. Select the unique order, gap and two neighbours
shared by the most **different equalities**. Count repeated instances of one
equality only once in this selection.

The winning pattern was `X ( Y )`. Search again over all eligible spellings,
including individual words in either role. At each boundary take the longest
qualifying spelling before applying the rule against shared words. For the
unknown form take the unique partner found on the most distinct pages. Search in
both directions. Compare exact initials alone, initials in the winning
arrangement, the arrangement with no initials requirement and the same
arrangement **forbidding** the initials relation in either direction even after
changing case. For initials alone, multiple possible expansions tie. Controls
for transfer omit the constraint on the final symbol or interchange the two
surrounding symbols. Keep the left and right candidate boundaries inside the
paragraph in every case.

The main transfer check uses the strict letter rule. Separate participants
absent from the initial arrangement search and pairs of lowercase words. Record
support on one, two or five pages. Replaying the full training text as raw
strings checks all strict scores independently. In particular, distinguish

1. choosing Y as the most frequent partner of X in `X ( Y )`,
2. choosing X given Y from that **same order** of events, and
3. observing `Y ( X )` on a different training page, with X the most frequent
   partner in that **other order** as well.

The third test counts each unordered pair once. Show the opposite search
direction separately. Compare the presence of the second order with one-order
support in bands of total page counts across the two orders. A page containing
both orders contributes to both counts.

## Can an alternate supply a new placement?

### Partners found on separate pages

Before opening development labels, take every unique strict Aligned choice X → Y
and match pairs on word count, initial capitalization and power-of-two training
page bands of **both** members. Shuffle within bands using seed 0, take adjacent
pairs and discard unpaired entries and groups without four different spellings.
For X → Y and R → Z require Y and Z each to meet the original strict eligibility
conditions for both X and R. Compare the two assignments and check the unordered
near partner too when it gave an answer.

- For X, propose the most repeated alphabetic follower of Y that never followed
  X anywhere in the training paragraphs. Also copy the next position from its
  first supporting example, which can be End.
- Alternatively, look for two alphabetic words W and V after Y such that X W
  occurred in training but X W V did not. Take the most repeated such pair.

Use the donor's sampled pages for counts. Resolve ties by the earliest
supporting page in these two checks and report the untied subset. Count a
recipient once if the proposed sequence appears on any fresh page. Compare with
the exchanged assignment, including a subset where the two proposed
continuations are different and each donor supplies the same text to both
recipients. An independent scan checks exact absence and counts variants
differing only in case.

### Completing a particular prefix

Take every alphabetic left neighbour L in X's 64 observations. Offer only
alphabetic words W seen on the right of X in this sample for which L X W was
absent in the entire training text. Given L X, count L Y W, W Y L, Y W or X W in
the relevant sample. Repeat with the exchanged and unordered partners. Take the
unique highest positive count, abstaining otherwise. Score each distinct prefix
once, at its **first** appearance in fresh held-out text. Also record whether an
answer occurs anywhere and whether the two decisions differ when both give an
answer. Recheck all successful first completions independently for exact and
case-folded novelty.

### Partners found in both written orders

Use strict pairs that each rank first in the forward search in both written
orders with at least two pages per order. Orient by the exposure bands above and
pair using seed 137. Require all six comparisons within each quartet to pass the
strict spelling restriction. Remove training pages mentioning two of the four
forms and take 32 remaining observations per spelling.

For each quartet remove scoring articles containing two of its spellings,
checking even repeated paragraphs for co-use. Take the first surviving use of
each form per article. Require all four to occur. Ignore nonalphabetic
neighbours and all words belonging to the quartet itself, retaining these
opportunities in the denominator. Compare partners with exchanged partners.
Average first across pages for each spelling, then across the four spellings,
then over quartets. Report how many quartets favour each side or tie.

Check the real next word in the donor's right and left columns, as part of the
exact two-sided placement, and in the right column when missing from the
recipient's 32 observations. This last check concerns sample coverage. Only the
earlier two writing tests demand absence from the full training corpus.

Write the sole most frequent follower in the right column, either overall or
with the same left neighbour. Count refusals as misses. Repeat with the two
tables combined or by using the donor only if the recipient gave no answer. A
final comparison tries both specific answers before the unrestricted ones,
preferring the recipient within each step. Measure answer rates as well as
success. Giving additional answers can improve a refusal-heavy comparison even
with exchanged partners.
