# Can the writer keep every earlier position?

At book scale, asking for more positions together usually made the **first**
prediction worse. It also made the writer much less likely to get stuck
repeating a pair of words. On the hardest check, an exact six-token continuation
never seen together in training, **none of the nine rules scored once** in 5,686
book openings. There were only 4,942 openings with six real tokens left. The
[article replication](articles/README.md) finds a first-position gain and three
exact new six-token completions for All.

[Protocol](plan.md) · [Search](write.cpp) · [Book scores](test-pg19-pairs.tsv) ·
[Trace totals](test-pg19-details.tsv) ·
[Both sides visible](../condition/README.md)

## A failure anyone can inspect

After preparing [Brown](../../completion/README.md), try the paper's subject and
verb in a new opening. Use whitespace between tokens.

```sh
python3 -m ai.training.allpairs.continuing.run brown --prompt 'The horse jumped over the' --limit 6
```

All writes **years , and was a good**. At position zero the best supported
Collection is `over the`. That makes `years` a plausible continuation for the
Collection. The horse and the jump have dropped out. The second decision can
carry `over the years` forward intact. For the third, the writer chooses the
comma at −1, `years` at −2 and `the` at −7. It continues with `and`. Even
reaching the first word again cannot recover the event. This is a hand-chosen
illustration. The CLI prints every decision by All, including the signed
positions it kept. The same command accepts `books`, `wiki` and `pg19` with
their own indexes.

## How to ask billions of questions without enumerating them

Choose an occurrence where the next word could go. Each known position at a
signed distance from it gives a column of possible occurrences. A Collection of
these columns keeps just the **intersection**. Every proposed word must occur at
the very same position as the origin of all its clues. End is an eligible
answer. The word and clues must coexist within one training row.

Try to add positions in order from nearest to farthest. Keep each if **some one
answer** still has support in at least two distinct training documents. Pick the
most frequent such answer by occurrences, breaking ties by earliest occurrence.
If no position survives, use the global mode excluding End. This order,
criterion and tie rule are experimental choices built on
[the paper](../../../symbols.md).

**All** computes exactly the first eligible subset in that order, even for the
$2^{32}$ candidate subsets of a 32-word prompt. If a column fails, every
extension including it fails too. If it succeeds, no subset that drops it can
beat this option while retaining the same earlier decisions. This proves the
greedy choice at each step. It does not maximize the number of selected
positions. [Tests](test_write.py) compare with enumerating the subsets. The
16,384 limit in [the implementation](write.cpp) only changes whether to retain
the matching positions or read them again.

**Carrying a result** is exact when it works. Move the selected positions back
by one and add the just written answer at −1. If that Collection still admits an
answer in two documents, it is the fresh winner. A better one would also include
−1. Remove that column, move the remaining columns forward by one and use the
word just written as their answer. The very same witnesses would have beaten the
previous choice. We checked this equivalence at every All transition. In the
book test, 18,487 of 25,716 transitions carried, including 13,268 with gaps in
the preceding Collection. The rest required a new choice. A successful carry can
perpetuate an error.

## What the same openings produced

Use 32 visible tokens in up to 100 eligible rows per
[screened test book](../../corpus/overlap.md) from PG-19. The index has 2.38
billion training tokens. Punctuation counts and case is folded. Each rule writes
on its own previous decisions until End or six positions. No later correct word
is supplied. The first three score columns allow a correctly timed early End.
The fourth requires six actual tokens. The last counts replies containing a
repeated consecutive pair anywhere in the generated portion.

| Rule    | First / 5,686 | Two / 5,686 | Through six / 5,686 | Six real / 4,942 | Repeated pair |
| ------- | ------------: | ----------: | ------------------: | ---------------: | ------------: |
| Literal |         1,294 |         426 |                 166 |               26 |            52 |
| Suffix  |         1,439 |         488 |                 190 |               14 |           100 |
| Three   |         1,409 |         459 |                 170 |                5 |           908 |
| All     |         1,274 |         425 |                 177 |               14 |            59 |
| Reverse |         1,123 |         296 |                 137 |                2 |            77 |
| Even    |         1,282 |         423 |                 178 |               13 |            70 |
| Odd     |         1,256 |         369 |                 152 |               13 |            74 |
| Both    |         1,435 |         476 |                 191 |               14 |           754 |
| Keep    |         1,363 |         457 |                 178 |               12 |            79 |

