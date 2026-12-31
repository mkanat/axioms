# Did the continuation address this particular question?

[Study](README.md) · [Plan](plan.md) · [Reading instructions](rubric.md) ·
[Two grades per display](results/test/readings.tsv)

We asked separate agent sessions to judge **only the next words**, given the
question and any visible opening. They saw the actual transcript as one unmarked
alternative. Each saw at most one continuation of any question. Identical
continuations of the same prompt got a single pair of readings and count for
every procedure that produced them. All grades were recorded after the writer
had finished. They never influence writing.

## What was read

Use only prompts where the writer could choose an unseen later word Y. Exclude
repeated questions, including those sharing a run of 32 positions with old
speech. Take one prompt per debate section in a fixed hash order, first 96 after
eight positions of the reply, then 96 with just the question. This **main**
sample is conditional on obtaining a choice. Only 6.1% of available
eight-position prompts have one.

In a separate **challenge** sample, also require that Checked actually joined
two sources, that its passage through Y is absent from older speech and that x
and Y differ by more than two edits, differ in their first four characters and
both fall outside the surname screen. We could take 59 more debates at eight
positions and 64 with just the question. This deliberately favors finding new
combinations. It cannot give the rate of such constructions in ordinary use.

In total, the 315 prompts in distinct debates yielded 2,671 distinct displays.
Two fresh sessions per packet of up to 64 displays gave 5,342 judgments across
98 sessions. The readers shared an underlying model, so agreement can reflect
shared errors. They judged apparent coherence and relevance, without fact
checking, guessing the author or seeing the rest of the debate.

[Agreement](results/test/agreement.tsv) was 2,517 of 2,671 on exact grade and
2,600 on whether the continuation added relevant detail. Of 493 displays where
at least one reader credited that detail, both did on 422. Of 43 where either
credited a direct answer, both did on 34. We use the **lower grade** throughout.

## Main comparison

Each column counts prompts where **both** readers reached the stated level or
higher. Fit includes a plausible generic continuation (level 2). Specific
requires engaging a detail of this question (3). Added requires a new relevant
circumstance (4). Answer requires the new words to answer at least one request
with such information (5). Only up to 16 new positions are visible.

| [Procedure](results/test/grades.tsv) | Fit k = 0 | Specific k = 0 | Added k = 0 | Answer k = 0 | Fit k = 8 | Specific k = 8 | Added k = 8 | Answer k = 8 |
| ------------------------------------ | --------: | -------------: | ----------: | -----------: | --------: | -------------: | ----------: | -----------: |
| Prompts                              |        96 |             96 |          96 |           96 |        96 |             96 |          96 |           96 |
| Ordinary Full                        |        91 |              1 |           0 |            0 |        49 |             10 |           3 |            0 |
| Forced                               |         4 |              2 |           0 |            0 |        16 |             14 |           5 |            1 |
| Narrow                               |        31 |             26 |          14 |            0 |        25 |             21 |          14 |            1 |
| Wide                                 |        36 |             32 |          13 |            0 |        28 |             24 |          18 |            1 |
| Splice                               |        32 |             25 |          18 |            1 |        19 |             14 |          10 |            0 |
| Checked                              |        38 |             32 |          16 |            0 |        23 |             18 |          13 |            0 |
| Literal                              |        38 |             38 |          18 |            0 |        27 |             21 |          10 |            1 |
| Displaced                            |        51 |              6 |           2 |            0 |        39 |             13 |           6 |            0 |
| Old                                  |        50 |             45 |          37 |            0 |        23 |             19 |          17 |            0 |
| Recorded                             |        94 |             58 |          26 |            4 |        94 |             77 |          51 |            9 |

**Placing the intervening words matters.** On the same prompts with the same
selected Y and d, Wide gains plausible fit over Forced in 35 cases and loses it
in three at k = 0. At k = 8 it gains in 21 and loses in nine. Forced stops
before reaching Y on three of these 96 prompts. With just the question, Wide
improves on Ordinary for added detail 13 times without a loss, but loses
plausible fit 55 times without a gain.
[Paired counts](results/test/contrasts.tsv)

