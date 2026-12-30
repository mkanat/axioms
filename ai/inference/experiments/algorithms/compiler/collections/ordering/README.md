# Encoding a complete individual record with simple Collection decisions

**Store a rank per unordered pair and compare ranks only within one subject's
row.** Allowing simple Collections lets us link all the distances in one chain.
That can save decisions. The same ordering was smaller as a direct rank table in
every one of our 288 synthetic trials.

This experiment starts from a complete set of answers about individual Entities.
The only original decisions are individual decisions. We allow
[comparisons of disjoint differences](../../../../../../algorithms.md#the-disjoint-differences-algorithm)
through simple Collections. We do not search for stronger geometric descriptions
such as midpoint constraints.

## Preserving all the original inferences

For each subject, sort its alternatives by the answers. Keep only comparisons of
adjacent alternatives, including ties. This recovers the entire row by
transitivity.

We can assign a number to every distance in a way that preserves each row. Two
disjoint distances may receive the same number without any decision requiring
them to be equal. They may also receive different numbers without any decision
determining which is shorter.

For example, let AB and CD each be shorter than AC, AD, BC and BD, with those
four distances tied. All individual answers are forced. The individual record
allows AB to be shorter than CD, equal to it, or longer. A full ordering fixes
one of these three answers. Treating that choice as evidence could change the
answer to the simple Collection question about (A,C) comparing (B,C) with (A,D).

**Decode only the comparisons sharing an Entity.** Sorting the alternatives of
each subject by the stored ranks recovers exactly its original row. Every
constraint so recovered follows from the original record, and every original
decision occurs in those rows or follows by transitivity. Thus they allow
exactly the original drawings, even for subsequent Collection queries. This
saves storing an extra copy of the individual decisions if reconstructing the
constraints is acceptable and provenance is unnecessary. For fast Collection
inference we may still want the graph. For an incomplete record this decoding
can invent individual answers too.

## Constructing the codes

Let $n$ be the number of Entities and $m=n(n-1)/2$ the number of distances.

1. Merge ties, keeping a forest of individual tie decisions. In the directed
   graph of remaining groups, keep one original comparison for each strict arrow
   that lacks an alternate path. These retained decisions give the minimum
   individual count. Each tie component needs connectivity, and each strict
   cover needs a direct witness.
2. For each group, find the length of its longest outgoing path. Subtract this
   length from the overall maximum to get its rank, shortest first. Every strict
   arrow increases rank. The number of distinct ranks $h$ is the smallest
   possible since each step of a longest path needs a new rank. The compiler can
   compute these lengths in one reverse topological pass.
3. Sort the distances by rank, keeping true tie groups together. Join each
   consecutive pair by one preference or tie. A shared endpoint permits an
   individual decision. Otherwise use three simple pairs to compare the two
   distances after cancellation. For AB and CD the question above compares AB/2
   with CD/2. This code uses exactly $m-1$ decisions.
4. Decode by walking the chain. The first rank is zero. Increment on a
   preference and keep the same rank on a tie. For each subject check all
   consecutive comparisons, then reconstruct its sorted row including ties.

The [program](compare.py) packs actual payloads and verifies packed integers on
readback. It measures four representations, excluding common Entity labels,
format tags, lengths and field-width metadata. All bit counts round up to whole
bytes at the end of a stream.

| Payload        | Fields                                                                                     |
| -------------- | ------------------------------------------------------------------------------------------ |
| Individual     | Three Entity IDs and a tie bit per retained decision, with the preferred alternative first |
| Explicit chain | Two unordered pair IDs and a tie bit per decision                                          |
| Shared chain   | One pair ID and a tie bit per distance in traversal order, with the first flag unused      |
| Direct ranks   | One rank per distance in lexicographic pair order                                          |

Widths are the minimum whole bits for $n$, $m$ or $h$ possibilities. The
explicit chain stores the two distance IDs that determine the question. Storing
separate triples of Collections would cost more. Direct ranks need at most the
width of a pair ID and omit the additional bit per distance. This comparison
concerns fixed-width encodings. A specialized representation can exploit
structure beyond these fields.

## Four Entities

We enumerated all weak orders on six distances and deduplicated their individual
answers. This yielded all
[3,147 labeled individual patterns](../../../../../collections/support/four_costs.md).
The table counts those patterns by minimum individual decision count and by the
number of disjoint comparisons still open.

| Individual decisions | None open | One open | Two open | Three open |
| -------------------- | --------: | -------: | -------: | ---------: |
| 5                    |     2,559 |      270 |        0 |          0 |
| 6                    |         0 |      276 |       24 |          0 |
| 8                    |         0 |        0 |       12 |          6 |

The five-link chain saves at least one decision on 318 patterns. Every one of
those patterns has an open disjoint comparison. Altogether 588 patterns would
gain extra conclusions if we let the reader use all the chain's comparisons as
evidence.

## Larger records

We generated six families for 16, 64 and 128 Entities with 16 seeds at each
size. Each starts from symmetric levels and supplies only the individual answers
they imply. Such rankings can be realized by perturbing the distances of a
regular simplex. The compiler uses just the comparisons in each row. The levels
in the generator can therefore differ from the final ranks.

- **Strict** assigns a shuffled permutation of distinct levels.
- **Bins** assigns each distance an independent uniform level from 0 to 15.
- **Line** uses equally spaced positions with shuffled labels.
- **Blocks** uses the bit length of the exclusive OR of two shuffled labels,
  giving a binary hierarchy of tied groups.
- **Rounds** uses the exclusive OR itself. Each level is a perfect matching, so
  every subject has one distance of each rank.
- **Chain** visits every pair in the alternating row order from the
  [certification study](../../certify/#minimum-input-and-a-special-case), after
  shuffling labels.

The table gives column medians at 128 Entities. The chain always used 8,127
decisions. Open counts all disjoint comparisons that the chain fixes without
support in the original decisions. These counts include consequences of the
chain beyond its explicit links.

| Input  | Individual decisions |        Open | Ranks | Individual bytes | Explicit chain bytes | Shared chain bytes | Direct rank bytes |
| ------ | -------------------: | ----------: | ----: | ---------------: | -------------------: | -----------------: | ----------------: |
| Strict |             15,689.5 | 1,722,257.5 |   442 |         43,146.5 |               27,429 |             14,224 |             9,144 |
| Bins   |                8,127 |           0 |    16 |           22,350 |               27,429 |             14,224 |             4,064 |
| Line   |               15,288 |   5,000,238 |   127 |           42,042 |               27,429 |             14,224 |             7,112 |
| Blocks |                8,127 |   4,620,768 |     7 |           22,350 |               27,429 |             14,224 |             3,048 |
| Rounds |               16,128 |   9,410,208 |   127 |           44,352 |               27,429 |             14,224 |             7,112 |
| Chain  |                8,127 |           0 | 8,128 |           22,350 |               27,429 |             14,224 |            13,208 |

Across the [288 trials](results.csv), the chain used fewer decisions in 170 and
its explicit payload used fewer bytes than individual triples in 159. In every
trial where the chain saved decisions, at least one of its links answered a
previously open disjoint question. The rank payload beat all three other
uncompressed payloads in all 288 trials. Compressing the shared chain and the
ranks separately with zlib level 9 left the ranks smaller in all 288 trials.
These are exact counts on these synthetic inputs, with no assumption about their
prevalence in real data.

The program uses full reachability bitsets to count open disjoint comparisons
and to find the minimum individual description on small graphs. These are
analysis costs. Computing the ranks alone requires no such table. See the
[dense study](../../dense/) for separate measurements of rank lookup and
capacity. No timing conclusion follows from the byte counts here.

## Reproduction

From the repository root, run the following command. The four-Entity counts go
to standard error. CSV columns `extra` and `open` count unsupported chain links
and all open disjoint comparisons respectively. Zlib output sizes may depend on
the installed version.

```sh
d=ai/inference/experiments/algorithms/compiler/collections/ordering
flock /tmp/axioms-compiler-bench.lock taskset -c 7 timeout 70s prlimit --as=2147483648 -- .venv/bin/python "$d/compare.py" > /tmp/ordering-results.csv
diff "$d/results.csv" /tmp/ordering-results.csv
```
