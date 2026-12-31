# Four positions determine the PG-19 training paragraphs

**Four is the exact minimum** for this collection of 37,304,246 paragraphs from
28,600 books, whether positions are relative to a chosen Mass or indexed from
the beginning. A paragraph is one row. We recover the sequence of case-folded
Masses in each row, counting repeated rows separately. We lose which book a row
came from and the order of rows in that book.

The observation at order four counts **all** placements of up to four Masses
together within a paragraph, including their spacings. The positions need not be
consecutive. The [definitions and argument](../README.md) apply to arbitrary
bags of nonempty rows with these counts. They use neither the length of each
original row nor the number of different rows as an extra observation.

[Scale-up plan](../scale.md) · [Results on five training sets](../README.md)

## Why four?

**Three leave alternatives.** The
[verified replacements](../../trades/README.md) give at least **14,155,776**
distinct bags with the same one-, two- and three-position counts, both relative
and absolute. The changed rows can be a tiny fraction of the bag. The result
concerns exact recovery.

**Four force all the rows.** Once a placement distinguishes a single row type,
use a spare position to read every other Mass relative to it. Subtract all the
copies from the counts and repeat. The search for convenient placements used the
source text. A different bag giving the same counts would have to give the same
answers to each of the questions in the same order. This is a certificate of
uniqueness. Constructing complete four-position tables or finding the questions
from counts alone could be far more expensive.

| What we used                                                       | Rows still unresolved | Distinct rows left |
| ------------------------------------------------------------------ | --------------------: | -----------------: |
| [Prepared input](pg19.sha256), 2,379,580,332 tokens                |            37,304,246 |         33,673,938 |
| Two positions, one Mass occurring once                             |            35,501,880 |         31,871,572 |
| Three positions, one distinguishing column from the start          |            23,606,263 |         20,398,758 |
| Four positions, up to two such columns                             |             1,290,881 |            154,230 |
| Still four, allowing up to three positions relative to one of them |               231,896 |              3,337 |
| Still four, solving from the remaining counts alone                |                     0 |                  0 |

The [first search](pg19.tsv) would need six positions to finish by itself. An
additional search at the **same order** provided most of the difference. The
first search needs to reserve one slot to derive absolute coordinates from
relative counts and one to read a Mass. A three-Mass relative pattern already
includes its origin. This leaves the fourth slot free to inspect other
positions.

## Checks

1. [Re-encode](../run.py) every paragraph and compare with the index including
   all boundaries. Generate a [record](proof.cpp) per distinct row, listing a
   row address, length, multiplicity and the identifying positions or Mass.
2. [Check the records](verify.cpp) by sorting both bags and comparing each token
   of each copy. Work backwards through the records, including all outstanding
   rows. Verify that each single Mass or absolute column is unique when used.
   For two-column requests check every later type sharing the less common of the
   two specified values at its column. The [independent check](verified.tsv)
   inspected 1,277,927,665 such competitors. Compare its unresolved rows byte
   for byte with the first search.
3. Renumber the 5,446 remaining Masses bijectively, expanding repetitions.
   [Interleave](keys.tsv) searches for distinguishing absolute and relative
   placements. [Replay](replay.tsv) independently checked another 40,480
   absolute and 110,413 relative steps, removing 1,058,985 rows.
4. Keep only joint counts for the remaining rows. Enumerate every row consistent
   with the nonzero counts. [Four rounds](joint.tsv) reduced 3,371 candidate
   types to their exact multiplicities, including 34 forced absent. Check that
   the solution equals the leftover bag.

These steps recover the supplied written forms and placements. A change in the
Meaning assigned to two occurrences could leave all these counts unchanged.

## Reproduce

Prepare [PG-19](../../../corpus/README.md) and its
[occurrence index](../../../completion/index.py). From the repository root run

```sh
python3 -m unittest ai.training.allpairs.recover.pg19.test_proof
python3 -m ai.training.allpairs.trades.verify pg19
python3 -m ai.training.allpairs.recover.pg19.run
```

The [driver](run.py) also accepts `--step base`, `--step prove`, `--step verify`
and `--step resolve`, in that order. It compares the summaries with the saved
files. The raw record file occupies about 808 MB in
`tmp/symbols/allpairs/recover/`. Use a little-endian host with a C++20 compiler
and Python 3.12 or later. After re-encoding, the initial search took 428 s with
peak resident memory 25,792,624 KiB. Generating the records took 445 s.
Verification took 99 s and the final search, replay and solution took about 10 s
on this machine.
