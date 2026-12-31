# How many positions determine the original text?

For **these prepared training sets**, the minimum number of positions that must
be counted together to recover every nonempty row, with all repetitions, can be
surprisingly small.

| Training collection      |        Tokens |       Rows | Distinct rows | Minimum relative order | Minimum absolute order |
| ------------------------ | ------------: | ---------: | ------------: | ---------------------: | ---------------------: |
| [Brown](brown.tsv)       |       919,318 |     45,583 |        44,855 |                      3 |                      3 |
| [Books](books.tsv)       |       992,834 |     46,001 |        43,218 |                      3 |                      3 |
| [WikiText-103](wiki.tsv) |    99,203,929 |    860,942 |       835,839 |                      3 |                      3 |
| [Tatoeba](tatoeba.tsv)   |    14,632,040 |  1,635,630 |     1,635,364 |                      5 |                      4 |
| [PG-19](pg19/README.md)  | 2,379,580,332 | 37,304,246 |    33,673,938 |                      4 |                      4 |

This concerns **exact joint counts**, including repetitions of a placement and
every possible signed offset within the same row. The paper's set of observed
distances drops the counts. A relative observation of order three records three
Masses with their positions relative to one of the three. An absolute
observation records the same Masses at three fixed positions from the start.
Order counts slots, including the origin if we use a slot for it. Each table
includes the lower orders, equivalently by repeating a slot. We assume no
supplied row lengths or number of distinct rows.

A bag here retains each row's case-folded Masses in order, including
punctuation. It loses row order and associations to books, articles and authors.
Even a successful reconstruction recovers only the observed Masses and all their
**observed** Mobility. Which new places they could go, and which Meaning each
occurrence conveys, remain open.

## A distinction the choice of origin makes

There are **exactly 3,381 bags** with Tatoeba's relative counts through four.
Allow a free coordinate system tied to the start of each row and four suffice
for uniqueness. Putting a common Start and End into the text, while still
charging a slot to observe each, leaves a four-position ambiguity.

One can check the last point independently in [64 locations](four.tsv). There
are two groups of 32 rows, every row present once. In each group remove the 16
rows marked −1 and give each row marked +1 a second copy.
[Every ordered four-position count](four.py) remains the same, even with common
boundaries. An absolute count on four positions changes, as does a relative
count on five. Either direction of each change works. These examples came from
solving the count equations after the [initial search](../trades/README.md)
through short lengths.

Of 248 remaining candidate types in the full calculation, 232 can occur zero,
one or two times. Eight are forced absent and eight forced present once. **Only
the original bag has the observed total number of distinct rows.** Providing
that single additional number would thus resolve this ambiguity. It would give
no information about original source order.

## Why a small order can be enough

Think of inspecting a single cell in an all-to-all matrix. If some Mass occurs
just once, the signed distances and Masses relative to it reveal its entire row,
one position at a time. Subtract that row's contributions everywhere. Another
Mass might now occur just once. One distinctive observation can therefore
recover many common words too.

More generally, given counts through $k$ positions, fix a pattern on at most
$k-1$ of them. Read all possible values at each remaining offset with the last
slot. Include absence by subtracting the sum of all observed values there from
the total for the pattern. If each offset has a single value, including absence,
we have recovered one whole row and its multiplicity. Every placement would see
precisely that row at precisely that alignment. Remove all its copies and
continue.

The [initial procedure](plan.md) used single occurrences and positive absolute
keys. A follow-up also searched nonconsecutive relative keys, then solved the
small remainders by counting. All three steps work with the same observations.
Each step changes which question we ask.

### How to obtain the absolute view

For a nonempty pattern $P$ of Masses at specified nonnegative positions, let
$U(P)$ sum over a free origin anywhere in the row and require the pattern at
those offsets. Sum over every possible Mass of the origin. Denote by $P+1$ the
same pattern one place farther away. Then

$$
A(P) = U(P) - U(P+1).
$$

Every placement with room on the left cancels. Only the ones starting from
position zero remain. Thus relative counts through $k$ give absolute counts
through $k-1$. In the other direction, summing absolute counts over translations
gives relative counts of the same order. The same subtraction from the other end
gives right-aligned counts. With a second spare slot, count rows containing a
given pattern that reach position $n-1$, then subtract those reaching $n$. This
gives counts on rows of length exactly $n$. [Code](finish.py) and
[direct checks](test_finish.py) implement these differences.

### A general guarantee, with an algorithm

