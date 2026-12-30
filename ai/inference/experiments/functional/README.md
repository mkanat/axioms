# Deriving functions from fixed rank lists

We want an exact integer at each position. We give each method the list and its
shape. All list-specific parameters, corrections, indexes and changes to the
order count toward the size. The code for each method is shared across inputs
and excluded. These are separate research programs with different access
requirements.

## Combining functions

[Recursive Function Selection](integrated/) fits formulas, divides the pairs and
tries new Entity numbers in one search. We compared the result with prediction
from previously decoded ranks and the packed list. In 12 new synthetic universes
the tree won five times with the original numbers and never after random
renumbering. In a follow-up, graph and coordinate models improved eight of the
24 files.

The [multiple-function study](multiple/) compares seven searches across the 17
development lists and 24 additional synthetic lists. It investigates the cost of
choosing a function, gives examples of discovered selection rules and separates
the blind results from follow-up searches informed by the generators. For the
original word lists, modeling graph links and corrections together reduced the
archive to 20,859 bytes. Learning a second score from earlier corrections
reduced the word-vector archive to 1,502,449 bytes. Both require sequential
decoding.

## Searching for mathematical rules

The [comparison across 17 universes](panel/) includes seven more ways to
complete the same word decisions, six sets of human image ratings and two sets
of observations. The [literature review](literature/) explains three approaches
to finding expressions, with an example.

First decide whether we need to preserve the integers, the Ordering, or only the
individual answers. The [Ordering test](panel/orderings.md) determines when
individual answers force even the comparisons of disjoint pairs. In one
[answer-preserving experiment](freedom/), changing 522,242 of 523,776 ranks
allowed a formula using just 1,281 bytes.