**The original question helps with detail.** Wide beats Displaced on added
detail by 13 to two on disagreements at k = 0 and by 13 to one at k = 8.
Displaced runs Wide on a different question and can fall back to Ordinary using
that question if no goal qualifies. Generic fit is easier for Displaced than for
Wide on both sets. Literal instead uses an exact word of the original question
as its own goal, falling back if necessary. It gets more specific continuations
than Wide on the first set. Neither inventing a different word nor combining
donors proves necessary for a topical phrase.

**Relevant detail can be retrieved intact.** Old copies the first earlier
passage with the selected placement. With just the question it even gets more
detail credits than the actual opening. It gets no direct answers in either main
set. A routine human opening can postpone the substance beyond the displayed
words. A fluent but obsolete statement can look responsive.

**Checking the join doesn't reliably improve the answer.** Checked gains added
detail against Splice in 10 cases and loses in 12 at k = 0. At k = 8 the count
is six to three. These results include the specified fallbacks. Of Checked's 16
and 13 added details, 11 and one respectively actually used a join. The same
counts had a new passage through Y.

### Challenge comparison

| Method        | Fit / 64 at k = 0 | Added / 64 | Answer / 64 | Fit / 59 at k = 8 | Added / 59 | Answer / 59 |
| ------------- | ----------------: | ---------: | ----------: | ----------------: | ---------: | ----------: |
| Ordinary Full |                57 |          0 |           0 |                24 |          0 |           0 |
| Forced        |                 2 |          1 |           0 |                 7 |          2 |           0 |
| Narrow        |                23 |         13 |           0 |                20 |         13 |           1 |
| Wide          |                23 |          8 |           0 |                20 |          6 |           0 |
| Splice        |                21 |         13 |           0 |                16 |          4 |           0 |
| Checked       |                31 |         15 |           0 |                14 |          7 |           0 |
| Literal       |                24 |         10 |           1 |                17 |          7 |           0 |
| Displaced     |                41 |          0 |           0 |                25 |          1 |           0 |
| Old           |                30 |         24 |           0 |                22 |         12 |           1 |
| Recorded      |                64 |         29 |           9 |                59 |         24 |           5 |

There are credible details even among actual joins with distant x and Y. The
grades also conceal changes in what a speaker would be discussing.

## Inspecting the new combinations

These are selected generated passages. They are hypothetical continuations, with
no attribution of their assertions to the actual speakers.