- **Three** can skip positions but can use only the nearest three. **All**
  reached farther on 5,039 first decisions. It changed 2,731 answers, gaining
  267 and losing 402. Ten of 59 books improved, 44 worsened and five tied.
  Removing the 37 prompts already present verbatim in training left 266 gains
  and 401 losses. On alphabetic first targets alone it gained 184 and lost 269.
  Reversing the earlier words beyond the nearest three (**Reverse**) was even
  worse. Their order supplies information.
- **Suffix** stops adding columns at the first failure. **Literal** does the
  same with one witness sufficient. Suffix recovered the most correct leading
  decisions in total, 2,042 against 1,879 for Three and 1,810 for All. Each
  reply gets credit up to its first error, including End at most once.
- **Even** and **Odd** each use the nearest three, then consider only the
  indicated earlier distances. **Both** takes their common answer or defaults to
  Three. They can share witnesses. Both changed just 322 first decisions against
  Three, gaining 79 and losing 53. Against Suffix it gained 152 and lost 156.
  **Keep** overrides Three only if its proposal has no witness under All's
  nonempty choice. This still lost 46 more than it gained.
- All's advantage of nine exact six-token completions over Three was ten gains
  and one loss. Of 4,784 times All wrote six real tokens, **4,622** strings
  already occurred intact in a training row. All 14 exact matches were among
  them. The repeated-pair check can count ordinary language too. Neither it nor
  matching a single reference measures the coherence of other completions.

The primary contrast was All against Three on the first decision. The other
comparisons explore _how_ the behavior changes. On
[development](dev-pg19-pairs.tsv), All also lost on the first position (680
against 757 on 3,178 openings). Both scored 782. We kept the nine decision rules
for test. The [frozen files](before-test.sha256) cover the protocol, writer,
scorer and tests. These are previously used corpus splits.

## Does it recur elsewhere?

First decisions with the number of distinct test documents and visible tokens
per request. We include every eligible row outside PG-19, without the PG-19
overlap screen. A large number of prompts from two books is weak evidence about
other books.

| Corpus | Documents | Width | Openings | Literal | Suffix | Three | All | Both
| Exact six by All /
eligible | | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:
| | [Brown](test-brown-pairs.tsv) | 52 | 8 | 5,082 | 839 | 908 | 950 | 917 | 945
| 0 / 3,950 | | [Books](test-books-pairs.tsv) | 2 | 8 | 4,481 | 908 | 1,021 |
1,014 | 986 | 1,015 | 0 / 3,247 | | [WikiText](test-wiki-pairs.tsv) | 59 | 32 |
1,719 | 441 | 400 | 392 | 387 | 404 | 14 / 1,683 | |
[PG-19](test-pg19-pairs.tsv) | 59 | 32 | 5,686 | 1,294 | 1,439 | 1,409 | 1,274 |
1,435 | 14 / 4,942 |

## Reproduction

Prepare the [corpora](../../corpus/README.md) and their
[position indexes](../../completion/README.md). Use Python 3.12 or later and a
C++20 compiler on a little-endian Linux host. From the repository root run

```sh
sha256sum -c ai/training/allpairs/continuing/before-test.sha256
python3 -m unittest ai.training.allpairs.continuing.test_write ai.training.allpairs.continuing.test_score
for split in dev test
do
  for corpus in brown books wiki pg19
  do
    python3 -m ai.training.allpairs.continuing.run "$corpus" --split "$split"
    python3 -m ai.training.allpairs.continuing.score "$corpus" "$split"
  done
done
```

[Run](run.py) saves the input and the blind reply with every chosen position.
[Score](score.py) checks their digests and joins the reference. The tables
`*-pairs.tsv` give paired wins and losses against the named reference, with book
or article directions in the last three columns. `new` means the full prompt was
absent as a contiguous run, `long` requires six real tokens, `earlier` means All
used a position beyond three and `unsupplied` means Suffix could use no
position. The `*-details.tsv` totals include all prompts. `copy` checks a whole
reply including End when present. `copy_six` checks six real tokens anywhere in
one row. Prompts, replies and compiled programs remain in
`tmp/symbols/allpairs/continuing`.
