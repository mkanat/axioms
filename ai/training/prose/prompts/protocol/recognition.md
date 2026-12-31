# What can the positions tell us when given two choices?

The [main trial](../plan.md) asks a harder question. Its writer must supply a
word unaided. Here we reveal two options after the open replies are sealed. The
[paper](../../../../symbols.md) asks which candidate Masses have been observed
at the required positions relative to other Masses. We can repeat its check for
each visible origin. We can also ask if the preferred answer changes when only a
few of those origins change.

Two different tasks matter. The first sees one opening and its two choices. The
second sees two openings, the same two choices, and the information that one
word goes to each. Count and compare both. In the latter, knowing where the
changes are is a substantial advantage.

## Materials and timing

- Use the 72 original pairs and the 288 subsequent pairs, reported separately.
  Use the intended alternatives even when a reader objected. Repeat the
  comparison on pairs with at least two readers supporting **each** side.
  Disclose the known author error described in the plan.
- Use only the first Mass of each proposed continuation. Neither is present in
  either opening. Sort the opening sides and the two words by independent fixed
  hashes. Give whoever measures the columns only the openings and words in this
  order. Record an opaque digest of all preferred assignments. The target digest
  before any measurements is
  cf61f8791fc7b937bd6064ee0514ab594c594421f22631c74b60e20e47bc1fcf.
- Observe every visible position, 7,576 positions per side. Just 562 positions
  differ, all at least four steps before the desired next position. This
  includes one-word changes and swaps preserving everything except the order.
  The expanded batch is balanced with 144 of each. Read the whole 2026 training
  text with its paragraph and article boundaries. No author or task label goes
  to the counting program.
- Seal the counts, then all decisions, before using the assignment key. Include
  cases where neither candidate has an appropriate witness. Do not reuse any
  answer as a new training observation.

## Reading a column

Call the two choices u and v. If a Mass x occurs d steps before the proposed
answer, count the training articles with x followed by u at exactly distance d
in the same paragraph. This gives one cell C(x,u,d). Multiple observations
within an article count once. Also count every occurrence as a second
comparison. A nonzero cell is direct support in the paper's set of observed
positions, taking the paragraph as the component being analyzed.

**Single prompt.** Ask this for every visible position, including punctuation.
For the primary comparison, a position favors u if the share of articles
containing u that support this placement exceeds the corresponding share for v.
Count a vote for v in the converse case. Compare by integer products. Equally
common or completely unobserved alternatives can tie. Preserve ties at each
comparison and in the total. Add the votes with equal weight.

Compare the unadjusted page counts, simple membership (present against absent),
last three positions alone and positions farther away alone. Also try always
choosing the more common word and extending the visible prefix by each proposed
word separately. For this literal control compare the longest suffix observed in
training, then on ties its number of distinct articles and its number of
occurrences. Except where noted, all the position controls below use the same
comparison of article shares. For occurrence counts use total occurrences of the
candidate as the denominator. With an entirely unknown candidate, comparing
shares by products gives no vote.

**Paired assignment.** Align both openings with the desired next word at the
origin. At a changed position let x be the earlier Mass in the first opening, y
in the other. For this d abbreviate C(x,u,d) by xu and similarly for the other
cells.

- Count how many pairs of observations could support assigning u to the first
  opening and v to the other. That count is xu × yv. For the reversed assignment
  it is xv × yu. An article may support both observations. This arithmetic
  counts combinations of existing witnesses. It makes no claim about their
  statistical independence.
- Each changed position votes once by comparing these two integers. Compare
  total votes. The same four observations could equally be read by changing the
  origin to the answer and reversing the sign of d. Multiplying any row or
  column by a common positive factor preserves the local vote.
- A second comparison requires a witness for **every** edited position. Multiply
  the supporting counts across edits for each assignment, then compare. Keep
  ties including two zero products.
- As further checks compare the number of occupied cells, count the four
  within-row and within-column wins in each direction, or require that each of
  two assigned cells exceed both competing cells. The last requires agreement
  from both origins on the individual choices.

These are explicit ways to use the paper's counts. The paper leaves the
combination of evidence open. There is no fitted preference among these
procedures.

## Controls for what is learned

Each row below replaces the cell being compared. In each case other than the
occurrence count we ask how many distinct training articles witness the
relationship at least once.

| Table label     | Required observation                                                                                 |
| --------------- | ---------------------------------------------------------------------------------------------------- |
| exact           | The actual signed position +d                                                                        |
| occurrences     | Number of such observations before counting distinct articles                                        |
| reverse         | The same earlier word follows the answer at distance d                                               |
| absolute        | Either sign of the distance d                                                                        |
| shorter, longer | +d−1 or +d+1, separately                                                                             |
| beside          | Either of these neighboring positions                                                                |
| adjacent        | The answer immediately after the earlier word                                                        |
| paragraph       | Both anywhere in a paragraph                                                                         |
| ordered         | Earlier word precedes the answer in a paragraph                                                      |
| article         | Both anywhere in the same article                                                                    |
| conditioned     | +d and the same final word of the visible opening                                                    |
| two             | +d and the same last two visible words                                                               |
| bridge          | +d, same final visible word and same word after the earlier origin, for d greater than one           |
| matched         | +d on articles where both edited words separately have room for d more real positions in a paragraph |
| equal           | As matched, but use just the first eligible occurrence of each earlier word per article              |

The last two controls use both prompts. They compare common opportunities and
can be sparse when the two edited words rarely share an article. A stricter
common opportunity can change which articles contribute.

A two-word swap makes the assignment comparisons for the unordered article and
paragraph counts cancel exactly. The same applies to signed precedence without
distance and to adjacency counted at every origin. The two direct decisions must
match for these controls whenever the prompts merely permute their words. For a
longer cycle, the majority of paired signs can survive despite the permutation,
though the product over all positions still ties. Separate swaps from larger
permutations. A shifted distance can fall on the other changed position when the
words are adjacent, so also inspect nonadjacent swaps.

## Scores fixed before the observations

Primary direct outcome is accuracy across openings for the exact signed column,
with unresolved calls counted as half. Also require both actual words right,
with no ties, per pair. Compare with the literal extension and article shares,
and check reversed and neighboring positions. Treat the assignment from two
independent calls as a separate score. Compare the number of supporting calls
for each assignment. A single decision and one tie can resolve this comparison.

Primary paired outcome is correct assignments among all pairs for the exact
signed column, counting ties as half. Report wins, ties and losses explicitly.
Use the direct, article, reverse and shifted controls on the same pairs. An
advantage of grouping words in the same articles tests what can be learned
without exact distance. A claim about distance needs evidence against that
control and the shifts. A claim about direction needs the reversed and unsigned
controls. Correctness on swaps puts pressure on evidence for the order of the
same words. Neither an association in co-occurrence nor a correct forced choice
alone establishes knowledge of a concept.

Keep raw paired gains and losses. Show how removing any one author affects the
difference. Report all topic families, the two edit types and a sensitivity
check using each pair of answers only if it occurs once across both batches.
Another check drops repeated combinations of changed and answer vocabularies.
Use the artificial examples as a finite collection. Do not count the two sides,
thousands of contributing columns or multiple scores on one item as independent
confirmations. All comparisons beyond the two primary scores are diagnostic.
Keep the less successful ones.
