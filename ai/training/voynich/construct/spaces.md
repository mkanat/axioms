# Which word divisions can we recover?

[Overview](README.md) · [English comparison](size.md) · [Initial test](units.md)
· [Follow-up](unspaced.md) · [Uncertain spacing and mistakes](uncertainty.md)

**The transcription supplies two quite different kinds of help.** One can learn
which forms recur between spaces on the other folios, then remove the spaces
from the line to be read. One can also erase the spaces everywhere and ask what
units emerge. We tried both. In either case, the order of the signs and both
ends of each line are supplied. A success agrees with an EVA transcription
choice.

## Ordinary methods do better

**An ordinary sign chain recovers almost three times as many lines as our
divider.** We [planned this comparison](dividers_plan.md) before running it,
after the rest of this page was written.

- **Word probabilities** choose the most probable words, and ignore which ones
  are neighbors. A letter chain supplies the probability of an unseen word.
- **A chain with spaces** treats the space as one more sign, and puts spaces
  wherever they make the whole line most probable. It has no list of words. We
  chose how many previous signs to look at inside the training folios. That was
  always three on Voynich, and five or six on English.

| Method                              | Voynich lines of 4,130 | Voynich word F1 |   English lines | English word F1 |
| ----------------------------------- | ---------------------: | --------------: | --------------: | --------------: |
| Ours with training words alone      |                    359 |           55.3% |         882–999 |      39.2–48.6% |
| Ours with 10,000 exchange proposals |                    437 |           57.3% |       929–1,044 |      56.0–62.2% |
| Ours with 10,000 chain proposals    |                    406 |           56.6% |     1,017–1,132 |      46.3–54.7% |
| Word probabilities                  |                    874 |           70.4% |     1,189–1,321 |      50.8–58.5% |
| Chain with spaces                   |              **1,205** |       **77.3%** | **2,441–2,563** |  **89.3–90.1%** |

The chain with spaces won in all five Voynich groups. It won 1,269 to 562 on the
joined reading, 263 to 111 on quire M and 260 to 105 on T. On the 2,680 lines of
eight or more words it recovered 584 against 150. It gained 878 lines and lost
110 that our divider had right.

The weakest-boundary rule came from our
[ordering experiment](../../ordering/README.md).
[Similarity from Symbols](../../../symbols.md) does not propose it, so this
comparison does not test that paper's account of Mobility.

