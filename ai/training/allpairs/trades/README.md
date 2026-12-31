# Different answers with identical counts in real text

The only observed fill of `___ we are .` as an entire
[Tatoeba](../../corpus/tatoeba.md) training row is **here**. Change eight rows,
keeping all other 1,635,622 rows unchanged, and the only fill becomes **there**.
Every pooled count of one, two or three positions stays the same, including
signed offsets and even absolute positions.

## The eight rows

Take the following binary choices in order, counting each right-hand choice as a
flip.

| Position | First | Second |
| -------: | ----- | ------ |
|        1 | here  | there  |
|        2 | we    | you    |
|        3 | are   | go     |
|        4 | .     | !      |

Each of the eight rows with an even number of flips occurs once. Remove them and
add one copy of each odd row. Six of those eight added rows already occur
elsewhere in training. The four-position count for offsets 0, 1, 2, 3 and Masses
`here we are .` drops by one.

The example uses case-folded and tokenized contributions to Tatoeba under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/). Reading first
before second at each site, the even rows are by CK
[35562](https://tatoeba.org/en/sentences/show/35562), shekitten
[676505](https://tatoeba.org/en/sentences/show/676505), atitarev
[13174848](https://tatoeba.org/en/sentences/show/13174848), steborce
[5302355](https://tatoeba.org/en/sentences/show/5302355), Darkmaster
[738761](https://tatoeba.org/en/sentences/show/738761), kiryopi
[12995292](https://tatoeba.org/en/sentences/show/12995292), CK
[50990](https://tatoeba.org/en/sentences/show/50990) and Snout
[2074219](https://tatoeba.org/en/sentences/show/2074219).

## How many bags fit?

Use each [prepared training file](../../corpus/README.md) separately. A bag
retains whole case-folded rows, punctuation and multiplicities. It discards row
identities, document associations and order between rows. The counts pool
placements within a single row at a time. Each bound includes the original bag.

| Training bag | Counts through | Row lengths searched | Moves found | Disjoint moves used | Selected with all additions observed | At least this many bags |
| ------------ | -------------: | -------------------: | ----------: | ------------------: | -----------------------------------: | ----------------------: |
| Brown        |              2 |                  3–4 |           1 |                   1 |                                    0 |                       2 |
| Books        |              2 |                  3–8 |           1 |                   1 |                                    0 |                       2 |
| WikiText-103 |              2 |                  3–8 |           7 |                   5 |                                    1 |                      48 |
| Tatoeba      |              3 |                  4–8 |         140 |                  41 |                                    5 |      16,698,832,846,848 |
| PG-19        |              3 |                  4–7 |         113 |                  22 |                                    2 |              14,155,776 |

The PG-19 finding applies to all 37,304,246 training paragraphs. For example,
inside a fixed pair of double quotes all sixteen combinations of
`{a,five} {hundred,thousand} {dollars,pounds} {!, .}` occur. Moving in either
direction changes the frequencies of amounts and punctuation in combination. No
unseen paragraph is required.

**Why the counts agree.** With $k+1$ binary choices, every placement of at most
$k$ positions misses some choice. Toggling that choice pairs an even row with an
odd one giving precisely the same observation. This works with repeated
positions, any order of slots, and common Start and End markers. Brown groups
the entire suffix after token two as one choice, either a period or two question
marks. The length and End position depend only on that choice. The check uses
the actual ungrouped tokens. Adding back all untouched rows preserves equality.

For each selected replacement let $a$ be the smallest training multiplicity
among the rows removed and $b$ the smallest among those added. We may move any
integer number of steps from $-b$ through $a$. Disjointness on **both** sides
lets us multiply the $1+a+b$ choices. For Tatoeba this gives $3^5 2^{36}$. The
disjoint selection is greedy. The bounds give no estimate of the proportion of
everyday writing affected or which unseen sentences make sense.

## Search and verification

[Plan](plan.md) · [Search](search.py) · [Certificates](certificates.tsv) ·
[Independent check](verify.py) · [Tests](test_trades.py)

From the repository root with Python 3.12 or later, after preparing the desired
inputs, run the following. For Tatoeba use the
[December 2026 snapshot](../../corpus/tatoeba.md#reproduce).

```sh
python3 -m unittest ai.training.allpairs.trades.test_trades
python3 -m ai.training.allpairs.trades.verify tatoeba
python3 -m ai.training.allpairs.trades.verify
python3 -m ai.training.allpairs.trades.search | diff - ai/training/allpairs/trades/certificates.tsv
```

The last two commands use all five corpora. The search reports the number of
moves and the number of disjoint opposite pairs before greedy selection. Each
certificate contains the corpus, the column whose two values to swap, and the
training line numbers to change, all zero-based. The verifier constructs the
other side, checks disjointness and counts ordered placements directly for every
order through $k$, with and without boundary markers. It enumerates absolute
positions and signed offsets separately. It also counts original occurrences of
both sides, reports a histogram of how many additions were already observed, and
checks all fills of the example against the full training bag. Use `--detail` to
inspect multiplicities locally.

The search varies $k+1$ sites in a fixed frame. Every two-site flip of a
required row must also occur. Repeatedly discard rows where either site has only
one value in its two-hole frame. In the survivors, combine observed two-site
changes sharing the first site and test every even combination. It suffices to
start at the lexicographically smaller value on all but the last axis, trying
both orientations there. Count directions separately. Prefer moves with more
attested additions, breaking ties lexicographically.

As a further search for order four, we looked for disjoint opposite moves on the
same four variable columns up to translation, allowing the rest of the frames to
differ. At order four only placements using all four sites can change, and those
changes would cancel across the two frames. No such pair appeared among the
Tatoeba or PG-19 moves above, even before the disjoint selection. This also
tests single-site binary constructions on five columns in those lengths, since
fixing one column in turn to each of its values would supply such a pair. Other
constructions and lengths remain open. See the
[general bounds](../equivalence/README.md) for the distinction between retaining
counts and retaining witnesses.
