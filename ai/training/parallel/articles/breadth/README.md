# How often does an earlier paragraph help?

At the tenth token of a paragraph, consulting earlier paragraphs added **112
exact continuations per 10,000 openings** over direct lookup of a whole ending,
and **122 per 10,000** over repeated direct lookup after each new token. Both
figures include every eligible opening after the overlap screen.

Most of the gain was available simply by copying. The primary procedure also
matched **63 multiword continuations on 26 pages** whose word sequences appeared
nowhere in the training paragraphs or the visible article. That amounts to
**1.12 per 10,000 openings**. All 63 came from the 2,037 openings where an
earlier paragraph repeated a symbol across the point of alignment.

## One decision per paragraph

The [main study](../PLAN.md) looks for an earlier paragraph in which a symbol
recurs. How often does this matter across the whole article? Here we cut
**every** paragraph of at least ten tokens just after token ten. This includes
first paragraphs, lists, fragments, and cuts immediately before End. Each page
supplies its own history of up to sixteen complete preceding paragraphs.

- The direct rules see only the current opening and
  [3,559,279,376 training tokens](../../../corpus/articles/README.md). `whole12`
  takes the most frequent observed ending from the longest supported suffix.
  `greedy12` chooses the most frequent next Mass and makes it the new origin for
  another alignment. Both can extend the initial three positions, up to twelve,
  with evidence in at least two training paragraphs.
  [Shorter controls](../literal/PLAN.md) limit each alignment to three
  positions. All four allow shorter fallbacks.
- The [agreement rule](../history/select.py) looks for the final three visible
  Masses at earlier cuts four through 64, including case and punctuation. It
  retains one ordered alignment per source. Each source can propose a copy and
  versions that transfer changes into recurring intervals. The rule first
  requires the longest identical suffix among the retained alignments. More
  supporting rows, more distinct original endings and a stronger single
  alignment break ties in that order.
- The primary `ordered` rule changes to this proposal if **some** earlier cut
  matches at least five Masses in order covering half or more of the longer
  opening. Otherwise the direct answer stays in place. The same decision applies
  to both direct comparisons.

We compare up to six positions, stopping at End and including it once.
Punctuation counts and case is ignored. After prediction, exclude any cut where
the target or any candidate paragraph repeats a whole training paragraph or
shares at least 32 consecutive tokens with training. Even unselected candidates
count when checking overlap. The [plan](PLAN.md) and
[code hashes](freeze.sha256) were fixed before scoring development answers or
opening test records.

A **win** means agreement matched the recorded ending and the other rule missed.
A **loss** reverses those outcomes. Divide their difference by all eligible cuts
and multiply by 10,000. Where the rule stays inactive both sides use the same
fallback. The difference there is exactly zero. We ran the direct controls only
where a switch was possible. This gives the exact change over **all cuts**. The
absolute scores on unchanged openings remain unmeasured.

| Split                 |    Cuts | End at +1 | First paragraphs | No earlier match | Ordered matches |
| --------------------- | ------: | --------: | ---------------: | ---------------: | --------------: |
| Development, all      | 612,276 |    31,256 |           60,708 |          542,201 |          48,943 |
| Development, screened | 557,343 |    24,836 |           58,412 |          505,871 |          33,288 |
| Test, all             | 614,226 |    31,456 |           60,455 |          545,075 |          48,150 |
| Test, screened        | 560,239 |    24,601 |           58,170 |          508,280 |          33,850 |

## When to use an earlier row

Among 61,990 test pages with screened cuts, `ordered` activated on 8,573 pages
and 6.04% of screened cuts. The table gives exact hits on active cases. Every
rate uses all 560,239 screened cuts. The rules overlap.

| Rule      | Active |  Exact | Wins / losses vs whole12 | Net per 10,000 | Wins / losses vs greedy12 | Net per 10,000 |
| --------- | -----: | -----: | -----------------------: | -------------: | ------------------------: | -------------: |
| `triple`  | 51,959 | 12,885 |            8,168 / 1,144 |        +125.38 |               8,762 / 966 |        +139.15 |
| `ordered` | 33,850 | 10,746 |              6,905 / 642 |        +111.79 |               7,416 / 568 |        +122.23 |
| `recurs`  |  2,037 |    365 |                 298 / 68 |          +4.11 |                  300 / 56 |          +4.36 |
| `suffix6` | 14,956 |  5,431 |              3,897 / 230 |         +65.45 |               4,130 / 197 |         +70.20 |
| `votes2`  |  8,777 |  5,452 |              3,132 / 107 |         +53.99 |               3,410 / 110 |         +58.90 |
| `longer`  | 16,344 |  5,895 |              4,430 / 163 |         +76.16 |               4,743 / 105 |         +82.79 |

