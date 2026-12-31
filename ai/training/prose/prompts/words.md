# Changing the opening to elicit an absent word

> The first time I tried to **saw** a curve on the old machine, I snapped the …

Change **saw** to **sew**. The author of [letter1-01](material/more/letter1.tsv)
followed one opening with **blade**, the other with **needle**. Both are absent
from both openings. We first asked the writer to continue each opening with no
options or indication of the edit. After sealing the replies, a separate test
using counts from training supplied both options. Finally we asked which word
went with which opening given that each must be used once.

Six authors wrote 72 pairs. Before generation, 24 more authors wrote
another 288. We kept these [batches separate](plan.md). All paired openings
share at least their last three positions. The initial batch has 34 one-word
changes, 28 swaps, four longer rearrangements and six cases with multiple
substitutions. The extra batch balances 144 one-word changes with 144 two-word
swaps.

## Writing unaided

**None of the ten writing conditions got both first words on any pair.** On the
initial 144 openings, none printed either offered word first. In the extra 576,
both strides of [Combined](../combined/plan.md) printed the intended word six
times and the rival six times. These were six pairs getting the same offered
word on both sides. Whole literal and history each got seven first words, column
literal seven and column history eight. Each printed the rival equally often.
None recovered the reference through six or twelve, including endings. Whole
Combined printed nothing on four of 144 initial openings and 32 of 576 extra
openings. The column writer printed nothing on zero and four, respectively.

Across the additional 288 pairs, changing the opening changed the first position
of Whole Combined on nine pairs and the column on six. Counting a difference
anywhere through twelve, these numbers rose to twelve and seven. There are other
sensible answers. These [open scores](tables/open_choices.tsv) test eliciting
the intended contrast, with no assessment of the quality of other words here.

## Giving the two words

Take the desired next position as origin and read each visible word at its
signed distance. Count training articles witnessing that placement with each
answer in the same paragraph. Give the position one vote for the answer with the
larger share of its articles witnessing this placement. Use every visible
position and preserve ties. [The plan](protocol/recognition.md) gives the exact
comparisons, including controls with other distances.

| One opening at a time            | Right | Wrong | Tied | Credit with half for ties | Pairs both right |
| -------------------------------- | ----: | ----: | ---: | ------------------------: | ---------------: |
| Signed position on initial batch |    68 |    63 |   13 |                     51.7% |          0 of 72 |
| Signed position on extra batch   |   278 |   270 |   28 |                     50.7% |         4 of 288 |
| Reversed position on extra batch |   285 |   270 |   21 |                     51.3% |                4 |
| One closer on extra batch        |   279 |   267 |   30 |                     51.0% |                5 |
| One farther on extra batch       |   282 |   272 |   22 |                     50.9% |                2 |
| Same article on extra batch      |   277 |   277 |   22 |                     50.0% |                0 |
| Same paragraph on extra batch    |   286 |   271 |   19 |                     51.3% |                4 |
| Literal extension on extra batch |   277 |   277 |   22 |                     50.0% |                0 |
| More common word on extra batch  |   288 |   288 |    0 |                     50.0% |                0 |

Even with both options, the unchanged positions often carry enough votes to give
the same answer to different questions. For the saw and sew example, the two
signed decisions both chose **blade**. So did both paragraph decisions.

## Giving both openings together

Now we can locate the edits. At each changed position compare both assignments.
How many pairs of article observations would support each? The earlier word in
the saw example is eleven places before the next word.

| Earlier word | Needle at +11 | Blade at +11 | Needle in paragraph | Blade in paragraph |
| ------------ | ------------: | -----------: | ------------------: | -----------------: |
| saw          |             0 |           20 |                 127 |                507 |
| sew          |             1 |            0 |                  45 |                  2 |

At +11 the intended assignment has 20 × 1 witnesses against 0 × 0. In the same
paragraph it has 507 × 45 against 127 × 2. Both comparisons discriminate. Each
changed position casts one such vote. There is no independence assumption about
the counts, and the same article can contribute to both cells.

