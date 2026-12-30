# Compiling Similarity decisions for inference

**Compile a sparse graph while the data are incomplete. As soon as the compiler
can certify every comparison for a subject, it can answer that subject's
individual questions with two rank lookups.** An entire record of forced
individual answers can be served this way. Preserve the evidence needed to
answer Collection questions separately.

The [prototype](snapshot/) compiles the CSV in C++, opens it in Rust and also
runs the existing [Python word demo](snapshot/DEMO.md) through an adapter. The
[experimental format](snapshot/FORMAT.md) describes bytes and offsets
independently of any runtime. Only the sparse snapshot versions have been tested
from CSV to query. The studies of complete records test certification, rank
layouts and disk access separately.

The [experiments with simple Collections](collections/) compare the minimum
number of decisions with the space needed for an index. On the word file,
sharing identical graph rows saved about 20% of the reachability index while
preserving all inferences.

We also [generated a complete synthetic word record](functions/) consistent with
every original decision. A graph function with 37,588 bytes of data reproduces
the entire 9.36 MB rank table. This saving depends on how the missing answers
were chosen.

## Present coverage and the cost of completeness

Here a record is complete when every question about three distinct individual
Entities has one forced answer, as in
[Space AI's validator](https://github.com/mkanat/space-ai/blob/f2d6e7a/space/validate_words.py).
The only inputs here are consistent individual Entity decisions. Count a
question once when the alternatives are reversed.

| Measure                           |       Word file at f2d6e7a |
| --------------------------------- | -------------------------: |
| Entities                          |                      6,119 |
| Decisions                         |                     34,691 |
| Observed distances                |       30,206 of 18,718,021 |
| Forced preferences                |                     95,704 |
| Forced ties                       |                     34,498 |
| Forced individual questions       | 130,202 of 114,498,134,457 |
| Subjects with every answer forced |                          0 |

The [coverage check](snapshot/coverage.py) searches in both directions among
observed distances with a shared endpoint. An unseen distance leaves all three
answers possible. To reproduce it from the axioms root, run

```sh
.venv/bin/python -m ai.inference.experiments.algorithms.compiler.snapshot.coverage "$HOME/projects/space-ai/space/words.csv"
```

The observed distances form 3,224 connected components when arrow directions are
ignored. Each of the 18,687,815 missing distances starts as a separate
component. A decision can join at most two components. Completeness
[requires one component](certify/#minimum-input-and-a-special-case), so keeping
today's decisions and vocabulary requires **at least 18,691,038 more
decisions**. Connecting the graph alone does not force every answer.

At one million Entities the minimum from scratch is **499,999,499,999**
individual decisions. Storing each as four 32-bit fields would take about 8 TB,
before compilation. The sparse million-Entity trials have about five million
decisions each. The number of Entities alone is a poor indication of how large a
compilation will be.

## Recommended compiler stages

1. **Identify the input.** Record the source digest and the interpretation of
   sense labels. Build a new snapshot and publish it atomically. The last two
   [word file revisions](updates/) had equal row counts, yet only 46.5% of
   decisions belonged to wholly unchanged distance components. Prefer full
   rebuilds for occasional edits. For frequent localized edits, benchmark
   rebuilding affected components with stable identifiers, including the old
   components of removed ties.
2. **Intern labels.** Compare full UTF-8 names after hashing. Simple linear
   probing performed well for repeated labels. [Packed buckets](labels/)
   improved the time to open the label index and find three labels in Python.
   That saving was in microseconds. Keep the simpler format unless label lookup
   accounts for a substantial part of query time.
3. **Build the sparse graph.** Count and scatter pair occurrences into rows,
   sort within each row, merge ties and reject cycles. [Row sorting](build/) was
   faster than global sorting or hashing on both large sparse inputs. When a few
   Entities have many neighbors, try giving low-degree Entities the lower IDs so
   most lookups search a short row. The [pair index](pairs/) then took 44 MB on
   the hub example. A full-width hash table took 101 MB and was faster on hits.
4. **Choose reachability data by graph structure.** Keep exact search available.
   For short paths, measure the benefit of bounded lists. For deep graphs try
   [depth-first labels](reach/) with search for comparisons that the labels do
   not settle. Avoid building a global reachability matrix. In the
   [integrated comparison](snapshot/), lists won the 12,000-question batch on
   repeated words. One depth-first interval per group won on the connected grid
   and chain input.
5. **Certify completeness.** Scan groups in topological order. For each pair,
   check the previous group seen at each endpoint. Require a path for every
   consecutive comparison between distinct groups and coverage of all
   alternatives. The [scan](certify/) was 6.86 times as fast as sorting each
   subject's distances on a complete synthetic graph with 6,119 Entities. An
   incomplete subject still needs graph queries. Storing rows for just the
   certified subjects is a proposed extension.
6. **Choose a rank layout for complete data.** [Triangular pair ranks](dense/)
   worked well for random subjects. Per-subject rows worked well for repeated
   questions about one subject. Preserve equality and verify any proposed
   compression by class. A topological number is safe for an individual
   comparison only when that comparison is known to be forced.
7. **Keep the Collection inference path.** Store a bit per group for singleton
   groups with no incoming arrow. This avoided scanning the graph for certain
   midpoint questions. Index explicit decisions by
   [components of shared Entities](facts/), storing a count and either ranges or
   row numbers. Use the count to size the remaining exact problem before
   expanding it. One component already includes 34,419 of 34,691 word decisions.
   Fast selection alone cannot make a large geometric problem practical.

## Capacity and limitations

| Workload                                                  | What we established                                                                                                                                                                         |
| --------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Original words                                            | Median fresh Python process time fell from 127.74 to 20.85 ms for one question and from 736.68 to 22.56 ms for the demo with cached files and Search plus the extra bit.                    |
| 1,003,516 Entities in disjoint word copies                | A 239 MB Search file. With lists, 282 MB and 8.05 ms for 12,000 queries in the Rust reader.                                                                                                 |
| 1,060,864 Entities in a connected comparison graph        | A 204 MB file with depth-first intervals. The Rust reader took 15.46 ms for 12,000 queries, versus 42.54 ms for Search.                                                                     |
| 1,048,576 Entities in 4,096 known interchangeable classes | 27.26 MB for class membership and class-local ranks. This synthetic input was generated with that structure.                                                                                |
| Arbitrary complete record at 1,000,000 Entities           | Some answer sets require at least 1.11 TB in any self-contained lossless index. A triangular table of 39-bit ranks would take 2.44 TB. These are [bounds and storage calculations](dense/). |

For general complete records, plan for disk-backed compilation with 64-bit pair
numbers and file offsets. Partition pair occurrences into runs, sort and merge
within a memory budget, and provide external storage for grouping ties, the
comparison graph, ordering and reachability checks. Write the rank output in
blocks. The [disk tests](disk/) sampled page reads in a private 256 MiB file.
They measured about 125–130 µs for two uncached global rank reads. We did not
build a multi-terabyte record or establish an end-to-end compilation time for
one.

Even a complete individual record can leave Collection questions open. For
example, fix the strict order AB < AC < BC. The side lengths (1, 1.5, 2), (1, 2,
2.5) and (1, 2.5, 3) all have that order. A comparing B with the midpoint of A
and C can favor the midpoint, tie or favor B, respectively. Never substitute
numerical ranks for measured distances.

## Measurement scope

The linked studies include code, trial data, checks and reproduction
instructions. The benchmark processes ran serially on one CPU core using a
shared lock. Other system activity varied. Each study compares alternatives
within its own trials. Timings for individual stages use different inputs and
exclude different work, so adding them would give a misleading total.
