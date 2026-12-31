# How many chances did a word have to move?

The [first comparison](../README.md) measured where a Mass could occur while
holding two others still. Even with the same positions to test, there may be
many more **training occurrences** of one fixed pair than the other. This
[development follow-up](plan.md) separates these two senses of opportunity.

## A small example

Hold Y one place before C. Can X occur three places before C? A training
paragraph beginning with Y C supplies no evidence on that question. A paragraph
beginning two places earlier does. Each such occurrence supplies a site to test
for X. Every intervening position belongs to the same paragraph.

Suppose the first candidate provides twelve sites, with X in place at sites 6, 8
and 10. The second candidate provides four, with X in place at sites 1 and 4.
Both get one point for this alternative position. What happens with four sites
each?

| Restriction       | First candidate | Second candidate |
| ----------------- | --------------- | ---------------- |
| First four        | Absent          | Present          |
| Last four         | Present         | Present          |
| Two from each end | Absent          | Present          |

Each comparison retains the **same number of sites** per candidate, chosen
without looking at whether X occupied them. For an odd limit the earlier end
gets one more site. Training order is the order of paragraphs in the saved text.
Repeated passages count repeatedly and the two candidates can occur in different
kinds of prose.

## Which comparisons enter?

Use the earlier strict sample. Both candidates have identical signed sets from
each individual origin and identical support at each of the ten requested
triples. At least one requested triple is shared. Score each answer by summing
over the other possible positions on these shared triples. Keep the same five
writers and the same three outcomes for the next Mass. Moving C itself fixes X
and Y, giving identical sites already. This check concerns only X and Y.

- `opportunities` counts original eligible training sites. A site eligible for
  multiple questions contributes to each.
- `more` counts observed alternative positions without any restriction. Each
  position contributes at most once per triple.
- `first`, `last` and `ends` count those same positions after restricting
  training sites as above. For each position independently use the smaller
  number of sites provided by the two fixed pairs.

The columns `shared`, `kept` and `empty` count the original shared triples,
those retaining the requested position for both proposals in both moving roles
under every restriction, and openings retaining none. The full comparison still
uses **every original shared triple**. Rows beginning with `surviving_` use only
retained triples for every score, recording a tie when an opening retains none.
Rows beginning with `complete_` restrict to openings retaining all shared
triples. `ten` requires all ten originally shared, `lexical` requires alphabetic
words, `short` requires a literal alignment under five and `sparse` uses the
existing one opening per article selection.

A [separate check](direct.md) holds equal the yes or no answer to all 31
questions about the original five visible positions together with C. It uses the
[larger Collections](../../depth/README.md) at these same openings. `same`
requires identical answers to every question. `full` and `partial` divide those
cases according to whether every answer was positive. `different` counts the
remaining openings. Use all the original shared triples in these comparisons.

## Evidence and verification

The [collector](run.py) selects the earlier strict comparisons. Each opening
contributes two rows to `words`, each consisting of five visible Masses and the
proposed next one. The [search](observe.cpp) records 60 observations per row,
comprising the ten original and twenty alternative placements for each moving
Mass. Each record in `sites` contains six unsigned little-endian 32-bit numbers.

| Field | Interpretation                                                    |
| ----- | ----------------------------------------------------------------- |
| n     | Eligible occurrences of the fixed pair                            |
| k     | Occurrences with the moving Mass at the specified position        |
| first | Rank of its first observation among eligible sites, starting at 1 |
| last  | Rank of its last observation                                      |
| start | Absolute training start of its first observed triple              |
| stop  | Absolute training start of its last observed triple               |

The final four fields are zero on an absence. Hashes select where to check a
full ordered key. A collision cannot establish presence. The order of checks
within a row is given by [shapes](report.py). The [audit](audit.py) checks all
first observations including absences against the earlier independent
three-position scan, validates the ranks and both moving roles and reopens a
systematic sample of last training positions. It verifies that a longer reach
never increases opportunities for a fixed pair.

A second [rank check](postings.py) uses the independently sorted positional
index. It takes the first fifty distinct adjacent Y C pairs with one through 256
recorded opportunities for X two places before C. Find every occurrence of each
Y C by binary search. Skip a pair if this larger list, which includes places too
near a paragraph boundary, exceeds 256. Restore the remaining occurrences to
training order and check all sixteen X questions for those pairs. Selection
depends on the recorded counts, so it checks the evidence at those sites only.

The [small test](test_equal.py) directly enumerates every site in miniature
paragraphs, testing 43,860 records at four input block sizes. Explicit slices of
all 511 binary sequences of lengths zero through eight check every possible
retained length. The [join test](test_direct.py) checks equality at each size,
the direction of examples and changes in the order of replies.

```bash
p=ai/training/prose/overlap/replies/joint/mobility/equal
for file in plan before direct-plan direct postings; do
  sha256sum --quiet -c "$p/$file.sha256"
done
m=ai.training.prose.overlap.replies.joint.mobility.equal
python3 -m unittest "$m.test_equal" "$m.test_direct" "$m.test_postings"
for action in run audit report postings direct examples; do
  python3 -m "$m.$action" dev
done
python3 -m ai.training.prose.overlap.replies.joint.directions "$p/results/dev.txt" X_opportunities X_more X_first X_last X_ends --panel all
```

The first three actions require the earlier joint observations and signed sets.
The last two require the larger Collections as well. The examples use article
attribution only after choosing the cases.
