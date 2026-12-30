# Compiling individual answers with simple Collections

**Keep the original decisions as evidence. Compress the indexes and repeated
patterns.** When the input consists of individual Entity decisions, changing
them to simple Collection decisions cannot beat the minimum individual decision
count while preserving every inference. A program can still describe many of
those decisions in a few bytes.

## When a shorter description changes the answer

Take four Entities with all the individual answers of equally spaced points on a
line. Six individual decisions suffice. Three simple Collection decisions can
force the line and reproduce all twelve individual answers. But now B must be
the midpoint of A and C. The individual answers alone allowed other drawings in
which A prefers that midpoint to B.

For a finite, consistent list of individual decisions with no dimension limit,
merge tied distances and keep one arrow for each strict comparison that has no
other path. Keep just enough ties to connect each group. The
[minimum number of decisions](preserve/) preserving all inferences on the same
Entities is the number of retained ties plus the number of retained arrows. Even
nested Collections cannot improve that count.

On
[the word file at f2d6e7a](https://github.com/mkanat/space-ai/blob/f2d6e7a/space/words.csv),
we need **3,045 ties and 31,643 arrows, or 34,688 of 34,691 decisions**.

## Storage and lookup on the word file

We checked all 756,915 individual questions whose two distances occur in the
input, counting reversed alternatives once. The following
[lookup trials](partial/) start from pair identifiers in memory. The sizes
include the group codes, row offsets and lists of reachable groups. They exclude
the rest of the snapshot.

| 32-bit index                                   |   Bytes | Median time for all questions | Extra strict comparisons |
| ---------------------------------------------- | ------: | ----------------------------: | -----------------------: |
| One row per group                              | 383,744 |                      8.374 ms |                        0 |
| Share rows and keep distinct group tags        | 304,376 |                      8.535 ms |                        0 |
| Add selected comparisons of disjoint distances | 472,308 |                     10.492 ms |                   22,141 |

Simple Collections can compare two distances that have no Entity in common.
Adding such comparisons privately cut the strict arrow count by 20.4% while
preserving individual answers. The new paths cost more space and time in the
lookup index. Using them as evidence could change Collection answers.

Sharing rows saved 20.7% with all original distinctions intact. With 16-bit
entries and one tag bit, the index needed only 153,314 bytes. This was 20.1%
smaller and 5.8% slower than the unshared 16-bit index. Check the widths for
each new input.

We also found [47 disjoint cluster trees](words/) that can encode 2,034
decisions in 1,976 bytes instead of 32,544. This saves 5.51% of the decision
payload at 16 bytes per original decision. The tree encoding loses the history
of which decisions were supplied. Its comparisons must remain available to the
rest of the graph. Keeping the trees separate lost 19,299 forced answers
involving outside words. Reconnecting them preserved every original inference.

## Complete and structured inputs

- For [288 synthetic complete records](ordering/), a table of ranks per
  unordered pair always used fewer bytes than the tested chains of simple
  Collection decisions. Compare ranks only for distances sharing a subject.
- For [cluster trees](tree/), even the optimal simple Collection description of
  a balanced binary tree with 1,048,576 leaves saves less than 0.0001% of the
  decisions if only individual answers matter. A general tree index took 10.22
  MB and answered individual comparisons in about 45 ns. It also kept
  incomparable distances on separate branches distinct.
- For an [equally spaced line](line/) or a [lattice](structured/) forced by
  supplied Collection ties, we can compile positions or coordinates directly.
  Both examples fit in 4 MiB at 1,048,576 Entities. A matching pattern of
  individual answers alone authorizes using those coordinates only to look up
  the verified individual answers.
- In [groups of 64 Entities](blocks/), even perfect local line patterns saved
  only 1.39% when comparisons across groups required independent ranks.
  Repetition across groups accounted for the larger savings.

The million-Entity tests start with structured inputs. They measure the cost of
using a known structure. They do not establish that arbitrary records can be
compressed to that size or that discovering the structure is cheap.
