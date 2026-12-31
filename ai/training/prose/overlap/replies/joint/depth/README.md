# Do larger Collections help choose the next Mass?

The [exchange study](../../../depth/equal.md) asked several questions about the
same positions. Some could distinguish genuine continuations given the wrong
openings. In this [development comparison](plan.md) two different answers were
actually issued for **one** opening. The [paper](../../../../../../symbols.md)
permits a Collection as an origin. Does extending an origin help here?

## Questions that can be asked before seeing the answer

Take the last five visible Masses and just the first Mass of a proposed
continuation. Every question contains that proposed Mass. Include any nonempty
subset of the five visible origins. Each answer requires a single training
paragraph with the whole specified pattern, in order, at the exact
displacements. Unspecified positions are free inside that paragraph. The total
is 31 questions. There are five pairs, ten triples, ten fours, five fives and
one six. Each size has exactly one uninterrupted question.

The [balanced checks](../../../depth/balanced.md) use four questions each at
sizes three, four and five. Keep the proposal and one fixed origin in every
question. With the **nearest** fixed, one can ask whether positions farther away
add information to that pair. With the **farthest** fixed, the span is always
five steps and all four opportunities contain gaps at each size. The three
balanced choices of four positions are all included. Requiring both answers to
meet all four triple questions or all six four-position questions tests what an
extension can add when shorter observations make no distinction.

The [additional control](matched.md) requires all five signed pairs for both
candidates and identical results on **every** uninterrupted question. Any strict
preference there comes from gaps.

## Samples and denominators

- The earlier [competing replies](../README.md) keep their first-position
  comparisons. They already require all five signed pairs in both candidates and
  a complete six for the author and both proposals.
- The [combined choice](../../../../combined/plan.md) is compared separately
  with the strong literal and direct article choices. Omitted ledger entries
  have the ordinary one-site column reply. Use each opening with five visible
  origins and distinct real first proposals. Draw up to 65,536 of these openings
  per comparison. Every author answer remains eligible, including End. Later
  proposed positions play no part in this group.
- The lexical restriction asks for alphabetic Masses at the five visible
  positions, both proposals and the actual next position. It is descriptive. The
  sparse panel retains only one sampled opening per article in each comparison,
  before applying later restrictions.

A single author's continuation can agree with at most one proposal. Keep all
cases of disagreement with both. In the recorded counts, each cell gives
**issued / tied / rival**, including on rows where the rival was correct. Each
size counts sets with at least one witness. A common Mass can have many
witnesses but contributes at most one point per tested set.

For a strict change from the issued answer to the rival when it has more
support, count gains in the rightmost part of the `rival` row and losses in the
rightmost part of the `issued` row. Neither proposal being correct makes no
contribution to a gain or loss. To assess how a measure discriminates, restrict
to cases where one is correct. Add the leftmost part of the `issued` row and
rightmost part of the `rival` row, and give half credit to ties in these two
rows. Compare the result to always choosing the issued answer and always
choosing the rival at the exact same openings.

The [directional check](../directions.md) also gives equal weight to the two
directions of exact agreement. It reports each separately. One direction may
have many fewer examples. For a different question, the
[Mobility comparison](../mobility/README.md) examines the other displacements
available to each Mass, holding the remaining two fixed.

## Reproduce

Use the sealed competing reply streams, the full combined next-position
decisions, the combined prior, the literal alternatives and the article change
ledger. The [collector](run.py) merges disagreements before sampling. The
[reverse search](observe.cpp) starts at the proposed Mass and looks back through
specified visible positions. It stores the earliest training start of every
successful pattern. A further position can only extend a chain observed at that
same occurrence. The direction of search serves as an independent check on the
earlier forward scans.

```bash
p=ai/training/prose/overlap/replies/joint/depth
sha256sum --quiet -c "$p/before.sha256"
sha256sum --quiet -c "$p/matched.sha256"
python3 -m unittest ai.training.prose.overlap.replies.joint.depth.test_proposals
for action in run audit report matched; do
  python3 -m ai.training.prose.overlap.replies.joint.depth."$action" dev
done
python3 -m ai.training.prose.overlap.replies.joint.depth.examples dev
```

The [audit](audit.py) checks all successful patterns against the training
positions. It also checks that all their smaller eligible parts are present. For
the earlier studies it compares every pair and triple to the forward scans. For
exact proposals it compares all uninterrupted decisions to the separate one-site
widths. For the combined study, a [direct replay](candidates.cpp) checks every
original opening and the eligible disagreements in order. An independent sample
of 512 proposals uses the [positional index](../../../lookup.md) at all five
sizes, skipping patterns requiring more than 2,048 starts to be visited.

On the small copy, append `--pilot` to each loop command to check the combined
comparisons alone, using the pilot's short literal instead of the strong choice.
The pilot replayed 75,452 openings, checked all 330,833 positive witnesses and
agreed on all 29,450 independent contiguous decisions. The independent lookup
checked all 2,560 sampled queries without a cap, including 1,959 absences. A
[separate test](test_proposals.py) enumerates all 4,096 proposals over three
known and one absent Mass. It checks all 126,976 first positions or absences
under four different input block sizes, including the case of two Masses
assigned to the same preliminary index.