This can fail even on plausible words. In
[letter3-11](material/more/letter3.tsv), a missing **cork** or **fork** is wiped
clean and “slipped … back into the”. In paragraphs with the earlier word,
**wine** occurs on 216 and 73 articles respectively, **silverware** on 100 and
six. The paragraph test favors cork with silverware and fork with wine, since
100 × 73 exceeds 216 × 6. At the exact distance of sixteen both silverware cells
are zero, so the assignments tie. The counts concern written Masses and can
include several senses and names.

| Evidence for assigning the pair              | Right | Tied | Wrong | Credit with half for ties |
| -------------------------------------------- | ----: | ---: | ----: | ------------------------: |
| Signed position on initial 72                |    22 |   40 |    10 |                     58.3% |
| Same paragraph on initial 72                 |    24 |   35 |    13 |                     57.6% |
| Signed position on extra 288                 |   101 |  142 |    45 |                     59.7% |
| Two separate signed decisions on extra 288   |    14 |  266 |     8 |                     51.0% |
| Reversed sign on extra 288                   |    92 |  144 |    52 |                     56.9% |
| Either sign                                  |   110 |  125 |    53 |                     59.9% |
| One closer                                   |    95 |  138 |    55 |                     56.9% |
| One farther                                  |    96 |  152 |    40 |                     59.7% |
| Same article                                 |   107 |  144 |    37 |                     62.2% |
| Same paragraph                               |   108 |  147 |    33 |                     63.0% |
| Preceding at any distance in paragraph       |   111 |  149 |    28 |                     64.4% |
| Signed, both origins have room on article    |    38 |  211 |    39 |                     49.8% |
| Same, one opportunity per origin per article |    32 |  229 |    27 |                     50.9% |

Two separate decisions can assign a pair if one side ties and the other picks a
word. A row requiring both origins on the same article may exclude much of the
useful evidence. Both checks on common opportunities produced many more ties.

With the extra 288, exact position beat its reversed sign by eight assignment
points but tied moving one position farther. It lost half a point to accepting
either sign. Against same paragraph it did better on 42 pairs and worse on 64.
Omitting any one author still gave same paragraph a lead of 6–12 assignment
points. The gains here do not establish an advantage for the exact signed
distance.

### What distinguishes these pairs?

Each of the six topics has four separate authors. Each edit type draws on twelve
authors. “Right, tied, wrong” counts the outcomes of assignment, in that order.

| Extra pairs          | Number | Signed position | Same paragraph |
| -------------------- | -----: | --------------: | -------------: |
| One-letter change    |     48 |       28, 19, 1 |       47, 0, 1 |
| Number               |     48 |       9, 29, 10 |     11, 26, 11 |
| Opposite outcomes    |     48 |      16, 18, 14 |      14, 25, 9 |
| Order                |     48 |        8, 31, 9 |       0, 48, 0 |
| Requests             |     48 |      22, 16, 10 |     14, 24, 10 |
| Senses               |     48 |       18, 29, 1 |      22, 24, 2 |
| All one-word changes |    144 |      80, 44, 20 |     108, 3, 33 |
| All two-word swaps   |    144 |      21, 98, 25 |      0, 144, 0 |

The striking 47 of 48 is a test of different words, sometimes with very
different associations, separated by one letter. It supplies no spelling
correction procedure. On swaps, the two paragraph comparisons cancel exactly by
construction. The signed comparison can distinguish the two orders, yet among
its 46 resolved swaps it got only 21 right. These authors constructed contrasts
where words that occur together often remain plausible partners after a change
of order. Detecting the requested relationship remains hard.

Independent checks with the options shown supported both targets of all 72
original pairs and 284 of 288 extra pairs. The author error in order4-09 and
three other disputed pairs are [documented in the plan](plan.md) and retained.
The supported extra pairs alone gave 100 right, 140 tied and 44 wrong at the
signed position. Using only the 202 extra pairs whose set of answer words occurs
once across both batches gave 72, 107 and 23. The 281 unique combinations of
edits and choices gave 98, 141 and 42.

See [all decisions](tables/recognition.tsv),
[matched gains and losses](tables/recognition_changes.tsv),
[counts by author](tables/recognition_authors.tsv) and
[signs by pair](tables/recognition_items.tsv). A direct comparison has the whole
burden of identifying the important earlier Mass. The paired experiment hands it
that information along with both choices and a fixed use count. These are
substantial extra inputs.
