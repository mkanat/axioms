# Can we write an order never seen in training?

Five training articles, including
[Marusan Shōten](https://en.wikipedia.org/?curid=41525738), contained
`kaiju ( monster )`. None contained the opposite order, even ignoring case. The
writer saw **`monster (`** and supplied **`kaiju )`**. The two words have no
letters in common.

That was exactly what the author wrote in
[The Whale God](https://en.wikipedia.org/w/index.php?oldid=1353242916). There
were 21 uses of this opening in our additional articles, with 21 different next
pairs. The writer gave the same answer every time.

This is the main result in miniature. **Reversal can supply a new arrangement,
but the mark alone gives a poor indication of when to use it.** The main writer
supplied **358 exact whole replies in 773,366 attempts** (0.046%). Using the
most frequent next two positions from training was far better for general
completion.

## Which positions to exchange

The [previous study](../README.md) found that words occupying both roles of
`X ( Y )` often shared a reference. Can we infer another placement from just one
observed order? The [initials study](../../initials/realign/transfer/README.md)
answered this for abbreviations. Here we prohibit shared words, shared
three-letter runs, initials and spellings shorter than four letters. The main
comparison also limits each word to lowercase or title case.

For every `X (`, take the longest X in our inventory. Ask which Y most often
preceded `( X )` on distinct training pages. Require a unique winner. Write Y
and the closing mark, without reading any later position. Require that the whole
`X ( Y )` was absent from the 3.56 billion training tokens, including case
variants and matches at the end of longer names.

We [fixed the plan and forecasts](before.sha256) after the earlier results, then
checked additional [English Wikipedia articles](../../corpus/links/README.md) by
Wikipedia contributors. The 2026 files marked train supplied **only evaluation**
here. We took the 877,395 articles with paragraphs and page IDs absent from all
retained 2023 splits, 451,550,913 tokens. Other studies in the repository use
that text. Articles can be related or reuse passages. We removed complete
repeated paragraphs ignoring case, including matches to 2023 training or earlier
evaluation paragraphs. The writer and scorer used no editorial links.

Of 3,173,093 remaining opening marks, 2,245,643 followed an inventory spelling.
A unique reverse proposal existed at 1,113,016. Of 8,310 whole successes there,
7,945 already appeared in training when case was ignored. The main rule above
excludes all such proposals, as well as words with internal capitals.

## The successes and the cost

Literal writes the most frequent pair after the same `X (`, counting distinct
training pages. A missing answer earns no credit. Whole replies require one
through three words plus the closing mark. The rows overlap.

| Openings                              | Attempts | Whole reply right | Next two right | Literal next two right |
| ------------------------------------- | -------: | ----------------: | -------------: | ---------------------: |
| Main comparison                       |  773,366 |               358 |            392 |                 74,077 |
| First use of each X                   |   53,764 |               100 |            106 |                  4,462 |
| Y absent earlier in paragraph         |  755,653 |               331 |            363 |                 71,034 |
| No two-letter run shared              |  579,854 |               242 |            264 |                 47,788 |
| No letter shared                      |   49,189 |                19 |             21 |                  2,599 |
| Y has two or three words              |  168,115 |                30 |             64 |                 18,118 |
| Reverse had more support than Literal |   91,014 |               127 |            133 |                  2,580 |
| No `X (` anywhere in training         |      231 |                 3 |              3 |                      0 |

The 358 successes involved 263 different X spellings and 346 different pages.
`councilman` and `councilor` followed by `( regidor )` supplied 55 successes
between them. In only 42,285 of the 773,366 cases did the author actually write
a word or Collection meeting the main spelling rules followed by the closer,
even allowing previously seen orders.

The [matched comparison](plan.md) exchanges replies between two proposals with
similar spelling shapes, exposures and support. On 596,756 such attempts the
writer gave 331 whole replies correctly. The exchange gave zero. A particular
word and its partner matter even if the attempt usually fails.

An example involving a Collection used
[`Eastern Roman Empire ( Byzantium )`](https://en.wikipedia.org/?curid=4831143)
on eight training pages to write `Eastern Roman Empire )` after `Byzantium (` in
[Goths](https://en.wikipedia.org/w/index.php?oldid=1353103921). A shared
reference is optional. From
[`percussion ( Eric Darken )`](https://en.wikipedia.org/?curid=13597537) we got
`Eric Darken ( percussion )` in
[A Place in This World](https://en.wikipedia.org/w/index.php?oldid=1343172641).
A player and their part can exchange the two positions too.

For the 242 openings where Literal lacked an answer, reversal supplied four
correct pairs. In one case
[`irrorated ( sprinkled )`](https://en.wikipedia.org/?curid=4558628) on 414
pages gave `sprinkled ( irrorated )` in
[Autosticha binaria](https://en.wikipedia.org/w/index.php?oldid=1343692292). We
chose these examples after scoring. For all 270 distinct successful exchanges
absent after folding case, the [checks](check.py) found the opposite order in a
training article and the new order in the additional text. They confirmed the
new order was absent from all four independently prepared training indices.
Seven fell outside the main capitalization rule.

The [table of all 263 successful prefixes](replies.tsv) lists the attempts and
successes for each spelling in the main comparison with at least one exact whole
reply. `first_correct` is 1 when the first attempt succeeded. The
[report](report.py) was added after scoring. The table credits one supporting
training article and the first successful additional revision for each entry.
Adapted from the [2023 archive](../../corpus/articles/README.md) and
[2026 paragraphs](../../corpus/links/README.md) by English Wikipedia
contributors. Adapted 2026 text remains under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Replay

Use the [main training tables](../reproduce.md) and the 2026 paragraphs. This
follow-up also needs the four
[2023 training indices](../../corpus/articles/README.md) and the
[2026 position index](../../corpus/links/index/README.md). On Linux, from the
repository root, after preparing those inputs, run the following.

```sh
prefix=ai.training.alternates.reversal
folder=ai/training/alternates/reversal
python3 -m unittest "$prefix.test_reversal"
sha256sum -c "$folder/before.sha256"
(
    set -e
    python3 -m "$prefix.prepare"
    python3 -m "$prefix.choices"
    python3 -m "$prefix.overlap"
    sha256sum -c --quiet "$folder/inputs.sha256"
    python3 -m "$prefix.collect"
    python3 -m "$prefix.evaluate"
    python3 -m "$prefix.check"
) > tmp/symbols/alternates/reversal.log
cmp tmp/symbols/alternates/reversal.log "$folder/results.txt"
python3 -m "$prefix.report" > tmp/symbols/alternates/replies.tsv
cmp tmp/symbols/alternates/replies.tsv "$folder/replies.tsv"
```

The [manifest](before.sha256) records the [plan](plan.md), programs and
[training checksums](inputs.sha256) frozen before opening the additional
articles. In the [full counts](results.txt) each `uses` row includes all
attempts within that group. Each `first` row uses only the first opening of each
spelling. `direct` counts Literal answers. `pair_direct` and `pair` count exact
next pairs by Literal and reversal. `full` requires the entire name and closer.
`swap` and `full_swap` are attempts and whole successes by exchanging partners.
`possible` counts ordinary spellings that could fit the observed reply without
considering prior evidence. `most` is the largest whole success count for one
query spelling.

The generated `hits` file gives the input and reply numbers, counts of support
and previous openings, held-out paragraph, page ID and mark position, then the
two spellings and applicable groups. The `witnesses` file gives a supporting
training page and paragraph per successful new pair. Both files are in
`tmp/symbols/alternates/reversal/`. Paragraph and token numbers start at zero.
