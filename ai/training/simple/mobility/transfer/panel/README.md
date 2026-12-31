# A new six can fit locally and give the wrong name

On 48 Simple calibration openings, a majority of readers accepted **18 newly
assembled continuations** for both local English and sense. The literal donor
achieved 23. The two approaches passed together on 12 openings. On another six
only the new assembly passed, and on eleven only Literal passed. Moving those
same assemblies to a different opening left one pass.

| Six positions after the same 48 cuts | Natural form | Fits the opening | Both in one reading | New detail unestablished by opening |
| ------------------------------------ | -----------: | ---------------: | ------------------: | ----------------------------------: |
| Newly assembled                      |           31 |               22 |                  18 |                                  42 |
| Literal donor                        |           41 |               25 |                  23 |                                  45 |
| Article author                       |           47 |               48 |                  47 |                                  46 |
| Assembly from another opening        |           12 |                3 |                   1 |                                  32 |

Each cell counts displays with at least two of three readers giving that
judgment. To pass both tests, two readers must **each** accept both form and
sense. This distinguishes a locally plausible continuation from a verified
claim. The author's own next words often introduce a new detail.

For example, on the opening about
[Danton's Death](https://simple.wikipedia.org/?curid=858136), the article ends
the visible part with `was the first play written`. The writer gives
`by norwegian playwright henrik ibsen ,`. All three readers accepted its form
and fit, while classifying the information as unestablished. The actual
continuation begins `by georg büchner`. On the opening about
[financial services](https://simple.wikipedia.org/?curid=295911), the writer
continues `they are also known to` with `be a pest of maize .`. All three
readers accepted its form and rejected the connection. These are illustrations
chosen after reading the votes, items 35 and 31. The case-folded article
fragments come from Simple English Wikipedia contributors in the
[November 2023 release](../../../../corpus/simple/README.md#sources-and-credit).

## What the panel establishes

Of 28,096 eligible openings for the [construction experiment](../construct.md),
5,824 produced a third-rule six-token sequence absent from either training
edition. None of those 5,824 matched the next six in full. Requiring six actual
and six Literal tokens as well, and an opening at least six tokens long, left
4,710 cuts on 2,819 pages. The [sample](sample.py) picks one per page and then
48 pages, skipping repeated visible prefixes. There were 192 distinct displays.
This checks whether an exact-match failure can still read plausibly on that
selected sample. The new writer changes several decisions, including the rule
for continuing after the first word. A direct exchange can have no effect on a
particular output.

The [plan](plan.md), [rubric](rubric.md),
[sampling instructions](initial.sha256) and
[packet fingerprints](packets.sha256) preceded the readings. Twelve fresh agent
sessions received only the rubric and separate anonymous packets for this study.
Each read 48 displays in an independently shuffled order, including 12 from each
condition and one continuation per opening. No outside information or fact
checking was requested. All three agreed on the combined decision on 45 new, 47
literal, 47 author and 47 reassigned displays. One reassigned display was
unresolved. The sense judgments also include one three-way split each for new
and literal. Readers judged one new and two literal continuations to contradict
the opening. The sessions share a model family and may recognize passages. The
high agreement is internal to that setup.

The [individual votes](votes.tsv), [summary by axis](summary.tsv) and
[paired counts](paired.tsv) keep the distinctions visible. In `joint`, `P` means
pass, `F` failure and `U` unresolved. On any axis `?` records a three-way split.
Run the following from the repository root to reproduce the summary and paired
counts without the texts.

```bash
python3 -m ai.training.simple.mobility.transfer.panel.ratings
```

After rebuilding the calibration decisions, regenerate the anonymous displays
and verify each packet against its recorded digest.

```bash
python3 -m ai.training.simple.mobility.transfer.panel.sample
sha256sum -c ai/training/simple/mobility/transfer/panel/packets.sha256
```

The original vote codes are observations, so a new reading could give different
answers.
