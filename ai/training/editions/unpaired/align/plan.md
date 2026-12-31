# Discovering passage pairs for a writer

[Similarity from Symbols](../../../../symbols.md) proposes starting with
identical Masses, using their positions to suggest words with related Meanings
and then aligning on those different words. Can a writer learn from the pairs of
**whole passages** found this way? We keep the three successive passage
inventories from [the earlier search](../../discover/recursion.md). Each
inventory can now supply its own examples to a separate writer.

The paper supplies the question and the ideas about positions. The
[earlier plan](../../discover/plan.md) supplies the particular scores,
thresholds and tie decisions. We chose the following comparisons using the Bible
in Basic English (BBE) and Young's Literal Translation (YLT) from the
[earlier collections](../../../corpus/editions/README.md). We will apply the
same discovery program to the new collections after the joint freeze. The
[common study](../) specifies the collections, the writing experiment and when
to open the reference keys.

## What the search receives

Each input file contains one passage per line, tokens separated by spaces. The
two files may have different lengths. Each line is an observed unit. A passage
may be a sentence fragment. The source separates the two editions and provides
the passage boundaries. In the main study it also provides versions of the same
material in both collections. The [omission study](../parts/) changes that last
condition.

[Preparation](run.py) folds case and sorts each collection independently by
tuples of all its tokens. Keep duplicates. Project each sorted passage to its
alphabetic words, retaining the same slot even for a passage with no remaining
word. The C++ program receives only these two lists of projected words. There
are no fields for manuscript order, neighbors in that order, book, address or
label. The program never sees writing requests or evaluation answers. No rule
compares slot numbers across editions. File names locate inputs and outputs.

The indices in the output refer to these two independent orders, starting at
zero. A selection carries its complete original folded token sequences to the
writer, including punctuation. This preserves information when two different
passages collapse to one projection. The two tied candidates cannot resolve a
reciprocal choice. The writer's file contains the source passage, a tab and the
target passage on each line. It contains no slot number, score or position
marker. Sort on source then target token tuples. Reversing a pair for writing
uses that direction's own ordering.

## From positions to a new alignment

1. **Align on Mass.** Give a word one vote for each exposure band in which it
   could serve as an origin. For a word seen in at most f rows of either
   collection, with f the larger of the two counts and N the larger collection
   size, use 1 plus the bit length of N minus the bit length of f. An origin is
   uncommon when 32f ≤ N. For each candidate pair find the maximum sum of votes
   over matching positions in increasing order on both sides. Use each
   occurrence at most once. A match gives the smaller vote count of its two
   words. Divide the sum by the combined vote count of both passages. The
   earlier study's factor of two makes no difference to the ordering.
2. **Decide which pairs can compete.** Recover one best path from the right end.
   In a tie, take a matching diagonal first, then skip the last word on the
   left, then the last word on the right. Require at least two distinct uncommon
   words on each side matched to uncommon words on the other in that path. For
   each row on each side, seek the unique highest fraction among these eligible
   choices. Keep mutual unique winners. Ties between candidates give no winner.
   Integers suffice for comparing fractions. With literal matches only, this
   gives **first**.
3. **Read positions in the selected passages.** Treat consecutive matches, Start
   and End as interval boundaries. A word occurring anywhere in both passages is
   excluded from proposing different partners. For a remaining left word x and
   right word y in the same interval, count a witness if they occur at equal
   distances from the preceding boundary or at equal distances from the
   following boundary. Intervening excluded words still occupy positions. Each
   recovered pair can witness x and y at most once.
4. **Propose a correspondence.** Require two different recovered pairs. Divide
   the number of witnesses by the number of left rows containing x plus the
   number of right rows containing y. Keep only reciprocal unique best
   fractions. This proposes a correspondence of uses. A distractor in the same
   interval can satisfy every condition.
5. **Use the different words as origins.** Rerun the entire passage search with
   both literal matches and these extra permissions. The result is **second**,
   our focus. To obtain **third**, collect observations from the second pairs
   and their new paths, retain all prior word links and add reciprocal winners
   among the unused left and right words. Search for passages again. New links
   can change which positions win. Earlier passage choices have no reserved
   place.

The [original executable](../../discover/discover.cpp) and its
[alignment](../../discover/passage.hpp) and
[word evidence](../../discover/origins.hpp) code run unchanged. Its _edge.words_
permits the second passage search. Its _again.words_ permits the third. Its
_third.words_ is calculated **after** the third search and has no role in any of
the writer's examples.

## What else could account for the pairs?

[Controls](controls.cpp) use the same two lists. Unless otherwise specified, the
first passage pairs and the second search stay fixed in method and only the
permitted word links change.