**Better proposals did not help our divider on Voynich.** The
[letter chain](writing.md#does-an-ordinary-letter-chain-do-as-well) finds more
real Voynich spellings than the exchange, yet its words gave fewer complete
lines, 406 against 437. On English its words helped in every sample but still
left our divider far behind. The larger limit was how we chose among the
divisions. Our divider decides by the two signs on each side of its weakest
space. It never asks how often a word occurs, or whether a space should have
gone somewhere else.

Voynich lines are still recovered about half as often as English ones, as they
were with our divider. The rest of this page is about our divider and the
ambiguity it faces. [All methods](results/dividers.tsv) ·
[Chain lengths](results/dividers-widths.tsv) · [Program](dividers.py)

## Other folios have spaces

The experiment uses all 35,069 words on the split reading. Keep each extended
EVA sign intact. Allow any division into observed words and, in separate runs,
[proposed spellings](writing.md). A proposed word supplies no new observations
of its own.

For each neighboring pair, read the last two signs of the left word and the
first two signs of the right word. Use all available signs on a shorter side.
Divide the number of times those parts met across a training space by the
smaller of their two counts in those roles. Include the two line boundaries. For
each division, sort its strengths starting with the weakest. As in the
[ordering experiment](../../ordering/README.md), prefer fewer contacts at the
weakest value, then fewer at the next weakest, and so on. This prefers the
shorter list when one sorted list begins with all of the other.

| Inventory per fold                              | Recorded division possible | Sole winner without a word count | Sole winner given the count |
| ----------------------------------------------- | -------------------------: | -------------------------------: | --------------------------: |
| Training alone                                  |                      1,197 |                              359 |                         663 |
| Add 1,000 by part frequency                     |                      1,255 |                              374 |                         686 |
| Add 1,000 by exchange and both position checks  |                      1,401 |                              386 |                         743 |
| Add 10,000 by part frequency                    |                      1,561 |                              413 |                         788 |
| Add 10,000 by exchange and both position checks |                      2,024 |                              437 |                         886 |

All columns count complete lines out of 4,130. The rightmost question gives
extra information. The middle column compares all lengths, including a single
word. For the final inventory, 3,808 lines had at least one possible division.
**The correct division never stood alone** before comparing strengths. Picking
uniformly among all possibilities would give 3.92 correct lines in expectation.
Giving the top ties equal shares gave 441.50. With the actual word count, 2,814
lines had a possible division and 156 had the correct one alone. The
corresponding credits were 332.69 and 896.83.

Requiring a two-sign witness at every internal gap reduced 437 sole wins to 417.
Requiring one also at the edges gave 415. Requiring a whole-word witness at
every internal gap gave 30. [All restrictions](results/divisions.tsv)

### Where the gains came from

Compare the final inventory with using training forms alone. There were 178 new
sole wins and 100 lost ones. Each of the five held groups gained overall, by 14,
19, 13, 18 and 14 lines in group order. The joined reading gained 235 and lost
90, giving 562 sole wins. Withholding all of quire M gave 111 against 97.
Withholding T gave 105 against 59. These are overlapping checks on the same
manuscript.

- On the main reading 335 of 1,763 lines free of the marked uncertainties were
  sole wins. Of 4,045 lines of three or more words, 401 were recovered. Of 2,680
  lines of eight or more, 150 were recovered.
- Of 1,515 lines requiring at least two **different** unseen words, the final
  inventory admitted 210 and recovered 52, or 90 given the count. The frequency
  inventory of the same size recovered 18 without the count. The two inventories
  shared 11 of those successes.
- Compared with the 10,000 frequency proposals, the 10,000 exchange proposals
  gained 121 lines and lost 97. They also recovered **fewer individual words**.
  Count a word only if both boundaries are right. Abstain on ties and missing
  paths. The frequency inventory recovered 19,809 of 33,656 proposed words, the
  exchange inventory 19,216 of 31,945. The original inventory recovered 19,209
  of 34,426. There were 35,069 reference words throughout.

Thus the net gain of 78 complete lines over the original inventory came with
only seven more correctly placed words, and 2,481 fewer proposed words.
[Paired results](results/benefit.tsv) ·
[An example of a gain and a loss](README.md#an-actual-construction)

### How many alternatives were there?

A follow-up [count](ambiguity.py) used observed spellings alone. Among the 1,197
lines with all words available, 57 had 2–100 possible divisions, 546 had
101–999,999 and **594 had at least a million**. Even among the 589 lines with
all words available and no marked uncertainties, 230 reached a million. Joining
uncertain spaces still left 197 of 937. None of the
[matched English examples](size.md) reached a million.

We can test how much of that freedom comes from small Masses. Take the same 940
lines with all words known and no one-sign words in the answer. With the full
vocabulary, 461 had at least a million divisions and 331 were recovered.
Disallow one-sign words, leaving the position counts alone. Just four had at
least a million divisions and 518 were recovered. This test uses the true
division to select the subset. We cannot assume that privilege when reading a
new line. [Results by minimum length](results/ambiguity.tsv)

### What if we apply the restriction to every line?

After seeing this difference, we repeated the search on **all 4,130 lines**.
Keep the original position counts. Disallow short forms in every proposed
division, even on lines where the transcription uses them. A line with a
disallowed word must now fail. No true length or division is supplied.

| Minimum signs per proposed word | Known vocabulary, sole wins | Plus 10,000 frequency proposals | Plus 10,000 strict proposals | Word F1 with strict proposals |
| ------------------------------: | --------------------------: | ------------------------------: | ---------------------------: | ----------------------------: |
|                               1 |                         359 |                             413 |                          437 |                        57.35% |
|                               2 |                         518 |                             617 |                          659 |                        60.33% |
|                               3 |                         443 |                             548 |                          636 |                        54.26% |

With the strict inventory the two-sign minimum reduced the number of possible
correct answers from 2,024 to 1,595. Yet it gained 249 complete lines and lost
only 27. It also gained overall on the joined reading (562 to 680), quire M (111
to 161) and T (105 to 159).

There is a cost. The rule gave a single answer on 3,256 lines instead of 3,568.
It recovered 18,533 individual words, down from 19,216, while reducing proposed
words from 31,945 to 26,371. In each English sample, excluding single letters
**reduced** exact recovery. This is an exploratory test of how small Masses
compete with larger Collections. The results give no reason to rule out one-sign
words in the manuscript. [Implementation](minimum.py) ·
[All comparisons](results/minimum.tsv)

### How we checked the search

The [first search](divisions.py) works from each position to the end, keeping
the preceding word and the number of words still required. It counts every path,
keeping all ties at the best sorted list of strengths for each length. Then it
compares the best lists across lengths. Adding the same boundary to two paths
preserves their order because it increases the same multiplicity in both lists.

A [second implementation](benefit.py) works forward, using exact fractions in
place of ordered ranks. It keeps one best profile, an example and a tie count
for each possible last word at each position, with no length state. It checks
the number of sole wins on each inventory and panel against the first search.
[Small exhaustive checks](test_transfer.py)

## No spaces anywhere

The original [wordspaces](../../wordspaces/README.md) engine lowercases and
keeps only ASCII letters. That leaves 35,056 words and 30,926 internal gaps.
Removing spaces now gives identical input for the split and joined readings. We
verified identical inferred training units and complete test predictions. The
following scores use the split reading.

At each possible cut the engine aligns runs on each side and counts the possible
occupants of the next column. It takes local peaks above a minimum width,
recounts how often runs begin or end at cuts four times and revises the result.
The initial Books setting requires ten occurrences of a run and a width of 11.
Only the training letters supply observations.

| Original Books settings            | Correct / proposed cuts | Correct / proposed whole words | Exact lines |
| ---------------------------------- | ----------------------: | -----------------------------: | ----------: |
| Contact control                    |         21,037 / 47,897 |                 8,501 / 52,027 |           5 |
| First alignment                    |           1,491 / 2,396 |                    637 / 6,526 |          27 |
| After recounts and revision        |                 50 / 53 |                     38 / 4,183 |          26 |
| Shuffled training letters, revised |                  3 / 18 |                     27 / 4,148 |          26 |

The original rule almost stopped making cuts. All 26 final exact lines were
single words. [Original run](results/units-words.tsv)

### What changes when we vary that first cutoff?

After seeing the failure, we varied **only** the initial width from zero to 12.
Word F1 is twice the number of correct intervals divided by the sum of proposed
and recorded word counts. These are selected rows from the
[full sweep](results/sweep.tsv).

| Width | First alignment, word F1 | After revision | Exact lines |
| ----: | -----------------------: | -------------: | ----------: |
|     0 |                   14.34% |         23.38% |           9 |
|     6 |                   20.01% |         36.98% |          44 |
|     7 |                   24.84% |         50.90% |         182 |
|     8 |                   25.34% |         54.42% |         314 |
|     9 |                   18.65% |          0.58% |          26 |
|    11 |                    3.06% |          0.19% |          26 |

At width eight the four recounts raised word F1 through 39.78%, 46.52%, 51.05%
and 53.83% before revision. Shuffled training gave 0.14% after revision. The
choice of eight was made after seeing this table. **54.42% is exploratory.** At
nine, repeated application of the same operation led in the opposite direction.

Of 33,746 proposed cuts at eight, 25,342 matched the split reading, giving
78.37% cut F1. The engine found 24,079 of the 28,464 gaps common to both
readings, 1,263 of 2,462 disputed gaps, and added 8,404 cuts at 139,759 interior
positions. It recovered 19,845 whole words among 37,876 proposed.
[Position totals](results/units-cuts.tsv)

### Do the inferred units support another operation?

Use only the inferred training units as evidence for the
[two-sign comparison](order.md). Supply the same 14,897 pairs of actual words as
before. Eligibility stays fixed across tests. Neither order of each pair
appeared in the original training text.

| Training divisions                       |  Wins | Losses |   Ties | Half credit for ties |
| ---------------------------------------- | ----: | -----: | -----: | -------------------: |
| Original EVA                             | 8,858 |  5,735 |    304 |                60.5% |
| Letters only, supplied cuts              | 8,849 |  5,740 |    308 |                60.4% |
| All supplied cuts moved one letter right | 2,640 |  2,151 | 10,106 |                51.6% |
| Inferred at seven                        | 8,501 |  5,895 |    501 |                58.7% |
| Inferred at eight                        | 8,519 |  5,924 |    454 |                58.7% |
| Inferred at eleven                       |    52 |    134 | 14,711 |                49.7% |

At eight, wins exceeded losses on 91 of 100 folios. This is evidence that some
recovered units preserve useful Mobility. The test still supplies the two words.
[Original and shifted cuts](results/units-orient.tsv) ·
[All widths](results/sweep-orient.tsv)

Finally, take one truncated prefix from each of 4,045 eligible rows, using the
original engine's deterministic cut after at least two words. Infer training and
prefix divisions separately. Credit the next recorded word, sharing ties. At
width eight, choosing the most common unit earned 76 points, the final four
letters earned 89.53 and the final two units earned 67.75. With the spaces
supplied the same rules earned 116, 124.12 and 100.07. The two-unit rule falls
back to one unit in the absence of a shared witness. Dividing a stream can
preserve ordering evidence and still leave the next word largely undetermined.
[Supplied spaces](results/units-prefix.tsv) ·
[All widths](results/sweep-prefix.tsv)
