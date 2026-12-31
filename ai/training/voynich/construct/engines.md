# Which training systems did the work?

[Overview](README.md) · [Construction](writing.md) · [Order](order.md) ·
[Word divisions](spaces.md) · [Run the comparisons](reproduce.md)

The repository has a number of different implementations of the operations in
[Similarity from Symbols](../../../symbols.md). We gave them text from the
Voynich transcription. The algorithms below are the same ones that ran on
English. We replaced the corpus, supplied the questions and tabulated the
results in [existing.py](existing.py), [existing_order.py](existing_order.py),
[anagrams.py](anagrams.py), [requests.py](requests.py) and [units.py](units.py).
We kept each engine's restrictions, including alphabetic targets where required.
The order and space reports identify the experiments which add new ways of
presenting or comparing positions.

The figures below pool the five main folds. A tied first place earns its share
of one. An unanswered question earns zero.

## Recovering a Mass from its parts

Give [letters.join](../../letters/join.py) an unordered inventory of letters,
including repeats. Exclude any case in which even a different spelling of the
same bag was in training. The solver grows an observed Collection from each end
of the word. It maximizes total extension, allowing consistent overlap, then
compares the support for the two Collections. It can solve words longer than
seven letters without listing every order.

| Supplied bags                                                | Cases | Recorded order among winners | Sole correct | First-place credit | Uniform order |
| ------------------------------------------------------------ | ----: | ---------------------------: | -----------: | -----------------: | ------------: |
| New alphabetic spelling                                      | 3,428 |                        1,415 |        1,340 |           1,373.65 |         51.51 |
| At least four letters and absent even inside a training word | 2,859 |                          988 |          927 |             953.90 |         12.98 |
| Seven letters                                                |   810 |                          315 |          291 |             302.17 |          0.55 |
| Eight letters                                                |   641 |                          234 |          215 |             224.00 |          0.07 |
| Nine letters                                                 |   370 |                           97 |           84 |              89.53 |          0.01 |

On the 2,859 harder examples, using just the beginning earned 203.03, just the
end earned 308.35 and testing the reversed answer earned 14.00. On the joined
reading the two-ended rule uniquely recovered 1,433 of 4,176 unseen bags of all
lengths. For held-out quires M and T it recovered 184/464 and 537/1,284.
[All splits and lengths](results/existing-letters.tsv)

Change the unit, keeping the solver. Assign each distinct word an arbitrary
different alphabetic character and take the line as the spelling. This adapter
preserves only word identity and multiplicity in the question. Of 4,045
previously unseen line inventories of at least three words, the solver uniquely
recovered 29. Of the 3,902 with at least four words it uniquely recovered five.
There were 29.67 first-place credits on that latter set against 13.84 by uniform
order. [Line counts](results/existing-lines.tsv)

### Could the words give back the letters?

This time supply one letter bag in each correct slot, in sequence.
[letters.run](../../letters/run.py) uses the observed spelling alternatives and
asks whether they had the right neighbors. Unknown bags of up to seven letters
can use its original exhaustive spelling rule. Longer unseen bags receive no
proposed spelling. Nonalphabetic tokens pass through unchanged.

Of 15,917 slots with multiple training alternatives, using word frequencies
earned 12,805.92, using the separate outer contacts earned 12,888.25 and using
all contacts jointly earned 12,857.92. Within the 2,071 slots where the answer
was a less frequent alternative, the joint rule earned 278 and its
direction-reversed control 93. The joint rule lost enough common answers that it
recovered slightly fewer entire lines than the frequency rule, 890.36 against
891.97. The separate contacts earned 905.53.
[Counts and controls](results/existing-anagrams.tsv)

## Position of a missing symbol

We asked [mobility.run](../../mobility/run.py) about every interior alphabetic
word. There were 26,707 slots, including words absent from training. The matrix
for these comparisons stores separate signed columns. A candidate can satisfy
all columns using different witnesses.

| Required origins              | Nonempty intersections | Answer retained | Sole correct | Uniform credit inside intersection | Credit among words matching most columns |
| ----------------------------- | ---------------------: | --------------: | -----------: | ---------------------------------: | ---------------------------------------: |
| Immediate neighbors           |                 14,352 |           2,428 |           76 |                             305.47 |                                   371.05 |
| Same neighbors, reversed      |                 13,855 |           1,560 |           24 |                             148.22 |                                   189.68 |
| Neighbors and both ends       |                 14,074 |           2,350 |           78 |                             313.70 |                                   420.59 |
| All other words and both ends |                    448 |              33 |           12 |                              17.47 |                                   594.75 |