For a bag of $R>0$ rows, $k=\lfloor\log_2 R\rfloor+2$ relative slots always
suffice. This is sharp in the worst case by the
[collision bound](../equivalence/README.md#how-deep-must-the-matrix-go), adding
identical rows on both sides when needed. This worst case allows arbitrarily
long rows. For a known short maximum length the bound can improve.

1. Read $R$ as total tokens minus total adjacent ordered pairs. The maximum
   absolute separation plus one gives the longest row. Right-pad shorter rows
   with absence. Requiring absence at several positions only needs the first
   missing position. A selection with a later positive position is impossible.
2. Look at the absolute distribution in each column. If a position varies,
   select one of its least frequent **present alternatives**, including an
   observed absence. At most half the selected rows remain. Repeat within those
   rows.
3. After at most $\lfloor\log_2 R\rfloor$ restrictions all selected rows are
   copies of a single type. One further absolute slot suffices to read their
   contents. Subtract the copies and continue.

[The inverse](invert.py) stores only the joint counts and derived quantities
while decoding. [Tests](test_recover.py) include 2,311 exhaustive tiny bags with
mixed lengths and repetitions. They also check the limits by exhibiting a
collision at the preceding order.

## What we ran at corpus scale

**A certificate of recoverability** can use the actual training rows to find
keys cheaply. The implication for any other bag with identical counts follows
because _each selected key_ would have the same extension counts in that bag.
The entire reading and subtraction sequence is forced. We never materialized the
enormous full tables or measured the cost of inverting them. Searching for keys
from counts alone could take far longer.

The [first pass](rows.hpp) exhausts Masses occurring once, then at order $k$
uses up to $k-2$ positive positions fixed from the left. One absolute slot
remains for reading the row. Each column group counts distinct types, so several
copies of a single type can be read together. A value distinguishing one type
from the others can disappear from the search only by removing that type. The
following cells are **rows still present**, with copies, after each order
reaches a fixed point.

| Input    |    After 2 |    After 3 |   After 4 | After 5 | After 6 |
| -------- | ---------: | ---------: | --------: | ------: | ------: |
| Brown    |     25,244 |      1,236 |         0 |       0 |       0 |
| Books    |     33,897 |      5,258 |        78 |       0 |       0 |
| WikiText |    670,422 |     27,975 |        80 |       0 |       0 |
| Tatoeba  |  1,603,738 |  1,462,743 |   222,294 |   1,528 |       0 |
| PG-19    | 35,501,880 | 23,606,263 | 1,290,881 |  58,454 |       0 |

In [PG-19](pg19/README.md), the remaining 1,290,881 paragraphs at order four can
**all** be recovered without going to order five. Changing the search within the
same counts made a difference of two orders. We checked that calculation
separately, including a reverse check of each distinguishing placement on the
complete bag.

[Another search](extend.cpp) at each chosen order then looks for relative
patterns with just one placement among the remaining distinct types. Interleave
absolute and relative searches until neither advances.
[Independent replay](check/README.md) verified **4,189,258** key removals across
the following five runs and matched every remaining bag byte for byte.

| Run                            | Rows left | Types left | Possible types before solving | Types still possible and unresolved |
| ------------------------------ | --------: | ---------: | ----------------------------: | ----------------------------------: |
| [Brown 3](brown3-keys.tsv)     |         0 |          0 |                             0 |                                   0 |
| [Books 3](books3-keys.tsv)     |       538 |        123 |       [128](books3-joint.tsv) |                                   0 |
| [WikiText 3](wiki3-keys.tsv)   |       170 |         43 |         [43](wiki3-joint.tsv) |                                   0 |
| [Tatoeba 5](tatoeba5-keys.tsv) |       240 |        240 |     [240](tatoeba5-joint.tsv) |                                   0 |
| [Tatoeba 4](tatoeba4-keys.tsv) |     4,976 |      4,976 |   [5,066](tatoeba4-joint.tsv) |                                 248 |

### Resolving the remaining candidates

At this point [start only with counts](residual.py). For each possible length
and position, we have a list of observed Masses. Try them in order and reject a
partial row if _any_ requested combination has zero count in the relative, left,
right or length-specific table. This includes every type that any consistent bag
could contain. If only one candidate can contribute a certain count, its
multiplicity is forced by division, allowing multiple placements in that row.
Remove it and repeat. Candidates needing an exhausted count have multiplicity
zero.

This settles every row in the first four runs. In the last one we can
[resolve all 248](tatoeba4-absolute.tsv) with absolute counts through four. To
see exactly what remains ambiguous with relative counts alone, retain one
variable per candidate. For each observed pattern, its count must be the sum
over these variables multiplied by that pattern's number of placements in the
candidate. After merging identical equations there are **2,374 equations of rank
233**. [Exact elimination](solutions.py) leaves 15 free multiplicities. Each is
bounded by its smallest observed count divided by its contribution there, taking
the minimum of the integer bounds over all its patterns. Enumerate their
possible values and discard a branch only if a required multiplicity can no
longer be integral and in range. Every full assignment is checked against every
equation. Reversing the candidate order reproduced
[the same solutions](solutions.txt).

The matching lower bounds come from [whole-bag changes](../trades/README.md) for
orders two and three and the [four-position changes](four.tsv) above. The
equalities concern arbitrary bags of nonempty rows over the prepared alphabet.
They allow duplicate rows, regardless of whether a different collection would
have been generated by the source's editorial process.

## Reproduce

Use [Brown, Books and WikiText](../../corpus/README.md) and the
[prepared English Tatoeba snapshot](../../corpus/tatoeba.md). Use
[the occurrence indexes](../../completion/index.py) for all four. The larger
[PG-19 run](pg19/README.md#reproduce) has its own driver and verifier. From the
repository root, with Python 3.12 or later and a C++20 compiler, run

```sh
python3 -m unittest ai.training.allpairs.recover.test_recover ai.training.allpairs.recover.test_finish ai.training.allpairs.recover.check.test_replay
python3 -m ai.training.allpairs.recover.run
python3 -m ai.training.allpairs.trades.verify brown books wiki tatoeba
python3 -m ai.training.allpairs.recover.four
python3 -m ai.training.allpairs.recover.residual
python3 -m ai.training.allpairs.recover.check.verify
python3 -m ai.training.allpairs.recover.solutions | diff - ai/training/allpairs/recover/solutions.txt
```

[Run](run.py) re-encodes each prepared training row to check the integer table.
The saved SHA-256 files bind both inputs. With already prepared tables, the
first C++ pass took 0.01, 0.02, 3.91 and 5.87 seconds respectively on this
machine, peaking at 888,012 KiB for WikiText. The five follow-ups including
count-only solving of the final remainders took 62 seconds, excluding the extra
enumeration of all solutions and independent audit. These costs describe finding
and checking the certificates.