Using any shared final three positions (`triple`) gave the largest total gain
among the specified rules. Requiring six shared final positions (`suffix6`),
agreement between at least two earlier rows (`votes2`), or a strictly longer
suffix than the training alignment (`longer`) all reduced reach. Requiring an
ordered match and a recurring alphabetic Mass absent from the new opening
(`recurs`) retained only 0.36% of cuts. The primary rule's development gains per
10,000 were +109.11 over `whole12` and +119.64 over `greedy12`.

## How much came from moving an interval?

Agreement matched 10,746 of the 33,850 active endings (31.75%). Compare it on
those same openings with the direct controls, the strongest single source with
transfer (`single`) or unchanged (`copy`), and a vote among rows permitting only
transfers (`transfer`) or only copies (`copies`).

| Alternative |  Exact | Different outputs | Wins / losses |    Net | Net per 10,000 |
| ----------- | -----: | ----------------: | ------------: | -----: | -------------: |
| `whole3`    |  4,271 |            29,451 |   6,956 / 481 | +6,475 |        +115.58 |
| `greedy3`   |  3,172 |            30,637 |   7,882 / 308 | +7,574 |        +135.19 |
| `whole12`   |  4,483 |            29,464 |   6,905 / 642 | +6,263 |        +111.79 |
| `greedy12`  |  3,898 |            30,054 |   7,416 / 568 | +6,848 |        +122.23 |
| `single`    | 10,624 |             1,424 |     276 / 154 |   +122 |          +2.18 |
| `transfer`  | 10,743 |                59 |         8 / 5 |     +3 |          +0.05 |
| `copy`      | 10,455 |             2,244 |     464 / 173 |   +291 |          +5.19 |
| `copies`    | 10,559 |               900 |      207 / 20 |   +187 |          +3.34 |

Copying the strongest source already supplied 5,972 extra exact endings over
`whole12`. Holding that source fixed and transferring whole intervals gained 196
and lost 27. With voting held fixed, transferring gained 207 and lost 23 against
voting over copies. These changes are small overall but concentrated where the
earlier symbol recurred. On the 2,037 `recurs` cuts, single-source transfer
matched 352 endings against 219 by copying.

Adding partial transfers and unchanged options to the transfer vote changed only
59 decisions for three extra hits. Evidence for choosing among multiple sources
was mixed. Agreement beat `single` by 122 on test and trailed it by 32 on
development.

The recorded ending was absent from **every** earlier proposal on 21,735 of the
33,850 active cuts. Of 12,115 reachable endings, 11,867 were available from some
unchanged source, leaving 248 reachable only by changing a source. Requiring a
source with the longest matching suffix eliminated 340 reachable answers. The
procedure then missed 1,029 of the 11,775 still available. These bounds use the
recorded endings only after selection.

## Which continuations benefited?

For the primary rule, the following controls count positions from +1, including
End once. The first three and first six require that many recorded positions.
Six ordinary tokens exclude End and still count punctuation. The alphabetic and
length restrictions use the full comparison through six positions or End.

