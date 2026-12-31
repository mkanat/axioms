# Which changes can we check?

Recorded before any dictionary lookup, passage draw or blind judgments for this
study. The [selection](sample.py) used the full training ledger
(`1620b5a00ce20f244d69eb1af8b7da9cbf5b934a4cbfd356c8d96d7d726e2a34`). There were
1,742,147 recurring pairs for 374,935 paragraph expressions. Of those pairs
3,589 were elected in the final round. Another 113 lost their places after
winning in the first round. Count a type once irrespective of how often it was
used. Both words in a one-word pair must have at least four letters and share no
consecutive run of three to pass the **strict** spelling test. For an expression
of several words apply the same rule after removing spaces.

| First election | Final pairs | Strict | At least four letters each with a shared triple | Short on at least one side |
| -------------- | ----------: | -----: | ----------------------------------------------: | -------------------------: |
| 1              |       3,274 |  1,010 |                                           2,119 |                        145 |
| 2 or 3         |         315 |    184 |                                             119 |                         12 |
| All            |       3,589 |  1,194 |                                           2,238 |                        157 |

The last change of origin produced only three surviving new choices, one passing
the strict screen. Even perfect evidence on that pair would provide little
information about the usual effect of a third pass.

## Width of the two expressions

Each cell gives **strict choices / all choices** at those widths. For example,
184 of the 452 changes from three words to one passed the spelling screen.

| Paragraph   | One description word | Two description words | Three description words |
| ----------- | -------------------: | --------------------: | ----------------------: |
| One word    |          312 / 1,523 |             142 / 279 |                 36 / 56 |
| Two words   |            248 / 810 |             141 / 242 |                 25 / 44 |
| Three words |            184 / 452 |              89 / 149 |                 17 / 34 |

## What reaches the matched checks?

[Selection rules](plan.md) require eligible alternatives to come from the
training ledger. The exception is the exchanged assignment. Here the choice of
groups preserves the complete inventory of words and both frequency
distributions. The crossed pairs themselves can be absent in training.

| Comparison                          | All matches | Strict | Disjoint groups | First in pass 1 | First later | Of which multiword |
| ----------------------------------- | ----------: | -----: | --------------: | --------------: | ----------: | -----------------: |
| Observed rival                      |         269 |    172 |              82 |              70 |          12 |                 31 |
| Rival matched on shared articles    |         421 |    274 |             109 |              93 |          16 |                 32 |
| Disputed by the shared-article rate |         254 |    254 |              99 |              87 |          12 |                 33 |
| Exchange of two elected targets     |          64 |     64 |              64 |              57 |           7 |                 16 |

The last three columns describe disjoint groups. The rows are different
questions and may share pairs with one another. Exclusion of repeated words
applies separately to each row. The two methods of choosing an observed rival
picked the same competitor for 126 elections before imposing disjointness.

- Only 82 of 1,194 strict choices reach the main matched reading. Of these, 51
  involve one word on each side. Most strict choices in the full inventory (882
  of 1,194) involve a multiword expression. The additional
  [random draw of types](inventory.md) addresses this difference in coverage.
- Among those 82, the rival had as many or more qualifying articles in 17 cases,
  including eight ties. Thus 65 rivals had fewer articles supporting alignment.
  Of the 82 rivals, 43 had at least as many shared pages if we ignore position.
  In 58 cases the rival expression was at least as frequent in descriptions, and
  32 groups were within a factor of two on that count. These controls leave
  important differences in opportunity.
- The exchange check can be easy. In 62 of 64 groups neither swapped edge
  recurred in the training ledger. In the other two just one swapped edge
  recurred. This asks whether the assignment matters with the exact words and
  frequencies held fixed.

## Reader assignments

All 82 observed rival groups enter the [isolated readings](rubric.md). After
excluding their words, 27 exchange groups remain for reading. Thus each reader
stream covers 136 elected and 136 alternative pairings. The inventory draw
supplies another 192 distinct pairs. Its one sampled pass 3 choice is already
included in the 64 later choices. A reader never has to assess two different
pairs involving the same word.

There are 116 [passage nominations](context.md) before checking availability in
the independent training articles. Of 96 disputed questions, seven are also
original matched questions. Another 20 original questions share no words with
those 96. Each of the 116 can receive one article. The passage draw uses the
paragraph expression alone and ignores both proposed description terms.
