# Two answers can each be stable

The [initials experiment](README.md) found 344,107 training occurrences where at
least two different sets of words supplied the same short spelling. We kept the
unique rows as observations, assigned the ambiguous rows from other articles,
and repeated the alignment. The review below asks whether agreement after that
step supplies evidence about which reading is correct.

## A recurring disagreement

Consider the name in [article 3463](https://en.wikipedia.org/?curid=3463), test
paragraph 881, opening at column 215.

```text
the International Criminal Tribunal for the former Yugoslavia ( ICTY )
```

In the ordered set of source words relative to `(`, either −3 or −5 can supply
the T. Writing a 1 for each contributor gives

| Words supplying ICTY                          | Signed positions | Bits      |
| --------------------------------------------- | ---------------- | --------- |
| International, Criminal, the, Yugoslavia      | −7, −6, −3, −1   | `1100101` |
| International, Criminal, Tribunal, Yugoslavia | −7, −6, −5, −1   | `1110001` |

Both [masked readings](readers.md) chose Tribunal. The corresponding
[training example](https://en.wikipedia.org/?curid=5574) is in paragraph 235068,
column 48. When the source tables were first built from unique assignments, the
two halves disagreed. A had 14 witnesses for the second choice in the full eight
positions. B had no permitted witness until only the last two signs remained.
Its three votes for each answer tied, so the nearer `the` won. In A, `former`
carried the omission mark. In B it kept the ordinary lowercase sign. This is one
recurrent context for this abbreviation.

## Synchronous updates

Let A stand for the ambiguous assignments in training article groups 0 and 1,
and B for those in groups 2 and 3. A reads B's columns and B reads A's. The
unique observations and marks on each side stay fixed. Rebuild the tables from
these observations and the last complete assignment only. The first pass uses
just the unique observations. The first change count compares to nearest.

| Pass | Changed from previous | Different from nearest |
| ---: | --------------------: | ---------------------: |
|    1 |                32,417 |                 32,417 |
|    2 |                 2,281 |                 32,370 |
|    3 |                 1,638 |                 32,380 |
|    4 |                 1,569 |                 32,380 |
|    5 |                 1,561 |                 32,379 |
|    6 |                 1,561 |                 32,379 |
|    7 |                 1,560 |                 32,378 |
|    8 |                 1,560 |                 32,379 |

[Pass 8 repeats pass 6 exactly](results/learn.txt), including the choice on
every individual row. With deterministic updates, the process now has period
two. Among 1,560 changing rows, 355 changed the start, and 1,205 moved words
inside a fixed interval. They spanned 1,470 pages and 315 short spellings. ICTY
alone accounted for 334 rows. A total of 3,520 individual words entered or left
the contributing positions.

## Updating one side at a time

The [follow-up](diagnostics.md) examined the two simultaneous response
functions.

```text
A_next = f(B)
B_next = g(A)
```

Since pass 8 leads to pass 7 again, A7 is the response to B8. Also, B8 is the
response to A7. This makes **A7 with B8 a fixed point**. So is **A8 with B7**.
Updating A first and immediately using it for B gives A1 with B2, then A3 with
B4, ultimately A7 with B8. Starting with B instead gives the other fixed point.
This reasoning depends on holding each side's observed columns and marks fixed
between updates.

The [replay](cycle.py) verifies the two steps in the cycle and both fixed points
on every row. For the ICTY context, these are the counts each side offers to the
opposite reader. Each pair counts `the` then `Tribunal` in that order.

| Source tables | A votes | B votes | Next decision                     |
| ------------- | ------- | ------- | --------------------------------- |
| Unique only   | 0, 14   | 3, 3    | A takes `the`, B takes `Tribunal` |
| Pass 7        | 171, 15 | 0, 144  | The two sides switch              |
| Pass 8        | 0, 186  | 144, 0  | The two sides switch back         |
| A7 with B8    | 171, 15 | 144, 0  | Both keep `the`                   |
| A8 with B7    | 0, 186  | 0, 144  | Both keep `Tribunal`              |

Hundreds of votes can therefore sustain the less plausible reading. Many are
occurrences of the same name that were assigned a position by the earlier round.
A count built this way is sensitive to which reading was supplied first.

## Consequences for other articles

Pooling these assignments in the original evaluation columns changed only 14 of
3,659 test alignments between the two fixed points. Four starts changed, none on
the 1,231 independent Reverse checks. On the 2,375 definite letter readings the
fixed points recovered 2,350 and 2,351, differing at five places. The known-form
writer proposed different spellings 41 times, with one gain and four losses for
A7 with B8 compared with A8 with B7. The checked pair writer returned the same
text on every opening. See the [position trace](results/cycle.txt) and
[writing checks](results/diagnose.txt).

The [paper](../../../symbols.md) proposes that Mobility can help discover
Meaning, which may in turn refine Mobility. Here an inferred name can change the
next table, yet the process alone cannot identify which of two stable readings
is right. Independent observations of the name and of the words that supply its
letters serve different purposes.