| Comparison                    |    Cuts | Active |  Exact | whole12 | greedy12 | Net vs whole12 per 10,000 | Net vs greedy12 per 10,000 |
| ----------------------------- | ------: | -----: | -----: | ------: | -------: | ------------------------: | -------------------------: |
| First position                | 560,239 | 33,850 | 23,256 |  13,397 |   14,446 |                   +175.98 |                    +157.25 |
| First three positions         | 513,305 | 27,243 |  8,926 |   2,339 |    2,587 |                   +128.33 |                    +123.49 |
| Six positions                 | 458,224 | 20,194 |  3,370 |     554 |      537 |                    +61.45 |                     +61.83 |
| Six ordinary tokens           | 443,233 | 18,485 |  2,876 |     492 |      473 |                    +53.79 |                     +54.22 |
| Two or more alphabetic tokens | 468,516 | 17,778 |  3,626 |     759 |      700 |                    +61.19 |                     +62.45 |
| Through six or End            | 560,239 | 33,850 | 10,746 |   4,483 |    3,898 |                   +111.79 |                    +122.23 |
| Unseen word sequences         | 560,239 |  6,159 |     63 |       0 |        0 |                     +1.12 |                      +1.12 |
| Before screening              | 614,226 | 48,150 | 17,094 |  10,312 |    9,507 |                   +110.42 |                    +123.52 |
| All rows at least 32 tokens   | 299,072 |  5,941 |    789 |     140 |      134 |                    +21.70 |                     +21.90 |
| Mostly alphabetic opening     | 294,890 |  4,683 |  1,201 |     341 |      288 |                    +29.16 |                     +30.96 |

Of the 6,263 extra exact endings over `whole12`, 3,879 included End and 2,384
contained six actual tokens. The smaller gain on longer paragraphs matters
because a short paragraph embedded inside a longer training row can pass the
overlap screen. The length check requires at least 32 tokens in the target and
every candidate. The mostly alphabetic check requires at least seven alphabetic
tokens in the opening including five lowercase ones. Shorter shared passages and
repeated formats can survive either check.

For the **unseen** row, keep the alphabetic tokens of the author's recorded
continuation, folding case and requiring at least two words. Look for the entire
word run after the same filtering in each training paragraph, every earlier
paragraph on the page and the current opening. The 6,159 active cases with an
unseen run yielded 63 exact hits, including punctuation. The rate gives their
contribution per 10,000 screened cuts. The search skips openings without an
earlier three-position match, where all rules leave the answer unchanged.

These 63 hits also occurred with the strict recurrence rule, on only 771 active
unseen cases. The broader triple rule recovered 65 among 13,892. For the primary
rule, 84 unseen endings were reachable. Single-source transfer and the transfer
vote each found 64. The largest contributing page supplied 20 of the 63
agreement hits. When every candidate and the target had at least 32 tokens, 22
hits remained on six pages. Before that extra length restriction, the
corresponding development count was 39 hits on 27 pages.

## How widely did the changes occur?

Count a page as improved only when its wins exceed its losses. Giving each page
equal weight includes pages with zero changes. The last two columns remove the
ten pages with most activations or the page with the largest positive gain,
reporting the remaining net count.

| Alternative | Pages up | Pages down | Equal page weight per 10,000 | Net without ten busiest | Net without best page |
| ----------- | -------: | ---------: | ---------------------------: | ----------------------: | --------------------: |
| `whole12`   |    2,523 |        304 |                       +39.16 |                  +5,841 |                +6,035 |
| `greedy12`  |    2,639 |        255 |                       +43.11 |                  +6,409 |                +6,639 |
| `single`    |      100 |         73 |                        +0.05 |                     +34 |                   +48 |
| `transfer`  |        7 |          5 |                        +0.04 |                      +4 |                    +1 |
| `copy`      |      186 |         88 |                        +2.42 |                    +201 |                  +217 |
| `copies`    |      102 |         18 |                        +2.46 |                    +186 |                  +167 |

Replacing either direct rule improved many more pages than it harmed. Both gains
remained positive after both deletions. The fall from +111.79 to +39.16 per
10,000 against `whole12` when giving pages equal weight shows the influence of
heavily represented pages. The seven improving pages versus five worsening pages
against the transfer vote leave little basis for a general preference between
those two rules.

## When should a symbol move?

