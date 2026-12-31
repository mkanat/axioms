# Can shared positions distinguish Meanings?

[Similarity from Symbols](../../symbols.md) proposes learning Mobility by
aligning on a Mass, then inferring Meaning from Mobility. Does `doctor` resemble
`lawyer` more than `patient`, even though doctors and patients belong to the
same scene?

**A word with the opposite Meaning can correctly suggest new positions.** Three
tests on Brown and books made that distinction visible.

- **Meaning judgments.** Comparing signed immediate positions at equal numbers
  of uses agreed with 689 of 1,024 decisions, with 327 contrary answers and
  eight ties. That gives 67.7% with half credit for ties, falling to 62.0% on a
  [second list](#a-second-set-of-judgments).
- **[Transfer among alternatives](transfer.md).** For `large`, the same method
  chose `small` over `big`. The word `small` supplied four frames later observed
  with `large`, including `a _ volume`.
- **[Discovering the alternatives](open_transfer.md).** The system tried to
  predict one new frame per target for 3,884 Masses. Requiring evidence from
  words with the most similar two-sided frames raised expected confirmations in
  unseen text from 177.79 to 226.58. Most predictions still had no confirmation.

## What counts as a decision?

The [128 four-word probes](probes.txt) were written by the investigating
assistant before running the comparisons. These judgments are open to inspection
and disagreement. The code indexes the requested 461 Masses. Only their
spellings are needed to look up their occurrences. No dictionary, tags, or seed
Meaning decisions enter the observations.

Each line gives two intended pairs, `(a, b)` and `(c, d)`. Every word takes a
turn as the reference and its partner competes separately with each of the two
other words. This gives eight comparisons per line. Each word is the intended
answer twice and the foil twice. A rule that always picks the more common
alternative gets exactly 50% with half credit for ties.

| Group    | Intended relation                   | Example                          |
| -------- | ----------------------------------- | -------------------------------- |
| kind     | Same narrower kind                  | dog, cat / car, truck            |
| near     | Similar ordinary sense              | try, attempt / show, display     |
| linked   | Similar role despite a related foil | doctor, lawyer / patient, client |
| opposite | Similar end of a contrast           | hot, warm / cold, cool           |

Each group has 32 lines and 256 decisions. In the linked group the especially
tempting foils are the cross pairs `(a, c)` and `(b, d)`. The **associated**
column reports just those 128 decisions. Some readings are ambiguous. For
example, one could reasonably group relatives by sex instead of generation.

## Reading the matrix

Use only case-folded training sentences, keeping punctuation. For each Mass,
collect the following sets. The paper gives the signed positions and suggests
comparing observed sets. This experiment compares two sets by the fraction of
their union that they share. An empty union gives zero support. Compare the
resulting fractions exactly. If any word on a line is missing, all eight
decisions tie. This happened on two lines in Brown, eleven in books, and one in
the combined texts (the line with `petal`).

- **Row** uses all observed pairs of origin Mass and signed displacement from
  the paper's matrix, excluding the position itself. **Origins** erases
  displacement entirely.
- **Adjacent** retains only ±1. **Neighbors** erases which side of the immediate
  origin the Mass occupied. **Narrow** keeps signed adjacent columns with 2
  through 32 distinct occupants in all training sentences.
- **Frame** records the ordered Collection of immediate left and right Masses
  from one occurrence. **Product** forms every possible combination from the two
  separately observed sets. A word at a sentence boundary contributes its
  available neighbor but supplies no Frame. See also
  [why keep sentence rows](../senses/README.md#why-keep-sentence-rows).
- **Direct** counts the distinct signed displacements in `M(a,b)` itself. When
  filtering occurrences separately breaks symmetry it averages the two
  directions. **Size** compares the smaller and larger occurrence counts by
  their ratio. **Letters** compares sets of letter and index from the start.

## Equal numbers of observations

If one word occurs ten times and another a thousand, the larger row can have a
large unshared part simply because it has had more opportunities. Drawing equal
samples in a control suggested a follow-up using the paper's position counts.
This and the unsigned neighbor comparison are exploratory.

For the three words in one decision, let $k$ be the least of their three
occurrence counts. Consider every subset of $k$ occurrences for each word. A
column present in $f$ of a word's $n$ occurrences appears at least once in

$$
h = \binom{n}{k} - \binom{n-f}{k}
$$

of its reduced matrices. For two words, that column contributes $h_A h_B$ to the
sum of intersection sizes over all pairs of matrices. If $N_A$ and $N_B$ are the
numbers of subsets, the corresponding sum for the union is
$h_A N_B + h_B N_A - h_A h_B$. Sum each over columns, then divide the totals.
This gives the rows marked **-k**. No occurrence is discarded. The comparison
depends on the third word through $k$, so it need not give a single ordering of
all words. A [small test](test_run.py) checks the formula by exhaustive
enumeration.

## Results on Brown and books together

Each percentage includes half credit for ties. The counts in the second column
are wins / losses / ties out of 1,024. Associated is a subset of linked.

| Evidence    | All counts  |   All |  Kind |  Near | Linked | Associated | Opposite |
| ----------- | ----------- | ----: | ----: | ----: | -----: | ---------: | -------: |
| Letters     | 263/231/530 | 51.6% | 52.9% | 49.6% |  51.2% |      51.2% |    52.5% |
| Size        | 561/455/8   | 55.2% | 60.2% | 44.5% |  60.5% |      59.4% |    55.5% |
| Direct      | 450/231/343 | 60.7% | 85.2% | 61.9% |  50.2% |      38.7% |    45.5% |
| Row         | 583/433/8   | 57.3% | 65.6% | 49.6% |  59.4% |      57.8% |    54.7% |
| Origins     | 640/376/8   | 62.9% | 78.9% | 55.9% |  60.2% |      53.9% |    56.6% |
| Neighbors   | 638/377/9   | 62.7% | 78.9% | 58.2% |  61.9% |      55.5% |    52.0% |
| Adjacent    | 647/366/11  | 63.7% | 80.5% | 56.6% |  63.9% |      60.9% |    53.9% |
| Narrow      | 278/89/657  | 59.2% | 68.4% | 60.5% |  56.8% |      54.3% |    51.2% |
| Product     | 632/375/17  | 62.5% | 77.7% | 59.0% |  61.1% |      59.0% |    52.3% |
| Frame       | 645/337/42  | 65.0% | 74.6% | 67.0% |  68.0% |      69.5% |    50.6% |
| Row-k       | 638/378/8   | 62.7% | 77.3% | 65.2% |  57.0% |      56.2% |    51.2% |
| Origins-k   | 663/353/8   | 65.1% | 88.3% | 71.5% |  48.8% |      35.2% |    52.0% |
| Neighbors-k | 657/359/8   | 64.6% | 79.3% | 67.6% |  58.2% |      53.9% |    53.1% |
| Adjacent-k  | 689/327/8   | 67.7% | 83.2% | 69.1% |  64.8% |      63.3% |    53.5% |
| Frame-k     | 652/331/41  | 65.7% | 75.0% | 72.7% |  63.7% |      63.3% |    51.4% |

The associated choices show why the type of alignment matters. Origins-k favored
the intended partner 43 times and its associate 81 times, with four ties.
Restricting to immediate neighbors gave 67/57/4. Restoring direction gave
79/45/4. A shared topic can make the other participant in the same scene look
like a good substitute. The signed position often separates them.

The eight decisions on a line reuse evidence. Counting a majority win, loss or
tie just once per line gives 84/16/28 for Adjacent-k. On the four associated
decisions per linked line, Origins-k gives 5/18/9 and Adjacent-k gives 15/3/14.
Some words recur across groups too. These are descriptive results for fixed
examples.

## What survives when we remove evidence?

Each row below uses the same 1,024 decisions. For randomized controls the
entries average five repetitions, seeds 1 through 5, on the pooled texts. The
repetitions measure sensitivity to the control using the same tests.

| Observations            |   Row | Adjacent | Adjacent-k | Frame | Frame-k |
| ----------------------- | ----: | -------: | ---------: | ----: | ------: |
| Brown only              | 59.9% |    62.8% |      62.8% | 62.1% |   61.1% |
| Books only              | 56.1% |    60.7% |      63.7% | 60.4% |   61.1% |
| Together                | 57.3% |    63.7% |      67.7% | 65.0% |   65.7% |
| Exclude co-mentions     | 57.5% |    64.1% |      66.8% | 64.6% |   65.3% |
| Shuffle each sentence   | 55.8% |    55.6% |      53.0% | 53.1% |   50.5% |
| Re-pair frame endpoints | 57.3% |    63.7% |      67.7% | 61.9% |   62.4% |
| Sample equal counts     | 60.9% |    62.8% |      62.8% | 61.0% |   61.0% |

- **Exclude co-mentions** omits from each word's row every sentence containing a
  different member of its quartet. The global width used for Narrow stays fixed.
  Direct now ties on every decision. The two words can acquire similar Mobility
  without ever occurring together in the evidence for their rows.
- **Shuffle** preserves sentence inventories and destroys local order.
  Adjacent-k ranged from 48.7% to 56.2%. Frame-k ranged from 48.6% to 53.7%.
- **Re-pair** holds each word's immediate left Masses fixed and permutes its
  right Masses across interior occurrences. Every single-origin observation
  stays intact. The actual pairing improves Frame-k here over all five
  re-pairings, which ranged from 62.0% to 62.9%.
- **Sample equal counts** draws without replacement as many occurrences of each
  quartet member as the least frequent one has. In this control the ordinary and
  equal-size scores coincide. The near group went from 49.6% for Row to an
  average 65.4% under sampling, which motivated the exact count comparison. The
  latter uses all subsets for each triple and takes a ratio of totals, so its
  result can differ.

## When every alternative has occupied the same position

In a further check, require all four words to have been seen between the same
two immediate Masses. Then delete **every occurrence in every frame shared by
all four** from their rows and compare the remaining evidence. This keeps 79 of
128 pooled lines, favoring well-observed words. It checks a common witnessed
position. It cannot guarantee identical grammar or eliminate different senses of
a Mass.

| Group    | Lines | Frame-k wins / losses / ties | Half credit |
| -------- | ----: | ---------------------------: | ----------: |
| Kind     |    25 |                     152/48/0 |       76.0% |
| Near     |    25 |                     156/44/0 |       78.0% |
| Linked   |    14 |                      67/45/0 |       59.8% |
| Opposite |    15 |                      59/59/2 |       50.0% |
| All      |    79 |                    434/196/2 |       68.8% |

For example, `artist`, `writer`, `painting` and `book` all occupied `the _ ,`.
After deleting those occurrences, `artist` still shared `every _ ,`, `the _ .`
and `the _ who` with `writer`. Its only shared frame with `painting` was
`the _ is`. At $k = 51$, Origins-k favored `painting` (0.176 versus 0.157), but
Frame-k favored `writer` (0.028 versus 0.010).

Back on the full pooled texts, the opening example illustrates a failure. At
$k = 45$, Adjacent-k puts `doctor` closer to `lawyer` (0.167 versus 0.146), but
Frame-k prefers `patient` (0.079 versus 0.063). Both doctors and patients occupy
`the _ can`, `the _ could` and `the _ himself`. The same ambiguity applies to
opposites, which often share the very positions one would use to identify
similar Meanings. In a recursive alignment, treating those candidates as
equivalent could reverse what a sentence says. These decisions supply hypotheses
about specific uses. They do not establish synonymy.

## A second set of judgments

A separate assistant wrote [64 more quartets](replication.txt) without seeing
the measurements or the corpus. We replaced nine lines that shared a comparison
with the first list before running the new list. No three-word query repeats.
The lists share 72 Masses and 19 intended pairs. This tests new judgments on the
same training sentences, with similar assumptions about English. There are 16
lines per group, 512 decisions including five lines left tied for missing words,
and 64 associated decisions.

| Evidence    | All counts  |   All |  Kind |  Near | Associated | Opposite |
| ----------- | ----------- | ----: | ----: | ----: | ---------: | -------: |
| Letters     | 135/106/271 | 52.8% | 49.6% | 46.9% |      53.9% |    61.7% |
| Row         | 273/199/40  | 57.2% | 56.2% | 64.8% |      57.8% |    48.4% |
| Adjacent    | 284/180/48  | 60.2% | 60.9% | 71.9% |      57.0% |    50.0% |
| Origins-k   | 305/167/40  | 63.5% | 78.1% | 82.8% |      42.2% |    48.4% |
| Neighbors-k | 287/179/46  | 60.5% | 59.4% | 72.7% |      57.0% |    53.9% |
| Adjacent-k  | 294/171/47  | 62.0% | 56.6% | 77.3% |      57.0% |    58.6% |
| Frame-k     | 244/126/142 | 61.5% | 61.7% | 76.6% |      52.3% |    54.7% |

Again, removing position entirely helped on kinds and hurt on associated foils.
Here the gain on associated foils came from restricting distance. Retaining
direction added nothing on that subset. The strong Adjacent-k kind result from
the first set did not repeat. No new kind line had a frame common to all four
members, compared with 25 of 32 originally. The two lists pose quite different
evidence problems. Neither has established a reliable way to identify members of
the same end of a contrast.

## Reproduce

Run the [shared preparation](../corpus/prepare.py) from the repository root
first. The scripts use Python 3.12 or newer and the standard library. The
judgment experiment reads only the training files. The supplied examples serve
as the evaluation.

```bash
python3 -m unittest ai.training.meaning.test_run
python3 -m ai.training.meaning.run brown
python3 -m ai.training.meaning.run books
python3 -m ai.training.meaning.run brown books --show doctor
python3 -m ai.training.meaning.run brown books --shared --show artist
python3 -m ai.training.meaning.run brown books --blocks
python3 -m ai.training.meaning.run brown books --apart
python3 -m ai.training.meaning.run brown books --replication
python3 -m ai.training.meaning.run brown books --replication --shared
for seed in 1 2 3 4 5; do
  python3 -m ai.training.meaning.run brown books --shuffle "$seed"
  python3 -m ai.training.meaning.run brown books --rematch "$seed"
  python3 -m ai.training.meaning.run brown books --equal "$seed"
done
```
