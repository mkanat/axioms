# How far do the shorter readings travel?

All procedures use [the same training letters](../methods.md). We compared
[a change of spelling](README.md) with writing a complete question. A correct
letter sequence includes the final mark. A complete word match also requires all
the spaces. Neither score requires capitalization or internal punctuation.

## Can we recover the expanded statement?

Take every held-out [Tatoeba link](../../corpus/tatoeba.md) connecting `A'X T .`
with `A H T .`. In the original tokenization A'X has letters on each side of a
single apostrophe. H can be any alphabetic word. The remainder T, including
internal punctuation, must agree after case folding. We never give the programs
the link, apostrophe or alternative wording. They get only the letters of the
shorter form and the final mark. We merge duplicate input spellings and accept
any of their linked versions. These 798 links give 784 different inputs in 697
test components.

| Rule                                             | Offered | Correct letters | Also all spaces |
| ------------------------------------------------ | ------: | --------------: | --------------: |
| Any raw prefix, most frequent H                  |     759 |             694 |             421 |
| First inferred unit only                         |     625 |             573 |             348 |
| First unit or first two                          |     689 |             627 |             381 |
| Also allow interior cuts, most frequent H        |     744 |             679 |             417 |
| Prefer H with the same opening A                 |     744 |             684 |             420 |
| Prefer H with a contrast at U                    |     744 |             688 |             424 |
| Prefer H before U anywhere                       |     744 |             680 |             418 |
| Prefer H after U anywhere                        |     744 |             680 |             419 |
| Prefer H between A at Start and U                |     744 |             687 |             425 |
| **Matrix** including the distinct-position check | **744** |         **692** |         **426** |
| Require H from the earlier rotations             |     744 |             685 |             422 |
| Prefer higher counts of U after A H              |     744 |             689 |             425 |
| Also check the next position                     |     744 |             691 |             426 |
| Guard                                            |     740 |             688 |             424 |
| Guard with original input divisions              |     749 |             695 |             695 |

Matrix gained 14 and lost one letter match against the most frequent choice with
identical coverage. On unambiguous linked readings of `has` it got 7 of 23, on
`had` 7 of 14. The most frequent choice missed all of those. On `is` Matrix got
249 of 278 against 250. The 631 inputs with a direct link or at least two shared
translation languages gave Matrix 574 against 561, requiring a **strong** link
to the actual output. The 534 inputs with no occurrence of the input or any of
its linked outputs anywhere in a training row, even crossing word edges, gave
479 against 468.

The apparent advantage depends on requiring the same cuts. Against the raw
prefix alone Matrix gained 14 and lost 16. After scoring we applied Matrix to
every raw prefix without checking the cuts. This got **707** correct letter
strings. On already linked pairs, recognizing more shortened forms is a great
help. The next test includes inputs where even the initial expansion itself
would be a mistake.

These links furnish a check on a particular interpretation. They do not
establish a unique Meaning. A shared translation may miss a change of time or
other distinction. The very links used for scoring make two related sentences
more likely to be in the same split. Statements about the same topic can also be
linked.

## Can we write the question?

First use the [earlier statements](../writing.md) and their original readings.
Nested is the earlier unspaced writer. Each cell gives correct whole questions
as letters, followed by those that also had all the right spaces.

| Inputs                       | Agreed |    Nested | Most frequent |    Matrix |     Guard | Guard with spaces supplied |
| ---------------------------- | -----: | --------: | ------------: | --------: | --------: | -------------------------: |
| Original panel               |    228 |  146 / 74 |      163 / 87 |  164 / 88 |  164 / 88 |                  186 / 186 |
| Joined words                 |    227 |    28 / 6 |      188 / 92 |  192 / 93 |  203 / 97 |                  215 / 215 |
| Earlier division comparisons |    453 | 332 / 154 |     341 / 161 | 341 / 161 | 342 / 161 |                  390 / 390 |
| Brown                        |     87 |   48 / 10 |       48 / 11 |   48 / 11 |   48 / 11 |                    55 / 55 |
| Books                        |     99 |   61 / 26 |       61 / 26 |   61 / 26 |   61 / 26 |                    69 / 69 |

Guard gained 19 questions and lost one on the original panel. On joined words it
gained 177 and lost two. Just correcting AX cuts gained one and lost none on
each. Supplying the spaces to the old writer on joined words yielded only 37
of 227. The effect depends heavily on having the right kind of input. At the
other extreme, on Brown Guard gained one and lost one. On Books nothing changed.
Guard offered all 240 questions in each of the original and joined-word panels,
including 11 and 12 where both readers declined.

## Where the readings differ

We reserved all remaining eligible statement groups for a [new sample](plan.md)
after the earlier writing panels. We used only the unspaced input and the
proposed readings to assign groups. For the first nine rows below take each
request in its **first** applicable condition. Use all alternative and rival
selections remaining after the retention check. Mix 1,600 requests before
obtaining two answers each, using the same
[instructions](../../questions/guidelines.txt) and 40 fresh agent sessions. They
saw the original English with spaces for writing the reference. They shared a
model and may have common biases.

