# Long passages shared with PG-19 training

A different Gutenberg ID can identify a chapter of a book already in training.
For example, 68,213 consecutive words of test book `pg3340`, the second book of
_The Wandering Jew_, occur inside the complete work `pg3350`. Repeated text can
make recovery of an observed Position look like evidence that Mobility transfers
to a new context.

## Which books share text?

Training passages cover **12.85% of PG-19 test words**. As a sensitivity check,
exclude a book if a single run reaches 256 words or if the union of all matches
reaches 1,000 words. This leaves 59 test books with 0.26% of their words in
detected passages. The screen uses the full training collection even when an
experiment uses only a subset. In Python,
`ai.training.corpus.overlap.excluded("test")` and `excluded("dev")` return the
flagged ID sets from the saved summary.

| PG-19 split | Books |     Covered / words | Excluded books | Remaining covered / words |
| ----------- | ----: | ------------------: | -------------: | ------------------------: |
| Development |    50 | 244,496 / 3,066,358 |             18 |         6,088 / 1,472,726 |
| Test        |   100 | 914,553 / 7,114,830 |             41 |         9,456 / 3,663,119 |

These are all the PG-19 holdouts with at least half their words covered. The
training ID is the single book covering the most positions, breaking ties by
lower ID. The last column includes **all** training books. Some matches cross
editions, volumes and collections. For instance, test book `pg6941` combines the
two training volumes `pg6939` and `pg6940`.

| Held out     | Work                                               | Training ID | Covered there | Covered overall / words |
| ------------ | -------------------------------------------------- | ----------- | ------------: | ----------------------: |
| Dev pg1022   | Walking                                            | pg42553     |        12,204 |         12,245 / 12,316 |
| Dev pg58093  | Round the Sofa, vol. 2                             | pg24879     |        23,107 |         69,007 / 73,890 |
| Test pg3129  | The Story of Pocahontas                            | pg2673      |        14,220 |         14,220 / 14,252 |
| Test pg3340  | The Wandering Jew, book 2                          | pg3350      |        68,213 |         68,213 / 68,239 |
| Test pg3890  | Memoirs of Marie Antoinette, vol. 7                | pg3891      |        27,977 |         27,978 / 28,203 |
| Test pg4128  | The Diary of Samuel Pepys, June–August 1661        | pg4200      |        18,217 |         18,251 / 18,560 |
| Test pg5396  | The Crisis                                         | pg5392      |        28,103 |        90,106 / 172,369 |
| Test pg6941  | Old Mortality                                      | pg6939      |        98,320 |       183,690 / 183,711 |
| Test pg8788  | The Vision of Hell, part 10                        | pg8784      |         3,618 |           3,618 / 3,622 |
| Test pg9315  | A Doctor of the Old School, part 1                 | pg9320      |         4,063 |           4,063 / 4,084 |
| Test pg12204 | Odd Craft, part 4                                  | pg12215     |         4,721 |           4,721 / 4,780 |
| Test pg38106 | Ingersollia                                        | pg38801     |        18,065 |         53,975 / 69,294 |
| Test pg45888 | Scott's Lady of the Lake                           | pg3011      |        22,333 |         24,073 / 45,832 |
| Test pg55871 | A History of Architecture in All Countries, vol. 1 | pg55870     |       237,045 |       237,052 / 237,136 |

**All four small Books holdouts recur in PG-19 training.** Bryant's stories
match `pg16693` at 46,606/46,689 words and _Thursday_ matches `pg1695` at
58,680/58,719. _Persuasion_ matches `pg105` at 84,143/84,162 and _Alice_ matches
`pg11` at 27,325/27,327. Keep these holdouts for experiments trained separately
on the small corpus.

## Supplementary checks

**Restrict coverage to runs of at least 31 words.** The scan is exhaustive at
this length. It still finds 885,858 test positions (12.45%) and 223,720
development positions (7.30%). Applying the same exclusion thresholds to these
longer runs flags 39 test and 17 development books. The only IDs that leave the
flagged set are `pg7987` and `pg30312` on test and `pg38214` on development.

**Check transfer from PG-19 to Brown.** Use prepared Brown sentences in each
document's original order. Locate each shared blank by counting normalized words
before it. Count the blank once if any detected passage covers that position. No
Brown document reaches either exclusion threshold.

| Brown split | Covered / words | Longest run | Blanks in passages / all |
| ----------- | --------------: | ----------: | -----------------------: |
| Development |   256 / 107,575 |          76 |                9 / 5,020 |
| Test        |   336 / 107,920 |          70 |               14 / 4,908 |

Only three Brown test documents have detected matches. They are `cd16` (199
words), `cg17` (115) and `ck11` (22).

## How to check

Run [corpus preparation](README.md) for PG-19 and the small Books collection
first. The [audit](overlap.py) checks the raw files against their manifests. The
second command regenerates the headerless [summary](overlap.tsv) with columns
`split`, `held`, `held_words`, `covered`, `longest`. The last command lists the
flagged IDs.

```sh
uv run --no-project --with duckdb==1.4.4 python -m ai.training.corpus.overlap --brown > tmp/symbols/overlap.tsv
awk -F '\t' '($1 == "dev" || $1 == "test") && $3 == "ALL" {print $1 FS $2 FS $4 FS $5 FS $6}' tmp/symbols/overlap.tsv > ai/training/corpus/overlap.tsv
awk -F '\t' '$4 >= 1000 || $5 >= 256 {print $1, $2}' ai/training/corpus/overlap.tsv
```

Case-fold each book and take runs of Unicode letters or numbers as words.
Punctuation and whitespace separate words. Cross paragraph boundaries but stop
at book boundaries. Use all 50 validation and 100 test books plus the four NLTK
holdouts before row removal, omitting their NLTK title lines. Check against all
28,602 PG-19 training books. The two training files omitted during corpus
preparation, `pg57993` and `pg58115`, have identical word sequences to retained
`pg57983` and `pg38200`, respectively.

Index every 16-word start in each held-out book. At training starts 0, 16, 32
and so on, check all index hits by exact comparison of the words. Extend matches
in both directions until a mismatch or book edge. Every matching run of **31
words or more** contains a full aligned block because at most 15 words precede
the next aligned start. Shorter runs of 16–30 words may also register. Coverage
is the union of matched positions in the held-out book, counting a passage once
even if many training books contain it.

The full TSV reports every matching book pair, the longest match and its
zero-based starts, and each side's coverage. Rows with `train = ALL` summarize
each held-out document across training, including documents with no hits. Use
`covered31` in place of `covered` for the first supplementary check. The
optional `--brown` adds the Brown rows with `blanks` and `matched_blanks`. The
broad filter also catches quotations, publisher lists and archive notices. For
example, the long passage in `pg2383` and `pg1927` is a Project Gutenberg
notice. Unflagged books can still share shorter passages, adapted text or
differently transcribed editions.