**A change of subject inside a fluent sentence.** The
[renewables example](README.md#writing-towards-y) uses display `5985012a7de6`.
The 2022 request concerns a subsidy. The left donor's earlier question asks
about a wind turbine and fracking. The right donor's question asks about British
manufacturing. The writer aligns on `wind` and joins at `that`. The whole
statement is new, but the final reference to `exactly that` originally pointed
to a different request.

| Attempt  | Opening of the generated extract                                               | Two grades |
| -------- | ------------------------------------------------------------------------------ | ---------- |
| Ordinary | i am happy to look at the specific issue that my hon . friend has raised       | 2, 2       |
| Forced   | i am happy to look at the specific wind , which is why we have committed       | 1, 1       |
| Narrow   | i am happy to say that the new wind , which is why we have committed           | 0, 0       |
| Checked  | i am happy to say that the offshore wind sector deal focuses on exactly that . | 4, 4       |

**One changed position can move an old claim.** In `86854aae45b1`, the question
concerns electrification from Birmingham to Shrewsbury. The opening is
`i am happy to meet my hon .`. Checked generates

> friend . the bimodal trains will affect service times and when the project is
> completed it

Both readers gave 4. The right donor starts the aligned part with `cardiff .`
and supplied everything after the full stop. Its question concerned
electrification in south Wales. The text through the fifth new position,
`trains`, differs from the right donor in only one position.

Across **all** active prompts, Checked actually joined 2,930 passages at k = 0
and 237 at k = 8. All 3,167 full results were absent from training, though 78
and 10 passages through Y appeared there. Of these joins 1,319 differed from the
nearer aligned donor by one position through Y. All retained at least one
sequence of eight old positions, inevitable for a full 16-position output made
of two contiguous pieces. [Donor distances](results/test/donors.tsv) ·
[Source checks](results/test/planned.tsv)

## What happened to the strongest answers?

We noticed a recurring answer while inspecting the grades and added a
[descriptive check after evaluation](reuse.py). For each procedure and prefix
length, search **all** test questions at that length for the same complete
output to a differently worded question. Also require at least eight spoken
positions and check every consecutive eight for verbatim reuse from old speech,
the current question or the supplied opening.

Of the 5,492 eligible passages at k = 0 and 890 at k = 8, count distinct texts,
prompts receiving a reply reused for another question, and prompts passing both
checks (unique to one question and no old or visible eight).

| [Procedure](results/test/reuse.tsv) | Distinct k = 0 | Reused k = 0 | Both checks k = 0 | Distinct k = 8 | Reused k = 8 | Both checks k = 8 |
| ----------------------------------- | -------------: | -----------: | ----------------: | -------------: | -----------: | ----------------: |
| Ordinary                            |            192 |        5,441 |                 0 |            536 |          611 |                30 |
| Narrow                              |            515 |        5,314 |                51 |            751 |          217 |               156 |
| Wide                                |            508 |        5,319 |                18 |            733 |          245 |                54 |
| Checked                             |            581 |        5,331 |                15 |            743 |          230 |                46 |
| Recorded                            |          5,475 |           31 |             2,530 |            890 |            0 |               674 |

Counts of reuse refer to prompts, so a repeated text contributes once per
affected prompt. The two cuts have different eligibility. Supplying an opening
often changes the output, but these rows alone cannot isolate that effect.

With just the question, **every** main-sample Checked passage credited with
added detail also appeared unchanged on other questions. Across both samples and
cuts, 27 of 315 recorded displays and seven of 2,356 distinct generated displays
received direct-answer credit from both readers. Of those 27 recorded passages,
23 avoided both kinds of reuse. None of the seven generated displays did.
Matching an earlier sequence of eight positions can reflect a stock expression
and cannot establish the source of a passage on its own.

| [Generated display](results/test/direct.tsv) | Method          | Sample, k    | Distinct questions receiving it | Contains an old eight |
| -------------------------------------------- | --------------- | ------------ | ------------------------------: | --------------------- |
| `62720376dbf0`                               | Splice          | Main, 0      |                              63 | Yes                   |
| `701e28b59400`                               | Forced          | Main, 8      |                               1 | Yes                   |
| `05031b104a5b`                               | Narrow and Wide | Main, 8      |                      1 for each | Yes                   |
| `673ee322c25c`                               | Literal         | Main, 8      |                               1 | Yes                   |
| `7932f3bd56d7`                               | Literal         | Challenge, 0 |                               4 | Yes                   |
| `c803c217f157`                               | Narrow          | Challenge, 8 |                              11 | No                    |
| `342675ce738d`                               | Old             | Challenge, 8 |                               1 | Yes                   |

For `c803c217f157` the question asks whether notice has been received of an
intention to correct the record. Following `i thank the hon . gentleman for his`
the writer gives

> point of order , and i think we have had no notice of it . i

All eleven questions share the same supplied opening. Their requests vary. The
same turn of phrase can answer one person's question while sounding like routine
procedure to others. There is no basis here for knowing whether anyone gave
notice.

Finally, both readers gave the Forced example `701e28b59400` a 5 for a
continuation recommending a debate. Its opening completes a reference to a
declaration with `register of monday`. The malformed phrase illustrates how even
concordant judgments can miss defects. These are fallible readings of text, with
no factual endorsement.

[Inspect any display by code](reproduce.md). The examples are derived from
[ParlaMint-GB 5.0 as described here](README.md#sources), tokenized, folded and
recombined. Contains Parliamentary information licensed under the
[Open Parliament Licence v3.0](https://www.parliament.uk/site-information/copyright-parliament/open-parliament-licence/).