Change the Mass to a letter and the row to a distinct alphabetic spelling.
Restrict test rows to new spellings. All other letters and both ends retained
23,018 of 23,489 answers but gave only 35 sole correct choices. The rest of the
spelling is given here, a different question from supplying a bag.
[Column results](results/existing-mobility.tsv)

### Realign the origins

The [recursion engine](../../recursion/run.py) groups Masses agreeing in their
sets of most frequent left and right neighbors, then recomputes these groups
using previous groups as origins. The combined rule looks for a witnessed
three-word row first, then independent positions, then transferred positions.

| Regroupings | Answers reached among the same 26,707 | First-place credit |
| ----------: | ------------------------------------: | -----------------: |
|           0 |                                 2,428 |             600.77 |
|           1 |                                 2,442 |             602.27 |
|           2 |                                 2,473 |             600.94 |
|           3 |                                 2,754 |             599.94 |

The original program rounds credit to two decimals per fold. Shuffling the
second grouping within frequency bands gave 600.02 to 601.77. The extra
possibilities clearly failed to improve selection here.
[Regrouping and shuffle results](results/existing-recursive.tsv)

### Reuse a partner

The [reciprocity engine](../../reciprocity/README.md) links two Masses when both
occupy the same slot in two different narrow frames with disjoint endpoints.
Later passes can substitute a partner at one endpoint of one of the frames. This
is a hypothesis about shared Mobility.

We used those links for an additional forward test. Substitute one partner at
one position of each observed triple and count first appearances of new triples.
Check every confirmation by asking the original frame and center lookups in
reverse. Each pass uses the original rows. Later passes change the links,
without accepting generated triples as observations.

| Pass | New links | Distinct additional proposals within folds | Additional confirmations |
| ---: | --------: | -----------------------------------------: | -----------------------: |
|    1 |       593 |                                    618,158 |                      832 |
|    2 |     2,171 |                                  1,753,373 |                      799 |
|    3 |     1,402 |                                    824,610 |                      233 |
|    4 |       207 |                                    105,589 |                       16 |
|    5 |        19 |                                     11,533 |                        0 |

The five passes reach 1,880 of 26,544 new triples at the cost of 3,313,263
proposals. The existing extra overlap requirement reduces the figures to 1,439
and 1,536,308. At the scale of letters, the first pass alone reached 461 of 481
unseen triples in new alphabetic spellings and the later passes added one.
[Links by pass](results/existing-links.tsv)

## What follows a prefix?

Use [continuation.matrix](../../continuation/matrix.py) after the first five
words of each eligible line. The last Mass supplies a column of observed
followers including End. Aligning earlier origins can restrict the witnesses.
The original repeated rule broadens the most specific matching group until a
choice has two witnesses, falling back to the last Mass. Displacing the three
earliest words is a control.

| Actual continuation | Cases | Answerable | Last word | Two nearest | Repeated | Displaced |
| ------------------- | ----: | ---------: | --------: | ----------: | -------: | --------: |
| At least one word   | 3,348 |      2,897 |     59.00 |       59.00 |    56.34 |     57.75 |
| End                 |   310 |        232 |    143.31 |      141.64 |   140.64 |    141.14 |
| All                 | 3,658 |      3,129 |    202.31 |      200.64 |   196.98 |    198.89 |

Without separating End one might attribute most of the credit to choosing text.
The repeated rule earned just 1.68% on the lines that continued. Giving its
first displayed winner to the original End-distance rule and walks reproduced a
single one-word ending and no longer ending. On the joined reading, the same
walks recovered zero complete nonempty endings.

Within new alphabetic **spellings**, given the first five letters, the repeated
rule earned 1,224.37 of 3,808 nonempty next-letter questions against 1,104 from
the last letter. The two nearest letters earned 1,279.83. The original pair walk
recovered 413 entire endings, 238 of them longer than one letter.
[Prefix and walk results](results/existing-continuation.tsv)

## Writing around a requested word

For each fold, ask [construction](../../construction/README.md) for one whole
line around **every alphabetic word in training**. Supply a common period as its
required line terminator and strip it before comparison. Keep the original
length, distinctness, novelty, tie and search limits. Use row numbers to
distinguish sources. No prompt comes from the withheld text.

The two-sided pivot rule answered 5,992 of 30,117 requests and gave 5,991
different lines within folds. The interval transfer rule answered 14,339 and
gave 10,340. Neither recovered a whole line. The latter produced 16,585 novel
triples within those lines, of which 22 were found. Aligning on interior Masses
instead found 26 of 15,112. All seven variants missed every complete line. The
engine is deliberately choosing novel combinations, and the data can confirm
only previously recorded outcomes.
[Detailed results](results/existing-construction.tsv)

The other original engines, [ordering](order.md), [mass](order.md) and
[wordspaces](spaces.md), are discussed beside their adaptations.
