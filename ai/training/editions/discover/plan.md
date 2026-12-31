# Can unpaired English recover another wording?

## Decisions before scoring the reserved books

The [paper](../../../symbols.md) distinguishes a position in one row from
Mobility across rows. It suggests aligning words on Mass, then on similar
Mobility, then on possible Meanings. Here a row is a numbered passage, which can
contain just part of a grammatical sentence. A gap between aligned words can be
empty on either side. We test whether passages that share positions can supply
useful pairs of words with **different Masses**, and whether those pairs can in
turn reveal the correspondence of unfamiliar passages.

The primary comparison uses the Bible in Basic English (BBE) as the question and
Young's Literal Translation (YLT) as the offered answers. Keep all 22,875
training passages in each independently sorted list, including repeated texts.
Use every one of the 4,480 passages in 17 reserved books as a separate question.
Offer every YLT passage in these books to every question. Use results on the
3,327 passages in the 12 development books to choose procedures. We have read
the [source description and audits](../../corpus/editions/README.md) and know
the inventory of books.

For training the raw material is a separate sequence of words in each passage of
each edition. Fold case, retain alphabetic tokens and sort each edition
independently on those projected words. Withhold addresses, source order and all
associations between rows. Never consult a neighboring row. Treat duplicate
candidates as distinct competitors. Use the book field only during preparation,
including one experiment where the available training books differ by edition.
Scoring uses the hidden addresses to evaluate the whole comparison table.

## From Mass to new origins

These choices instantiate the paper's ideas. The paper does not prescribe the
thresholds, normalization, comparisons or search procedure.

1. Count how many **rows** contain each Mass. Take the larger of the two counts
   as its exposure f and the larger number of rows as N. A Mass is a **narrow
   origin** if 32 f ≤ N. Make several comparisons of positions in parallel, one
   for every power-of-two exposure band that would permit the origin. A word has
   weight one in the broadest band, with another vote for every band by which
   its exposure is smaller. Compute this as
   `1 + N.bit_length() - max(1, f).bit_length()`. Unknown words get the same
   number of votes as a single observation.
2. For two passages find the maximum total weight of matching words in the same
   order. Match a position at most once. Distances may change. If x and y agree
   exactly, record their weight. When allowed to match a learned partner, use
   the smaller of the two weights, the number of bands where both can serve.
   Double the sum and divide by the weight of both rows together. An empty
   alignment gets zero. The recursion for two prefixes either aligns their last
   words or skips one of them. While tracing a tie from the right, take a
   positive matching diagonal first, then skip the left row's last word, then
   skip the right row's last word.
3. Start in training with literal matches alone. A proposed pair must align at
   least two distinct narrow Masses on each side with narrow Masses on the
   other. Among such pairs keep only unique mutual first choices by the score
   above. Each proposed pair supplies a row of a new matrix. These are the
   writer's own hypotheses. We can later check them against addresses.
4. Within each proposed pair, align on Start, End and every corresponding word
   on that chosen path. Divide the remaining Masses into intervals between
   successive origins, with independent widths. Ignore a Mass if it occurs
   anywhere in the opposite row. Record (x, y) if x and y occupy the same
   interval. A row pair contributes at most one observation of each word pair.
   Require two different row pairs before considering the link.
5. Compare links using the number of supporting row pairs divided by the sum of
   exposures of x in the first edition and y in the second. Allow a link if it
   has the **highest** fraction for either x or y, retaining ties. A word can
   consequently have several partners. This is `gap_either`, called **Gap** in
   the main report.
6. On held-out passages permit both literal matches and these proposed links.
   Apply the ordered position comparison to every candidate, regardless of the
   number of available narrow origins. Read none of the other placements of a
   question or answer in the held-out corpus. In particular, choosing one
   candidate does not remove it from any other question.

## What to count

The primary endpoint is the change in expected first places for Gap compared
with weighted literal order on **all** BBE → YLT questions. Give equal credit
within ties. Include all-zero ties. Also count unique first places, gains and
losses of unique first place, books improving or worsening, expected top-ten
choices and first place within the chapter alone.

Separate several possible interpretations of this result.

- For the most important comparison of positions within the training rows, use
  exactly the same recovered training rows and exposure fractions but count
  co-occurrence **anywhere** in the two aligned rows (`topic_either`). Also
  require the same distance after the first origin or before the second
  (`edge_either`). All three still align words in order when answering the
  question.
- Restrict the report to passages with **no shared narrow Mass** between
  question and correct candidate. This screen consults the key after scoring. A
  further screen removes any address where any rendering shares eight
  consecutive projected words, or the entire shorter target, with any training
  or development rendering, using the
  [corpus screen](../../corpus/editions/overlap.py). Also report one question
  per chapter chosen by a fixed hash.
- Suppress literal matches in a separate stress test. Assign each folded
  spelling permanently to one of two sides by parity of a fixed digest. Keep
  only the first side for **all** prompts and the other side for **all** answers
  (`even`). Repeat with exchanged roles (`odd`). Discard positions of removed
  words, retaining all candidates and all queries even if empty. Training
  remains unchanged. This is an artificial change to both texts, distinct from
  the natural low-overlap comparison above.
- Within each chapter, group questions by the **offered answer's** length after
  projection. In that group pair adjacent questions after ordering by a fixed
  independent hash of their source row number. Leave one out for an odd group.
  Compare the sum of paired fractions with their sum after exchanging the
  offerings. A row participates at most once. Neither chapters nor the existence
  of an exchange are available when computing the passage comparisons.
- Repeat a reduced set of rules on BBE → Berean Standard, Berean Standard →
  American Standard, Darby → BBE and American Standard → World English Updated.
  The last pair shares a revision history. Each uses the same underlying
  addresses. Give results separately.

The [controls](controls.md) identify the additional comparisons, including the
separate tests of book availability, spelling, recursive learning and multiple
possible occupants. The [reading procedure](reading.md) checks when the word
choices used in a successful match express corresponding Meanings.

## Information already visible

Development favored Gap for the whole passage, with 3,038.5 first places
compared with 2,844.5 for literal order and 3,030.5 for whole-row partners. On
242 comparisons without a shared narrow origin these were 157, 97 and 150. On
`even`, the disjoint-spelling challenge, weighted literal order tied all
candidates and earned one expected first place in total. Gap earned 177.05, the
edge rule 180.55 and whole-row partners 155.25. In this condition the
availability of the underlying story in both training editions mattered greatly.
It often mattered more than the precise alignment of the residual interval. Some
additional comparisons did better on development than our primary choice. The
main contrast is the simpler question of permitting multiple partners within an
interval. The other comparisons are diagnostics. They share questions and
evidence.

An early path reconstruction used a changing matrix stride during backtracking.
We corrected it on training data before measuring development outcomes, then
replayed the training paths independently. No results here use the incorrect
implementation. The [manifest](before.sha256) records our code and design at the
end of development. The reference numbers only test editorial correspondence.
Even near-perfect recovery would not establish that the renderings agree in
every assertion.