Consider two development examples. We put the tenth visible Mass at zero. For
[Operational due diligence](https://en.wikipedia.org/?curid=21400256), two rows
end their openings in the same seven positions, culminating in
`where a company's`.

| Row     | −7           | +1 through +6                                 |
| ------- | ------------ | --------------------------------------------- |
| Earlier | intellectual | intellectual capital is analyzed and assessed |
| Current | human        | human capital is analyzed and assessed        |

Only the earlier row revealed its positive positions. The procedure used the
change observed at −7 to put **human** at +1, matching all six recorded Masses.
The six-word run was absent from all training rows and the visible article. Both
extended training rules started with **actions**. A single earlier paragraph
supplied enough evidence here.

In [Okishio’s theorem](https://en.wikipedia.org/?curid=7133142), an earlier
opening described the quantity of investment goods needed to produce one unit of
investment goods. The next described the hours of labour required for the same
output. The aligned interval changed from **investment goods** to **labour**.
Applying that change at +3 produced **unit of labour**. The author kept **unit
of investment goods**, exactly as copying predicted. An input changed while the
output stayed fixed. A repeated pair of Masses alone could not tell us which
role changed.

These examples illustrate the [paper’s](../../../../symbols.md) distinction
between Position and Mobility. Transferring an observed correspondence is a
guess about where it holds. These tests score that guess against one published
ending. They do not establish whether the system recovered Meaning.

We chose these illustrations after scoring, in development order. We used the
screened, mostly alphabetic openings and took the first unseen six-word success
and the first agreement error where copying the top source worked and the answer
contained at least four alphabetic tokens. The examples abbreviate tokenized
text by
[English Wikipedia contributors](https://huggingface.co/datasets/wikimedia/wikipedia/tree/main/20231101.en),
1 November 2023, under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The article
links identify the sources.

## Checks and scope

We [replayed](targets.py) all 614,226 cuts from the original test pages,
independently finding eligible sources, counting ordered matches and checking
recurrence. Of 69,151 raw requests with an earlier match, 49 had no training
alignment and counted as misses for the direct controls. A
[reverse lookup](../literal/audit.py) verified both whole predictions after
their chosen suffixes on all 69,102 covered requests. The
[word search](../words/README.md) checked all four training shards and verified
each positive match against the original text.

This is a comparison at one position on one snapshot of English Wikipedia. The
main article experiment uses overlapping pages and some identical cuts. Other
endings may be plausible. Exact recovery alone cannot assess them.

## Reproduce the counts

Prepare the [article data and indexes](../../../corpus/articles/README.md) and
[overlap files](../../../corpus/articles/positions.md) first. Run from the
repository root with Python 3.12 or later and a C++20 compiler. The direct
enumeration makes several sequential passes over all training positions. Use the
splits in turn to bound temporary storage.

```bash
sha256sum --check ai/training/parallel/articles/breadth/freeze.sha256
python3 -m unittest ai.training.parallel.articles.breadth.test_breadth
for split in dev test
do
    study=ai.training.parallel.articles.breadth
    python3 -m "$study".fixed --split "$split"
    python3 -m "$study".literal --split "$split"
    python3 -m "$study".literal --split "$split" --audit
    python3 -m "$study".targets --split "$split"
    python3 -m "$study".targets --split "$split" --novelty
    python3 -m "$study".outcomes --split "$split"
    python3 -m "$study".export --split "$split"
done
```

Full requests, answers and audits stay under
`tmp/symbols/parallel-articles/breadth/`. The exported counts contain no article
text. For the immediate End counts, count records from `targets.targets(split)`
with `answer == (END,)`, using the `screened` flag for the subset.

- [Test scores](test.scores.tsv) and [development scores](dev.scores.tsv) list
  counts among activated cuts, with the full denominator in `cuts`. The fields
  `available`, `longest` and `any_copy` count possible hits among all proposals,
  proposals at maximum suffix length, and unchanged endings respectively.
- [Test comparisons](test.pairs.tsv) and
  [development comparisons](dev.pairs.tsv) give paired wins, losses and net
  changes. Join each to its score row on the first four columns. `changed`
  includes differently worded answers that both missed. `minus_ten` and
  `minus_best` are remaining net counts after deleting the ten pages with the
  most activations and the page with the largest gain, respectively.

The two short horizons do not evaluate the bounds. To keep a constant column
count, the linked score tables show `NA` for these three empty trailing cells.
Compare the exported files from the repository root with the following command.

```bash
output=tmp/symbols/parallel-articles/breadth
study=ai/training/parallel/articles/breadth
for split in dev test
do
    cmp "$output/$split.pairs.tsv" "$study/$split.pairs.tsv"
    sed 's/\t\t\t$/\tNA\tNA\tNA/' "$output/$split.scores.tsv" | cmp - "$study/$split.scores.tsv"
done
```