| Name      | Change                                                                                                                                                                                                                                                                     |
| --------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| topic     | Count any two otherwise eligible words in the two passages, with no requirement on position.                                                                                                                                                                               |
| opposite  | In the same interval compare the distance from one boundary with the distance from the other boundary on the opposite passage. This shares evidence with the main rule, including every one-word interval on both sides.                                                   |
| rotate    | Rotate the learned right words by half of each alphabetically sorted group with the same bit length of right exposure. The endpoint sets stay fixed. A group of one stays fixed.                                                                                           |
| different | Drop a learned link if the words share the first two or last two letters or if either contains the other. Literal matches remain available.                                                                                                                                |
| letters   | Generate possible different partners from the two vocabularies. Count the common prefix and then as much common suffix as fits without overlap. Require at least three letters and at least two thirds of the longer word. Use reciprocal unique winners by that fraction. |
| forward   | Keep each left row's unique best eligible right row in the second search. A right row may be used many times.                                                                                                                                                              |
| backward  | Keep each right row's unique best eligible left row in that same search. Use the same left-to-right path reconstruction.                                                                                                                                                   |
| order     | Give every occurrence one vote in the literal passage search.                                                                                                                                                                                                              |
| flat      | Give every occurrence one vote in the second passage search with the original learned links.                                                                                                                                                                               |
| mirror    | Reverse the target positions for the weighted literal search. Restore the original order in the writer's file.                                                                                                                                                             |
| words     | Sort both passages into common symbol order for the weighted literal search. This counts each spelling up to the smaller of its two multiplicities. Restore the original order for writing.                                                                                |
| unused    | Compare with third. Seek extra unused word partners from the first observations alone.                                                                                                                                                                                     |
| divide    | Compare with third. Keep the first passage pairs and realign only those pairs with the new word links before seeking extra unused partners.                                                                                                                                |

The **order** and **flat** controls still restrict eligibility to uncommon
origins. A [separate test](uniform/plan.md) removes that restriction and the
exposure adjustment for word links as well. Every test of an altered learning
rule can change both the number of examples and their content. The
[writing controls](../controls.py) also test fixed counts and altered
assignments of the same passages.

## How we will account for changes

Using only the anonymous discovery output, [replay](audit.py) the old and new
best path of every pairing that was accepted in just one of two successive
rounds. Verify the recorded path for the accepted round. Classify a gain by the
first applicable condition.

- **eligible** means the old best path lacked the required distinct uncommon
  matches.
- **stronger** means both best paths qualified and the new score is higher.
  Competing pairs may also have changed.
- **rival** means the pairing was already eligible and its score is unchanged. A
  rival must have ceased to block it.

A loss is **ineligible** if the new path fails the requirement, otherwise
**displaced**. Since every link survives the next round, the maximum score
cannot decrease. A competing or tied path can still change eligibility. For each
change record how many distinct words the two unaligned passages share, how many
are uncommon and how many distinct added word links appear on the new path. Also
count the subset passing the spelling test used by _different_.

The [cohort scorer](../recovery.py) joins these categories to the addresses to
report which changed pairs were correct. An address tests whether editors
assigned the same unit of text. It cannot establish equivalence of meaning for a
word or passage.

## Checks on the earlier editions

On the BBE and YLT pilot, changing to full-token sorting reproduced all 14,882
first, 17,219 second and 17,376 third projected text pairs and every aligned
occurrence of the earlier independent search. The two directed inventories had
21,567 and 20,844 choices. Their intersection was precisely the second
inventory.

| Change, before checking addresses | First to second | Second to third |
| --------------------------------- | --------------: | --------------: |
| Newly qualified                   |           2,220 |             179 |
| Higher score on a qualified pair  |             566 |             100 |
| Same score, different competition |               0 |               1 |
| Lost eligibility                  |              19 |               6 |
| Displaced                         |             430 |             117 |

These are **pair selections**, including incorrect ones. The two totals balance
in each round. For example, 14,882 + 2,220 + 566 − 19 − 430 = 17,219.

## Exchanging the editions during discovery

The writer can reuse the same discovered examples in either direction. Swapping
the two **inputs to discovery** poses an additional question. The score of a
literal alignment is symmetric. The rule for selecting a path on a tie can still
change the observations. For example, give all words equal votes and assume both
are uncommon.

| Left passage | Right passage | Best path recovered | Distinct words on each side |
| ------------ | ------------- | ------------------- | --------------------------: |
| a a b        | a b a         | a a                 |                           1 |
| a b a        | a a b         | a b                 |                           2 |

Both maxima have two matching positions. Only the second path qualifies. A
different choice among tied paths can also change which words remain inside an
interval. Newly learned origins can pass that difference to later rounds.

Run [discovery](run.py) again with the two files exchanged for BBE and YLT and
for the new pair. Use the three original rounds. In each round,
[transpose](direction.py) the exchanged indices and aligned positions back.
Count the selected pairs common to the two orientations, those found in just one
and the common pairs with different paths. Only after recording both runs
restore keys to count correct pairs within each group. Compare the oriented word
links **learned after** each of these rounds as well. This diagnostic leaves the
writer's examples unchanged.

## Explaining a particular writing decision

For each completed [writing intervention](../intervene.py), use the
[recorded passage pair and word link](explain.py). The intervention chooses
these cases after scoring. Their role is to explain specific changes.

1. For each word in the link, compare the support fraction of the selected
   partner with every eligible alternative. Record all tied runners-up. An
   absent runner-up means that no other pairing of that word reached two
   supporting passage pairs.
2. Find the passage's preferred path, actual votes, uncommon matches and highest
   eligible alternative **passage** at each end. Repeat on four inventories. Use
   literal matches, all second-search permissions, the selected permission alone
   and all second-search permissions except that one. Retain literal matches
   throughout. Check every competitor that could match two different uncommon
   words in the offered row. Recover paths in the original direction for both
   searches.
3. Require the recorded pair to be a reciprocal winner in the second search and
   ineligible with the permission withheld. Check whether that single permission
   would have sufficed. A required word link may need another discovered link as
   well. The writer's own intervention follows the effects of the changed
   training inventory through to the reply.