| Search                                                    | What the tests established                                                                                                            |
| --------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| [Longer arithmetic expressions](beam/)                    | Searching for a second formula for the errors recovered two rules missed on the first pass.                                           |
| [Evolving expressions](evolution/)                        | Up to 31 tokens recovered four hidden rules across repeated trials. The five-token search missed all four.                            |
| [Shared expressions across rows](shared/)                 | A single 23-byte description generated 2,096,128 ranks in a synthetic example.                                                        |
| [Polynomial coefficients](panel/#recovering-a-polynomial) | Repeated differences recovered the six terms of a quartic even with 28,545 altered entries.                                           |
| [Hidden classes and arithmetic](classes/)                 | Learning 32 classes recovered the permuted quartic. Most savings came from the classes themselves.                                    |
| [Ordering the outputs of a formula](distinct/)            | A rule with different coefficients reproduced 2,096,128 distinct ranks exactly.                                                       |
| [Hidden line and circle coordinates](relabel/)            | Two methods recovered a cyclic rule even when the rank for each gap was random.                                                       |
| [Tree distances](metric/)                                 | Two overlapping hierarchies could be separated and recovered in 21 synthetic trials.                                                  |
| [Functions of ranks to reference Entities](circuits/)     | The search derived the combining operation as well as four reference columns on a synthetic test.                                     |
| [Hidden voting attributes](empirical/)                    | Given the scoring rule, the ranks sufficed to recover 16 voting columns up to sign and order.                                         |
| [Exact human rating means](observed/)                     | Preserving individual answers required 65 to 112 ranks in the six datasets.                                                           |
| [Boolean formulas](boolean/)                              | Recovering 17 terms was possible even after 18,602 edits. The exact expanded expression for the edited data needed millions of terms. |
| [Recurrences](recurrences/)                               | On both original word lists an exact fixed affine recurrence needs a window of over nine million entries.                             |

The successes on planted examples establish that the searches can recover those
structures. The lower bounds in the studies each concern a particular family of
functions.

## Input files

Both tests concern the same 6,119 Entities. The original decisions leave most
answers open. We fixed two ways to fill in those answers **before** the
compression trials. Recreate the lists from the axioms root with the linked
instructions.

| Input                                                                   | Default path                   | SHA-256                                                            |
| ----------------------------------------------------------------------- | ------------------------------ | ------------------------------------------------------------------ |
| [Graph](../algorithms/compiler/functions/#files-and-reproduction)       | `tmp/word-ranks/ranks.bin`     | `5717cf785cd2ff93a9b95c814a55c56620cff6e259d9901849a13d84e44aa0cf` |
| [Word vectors](../algorithms/compiler/functions/semantic/#reproduction) | `tmp/semantic-ranks/ranks.bin` | `36cb5b20a3d375080c911ff57f1c8cabd5e50fc1fef42fddbddb812917cfe7e0` |

Each file has a ten-byte header and 18,718,021 ranks in pair order. For each
smaller Entity ID in ascending order we list all larger IDs in ascending order.
A nibble stores the rank minus one, low nibble first. The last high nibble is
zero padding. Each file takes **9,359,021 bytes**.

The fitting programs had no word labels, original decisions, edge lists, model
weights or original vectors. We knew which methods generated the files. The
studies explore candidates and tune their parameters on these two inputs.
Additional controls in the individual studies test how relabeling, shuffling and
changing the source structure affect the result.

## Selecting a method

If the input is just a sequence, try the [piecewise compiler](pieces/). It
accepts an arbitrary nonempty list of unsigned 64-bit integers. For a triangular
rank table also try functions of the two Entity IDs. Compare sizes against
direct packing and a standard file compressor. Reopen and check every output.
Choose among the methods that satisfy the intended access pattern.

### Direct lookup

| Method                                               |     Graph | Word vectors | What the reader does                                                        |
| ---------------------------------------------------- | --------: | -----------: | --------------------------------------------------------------------------- |
| [Packed integers](../algorithms/compiler/functions/) | 9,359,021 |    9,359,021 | Read half a byte.                                                           |
| [Search and landmarks](landmark/)                    |   145,197 |       Packed | Search from both endpoints. Additional labels let us trade space for speed. |
| [Coordinate fit with indexed corrections](patches/)  |  Untested |    2,806,909 | Test a list of correction positions and compute a dot product.              |
| [Shared palettes](access/)                           | 4,908,870 |    8,334,274 | Find the small dictionary for the group and unpack its local code.          |
| [Repeated blocks](grammar/)                          | 5,556,113 |       Packed | Follow block references.                                                    |
| [Piecewise functions](pieces/)                       | 5,956,099 |    9,307,683 | Locate a page and descend its tree. Includes a 24-byte header.              |
| [Short expressions](symbolic/)                       |    Packed |       Packed | Evaluate a formula and check for exceptions.                                |

Sizes are in bytes. Packed means the method kept the literal list as its
fallback. Index counts exclude allocator overhead and query scratch space. Read
the timing comparisons within each study. Different studies used different query
batches and cache conditions and some ran concurrently on separate cores. The
numbers do not establish a single ordering by lookup speed across studies.

### Regenerating a list

| Method                                                                                           |     Graph | Word vectors | Access after opening                                     |
| ------------------------------------------------------------------------------------------------ | --------: | -----------: | -------------------------------------------------------- |
| [Graph and exceptions](../algorithms/compiler/functions/semantic/#cost-of-reproducing-this-list) |    37,588 |   10,184,376 | Expand the graph and corrections before searching.       |
| [Predict from earlier rows](reorder/)                                                            |   297,386 |    4,200,854 | Sequential                                               |
| [Signed dot product](factor/)                                                                    |   964,272 |    2,425,827 | Decode parameters, then at most 1,024 entries per block. |
| [Predict from earlier decoded entries](context/)                                                 | 1,409,385 |    2,523,612 | Sequential, requires matching numerical operations       |
| [Fit intervals between ranks](ordinal/)                                                          |  Untested |    1,722,599 | Sequential                                               |
| [Binary decision diagrams](bits/)                                                                | 3,407,415 |    9,116,184 | Expand node arrays for fast access.                      |
| [Joint prediction of graph records](multiple/graph/)                                             |    20,859 |     Untested | Expand the link and correction records together.         |
| [Learn a second score during decoding](multiple/ordinal/)                                        |  Untested |    1,502,449 | Sequential                                               |
| XZ, preset 6                                                                                     | 2,311,844 |    6,887,556 | Sequential                                               |

The signed dot product study also measures other block sizes. The decision
diagram study distinguishes the encoded size from the much larger arrays it uses
in memory. The context study demonstrates a concrete case in which switching the
numerical library's CPU kernel breaks decoding. For durable data use exactly
specified calculations.

## Mathematical results

- [Limits on polynomial and matrix formulas](limits/) establishes the exact
  degree needed for a polynomial in the index. It also bounds how many
  coefficients and how many coordinates simpler formulas would require.
- [Scores for individual answers](scores/) studies a different objective. It can
  discard distinctions between lists that give the same individual answers. It
  gives a storage bound even with ties, but its decoding cost precludes general
  use on large lists.