The two writers agreed on 1,572 changes and declined 24 together. They disagreed
four times. Guard proposed a question every time, including all 24 declines.
Each comparison uses the same agreed changes on both sides.

| Condition                         | Asked | Agreed | Comparison                   |   Letters | Also all spaces |
| --------------------------------- | ----: | -----: | ---------------------------- | --------: | --------------: |
| No known spelling                 |   320 |    300 | Nested → Guard               | 210 → 210 |         88 → 88 |
| Prefix without the required cuts  |   160 |    158 | Raw → Guard                  |   0 → 124 |          0 → 59 |
| Evidence for keeping AX           |   160 |    159 | Matrix → Guard               |   1 → 114 |          0 → 40 |
| Switch to `had`                   |   113 |    110 | Most frequent → Matrix       |    2 → 97 |          2 → 63 |
| Switch to `has`                   |   170 |    170 | Most frequent → Matrix       |   8 → 145 |          1 → 71 |
| Distinct positions reject a rival |    74 |     73 | Without → with that check    |    0 → 38 |          0 → 19 |
| End inside a unit                 |   160 |    160 | Existing edges → also inside |   0 → 152 |          0 → 83 |
| End after two units               |   123 |    123 | First unit → also second     |   13 → 76 |          2 → 37 |
| Other initial units               |   320 |    319 | Nested → Guard               |   2 → 312 |         2 → 180 |

There are important concentrations in those gains.

- Of 97 correct switches to `had`, 72 precede `better` in the statement. Of 145
  correct uses of `has`, 105 precede `been`. The new position check still got 14
  of 26 and 11 of 35 where the selected H had **no** corresponding paired
  contrast with that U. Its choices can fail in exactly the same way they
  succeed, as with [`explained` and `aflat`](README.md).
- Where Guard kept AX, 90 agreed requests began with `Tom's` and 51 with
  `Sami's`. Returning to the old writer with AX already reunited gave 118 of 159
  and 71 with all the spaces. This change to the cuts can help even **without**
  expanding the lettering.
- Of 123 agreed requests to join two units, 80 began with `She's`. Another 22
  began with `Sami` without an apostrophe. Taking the next letter into the name
  sometimes mistook the start of another word for a shorter mover.
- The raw prefix would expand many unrelated inputs. In the second row, using
  the stronger Matrix choice on those raw prefixes still lost 124 answers and
  gained none against keeping the old writer. Applying Guard without the
  boundary checks still lost 112 and gained none. These are the same
  post-scoring checks as on the linked inputs above.
- The new writing components exclude the earlier writing panels. Of these 1,600
  components, 23 also occur in the separate link evaluation. All 23 favored
  Guard over Nested. Among the remaining 1,549 agreed changes, Guard got 1,245
  to Nested's 480, including 624 to 195 with all spaces. These sums are strongly
  affected by sampling. A further check using the local reading sheets excluded
  any original or agreed answer occurring as a stretch of training letters too.
  Of 1,421 remaining, Guard got 1,134 to Nested’s 442, including 556 to 175 with
  all spaces.

### How common is the effect?

The first condition alone accounts for 105,317 of the 128,453 eligible component
representatives. Simply pooling all nine conditions overstates the gain.
Multiply each condition's counts by the number available divided by the number
sampled, then divide summed exact matches by summed agreements.

| Rule                                   | Correct letter strings | Also all spaces |
| -------------------------------------- | ---------------------: | --------------: |
| Nested                                 |                 64.47% |          27.40% |
| Only change the AX divisions           |                 64.52% |          27.54% |
| Any raw prefix                         |                 65.35% |          28.69% |
| First inferred unit only               |                 71.89% |          31.66% |
| Most frequent H, all accepted cuts     |                 72.47% |          32.08% |
| Matrix                                 |                 72.66% |          32.18% |
| Retain using AX frequency alone        |                 72.82% |          32.12% |
| Retain using U direction alone         |                 72.85% |          32.24% |
| Retain using both, reversing direction |                 72.37% |          31.95% |
| Guard                                  |                 73.11% |          32.35% |
| Guard, preserving new AX divisions     |                 73.13% |          32.47% |
| Original divisions in old writer       |                 71.64% |          71.64% |
| Guard with original divisions          |                 80.30% |          80.30% |

These estimates describe this **eligible** pool. They inherit uncertainty from
the sampled rows, sensitivity to the exact writing instructions and the writers'
common biases. The decimals let comparisons be checked against the
[full counts](scores.tsv). Small differences are hard to interpret. Most of the
improvement comes from recognizing frequent shorter forms.

[Discovery and examples](README.md) · [Controls and replay](replay.md)
