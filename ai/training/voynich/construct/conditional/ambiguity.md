# Does the noun with more dictionary senses have an advantage?

Exploratory follow-up after the first large Brown fold. The joint method beat
literal positions on a test accepting any sense but lost when first senses alone
were graded. Repeat the [same choices](meaning/README.md) and training on full
Brown. Keep the examiner out of the score calculation.

Before checking the outcomes, split the comparisons by whether the related
alternative has more, fewer or equally many noun senses as its rival. In the
last group also check the subset with equal numbers of distinct sense and parent
entries combined. This imposes a closer match on the number of chances for the
examiner to find an overlap. It does not equalize how common those parents are.
Check both exams on exactly the same readings used originally for each. Compare
joint placements with literal positions and shuffled columns on the same
questions, averaging each target equally within each fold. A consistent gain on
equal inventories across all five folds would make the number of senses alone an
inadequate explanation.

## Results

Each percentage averages five fold scores equally. Counts include repeated
questions across folds. The final column counts folds where joint positions beat
literal positions. More and fewer always refer to the full sense list. The extra
match on parents uses the entries available to the particular exam.

| Exam        | Related alternative           | Comparisons | Literal | Shuffled |  Joint | Wins |
| ----------- | ----------------------------- | ----------: | ------: | -------: | -----: | ---: |
| Any sense   | All                           |   1,472,948 |  59.06% |   58.74% | 60.90% |    5 |
| Any sense   | More senses                   |     842,412 |  59.27% |   60.56% | 62.57% |    5 |
| Any sense   | Fewer senses                  |     492,498 |  58.18% |   55.85% | 58.17% |    2 |
| Any sense   | Equal senses                  |     138,038 |  58.03% |   57.76% | 59.88% |    4 |
| Any sense   | Equal senses and entry counts |      78,059 |  57.14% |   57.34% | 59.50% |    5 |
| First sense | All                           |     180,381 |  66.48% |   62.12% | 66.44% |    2 |
| First sense | Equal senses and entry counts |      17,566 |  65.52% |   61.68% | 65.84% |    2 |

The gain is largest when the credited alternative has more senses. It vanishes
on average when that alternative has fewer. Yet even after matching both
inventory sizes the any-sense advantage ranges from 1.29 to 3.32 percentage
points across folds. A simple preference for the longer list cannot account for
that result. Parent popularity, the particular words retained and the
distribution of their uses remain possible influences. The first-sense check
gives little reason to rely on joint positions for identifying a specific
reading. [Annotated uses](uses/README.md) test that question directly.

## Reproduction

After the [noun test setup](meaning/README.md#reproduce), run
`python3 -m ai.training.voynich.construct.conditional.ambiguity` at the project
root. The [script](ambiguity.py) regenerates the [fold scores](ambiguity.tsv).
Divide `credit_sum` by `targets` within each fold before averaging. The
[report tests](test_reports.py) compare the unsplit scores with both original
runs.
