# How far can we get from initials?

Given `Mabuiag` and `MIA`, can we write the rest of a name? Three training
introductions gave `Mabuiag Island`. Changing the origin to `Island` gave four
witnesses for `Island Airport` in the sample. Joining them gave the test title
**Mabuiag Island Airport**
([page 9786683](https://en.wikipedia.org/?curid=9786683)). In all 7,024,915
training introductions, **none contained even the three distinct words in any
order**.

The same operation joined `Apple Daily` (19 rows) with `Daily Minor Planet`
(one) to write **Apple Daily Minor Planet**. The requested title was
[Apple Dot Matrix Printer](https://en.wikipedia.org/?curid=11377310). A shared
spelling can join incompatible uses. These two examples illustrate a rare
success and a common failure.

Both tests here **supply extra evidence**. They measure how much of a Collection
we can construct from the visible Mass of other symbols and their relative
positions, as proposed in [Similarity from Symbols](../../symbols.md). See the
[ordinary prose test](README.md) for the task with everything to the right
hidden. All counts below score exact folded spelling, including intermediate
words. We display some answers in reference case for readability.

## Actual abbreviations in prose

Find an all-capital abbreviation in parentheses, two to six letters, whose
preceding words supply the initials in order. Require two to six alphabetic
words with capitalized endpoints. Use one initial per capitalized word. Use the
same head and prefix restrictions as [before](README.md), and exclude a code
already present verbatim to the left. Choose one occurrence by the same hash per
page, independently of the title panel. There were 2,280 eligible occurrences on
**2,069 test pages**. Titles play no part. The two panels can overlap.

First try the original prose prefix ending at the first word, hiding the
expansion, the code and all following text. Then discard the preceding prose and
supply **only** the first word and actual code. The code reveals the number of
capitalized words. It does not specify any lower-case words.

| Input and operation                                   | Correct out of 2,069 | Where name plus code absent from training, out of 161 |
| ----------------------------------------------------- | -------------------: | ----------------------------------------------------: |
| Prose alone, joint, up to 512 occurrences             |                  798 |                                                     5 |
| Prose alone, joint, up to 2,048 occurrences           |                  920 |                                                     6 |
| First word alone, most common continuation            |                  379 |                                                     3 |
| First word and number of capitals                     |                1,003 |                                                    11 |
| Match the actual initials on a whole run              |                1,763 |                                                    36 |
| Find the name followed by the code in parentheses     |                1,844 |                                                     0 |
| Join successive intervals from the initials           |                1,300 |                                                    11 |
| Direct observation, then matching run                 |                1,878 |                                                    32 |
| Direct observation, then matching run, then intervals |                1,879 |                                                    33 |

[Direct lookup](letters.py) uses all training occurrences of the folded
parenthesized code with a capitalized code token, counts each row once and
requires the expansion to have the supplied beginning and initials. Whole-run
votes use up to 16,384 sampled occurrences of the first word and the learned
interior intervals in the prose experiment. The comparison of the first word
alone with the number and identity of the capitals holds these samples fixed.
The different sample budgets and access to earlier prose preclude attributing
the full change from 920 to 1,879 to letters alone.

The final rule recovered 838 of the 1,023 distinct expansions, counting the
first prompt for each. Moving the second letter to the end changed 1,808 codes.
Exact recovery went from 1,627 to zero on those. This is largely implied by
imposing the letters. More informative is the [reuse check](clues.py). Of 161
cases lacking the exact expansion and parenthesized code together, 82 still had
the expansion in the text. All 33 successes came from those 82. Only one of 55
fallbacks to joining intervals worked. **No method recovered any of the 79
absent expansions** on this panel.

## A larger construction test with synthetic clues

To find out whether moving the origin ever produces the right unseen spelling,
use **all 8,612 eligible test page titles** with at least three capitalized
words, following the same one-to-six-word title filter. The
[question generator](puzzle.py) supplies the first word and initials of the
capitalized words from the title. These are artificial clues. There is no
abbreviation lookup, earlier text or list of possible endings. In this task a
test title itself is the answer. The writer sees neither the rest of the title
nor the introduction.

At each origin take up to 4,096 occurrences and one capitalized use per sampled
training row, as for ordinary names. Compare the following operations.

- A **literal** answer requires a whole observed run with the requested
  initials. Keep the most common one.
- **Columns** choose the most common word with the requested letter at each
  successive offset from the first word. **Intervals** give that same fixed
  origin access to the lower-case insertions too. Count the interval ending at
  each successive capital and choose each interval independently.
- **Greedy** moves the origin to the new capital each time. Take the most common
  eligible interval to the next initial. **Walk** also tries up to four choices
  per step and keeps the path with the highest count on its weakest interval.
  Both obey the six-word limit.
- **Joined** moves just once, to the second capital. From there require the
  entire remaining sequence to be one observed run with the right initials. Try
  up to four first intervals and the most common matching run at each new
  origin. Prefer the highest of the smaller counts for each join. Resolve ties
  by ordinary order of observation after sorting first intervals by count.
- **Fallback** tries literal, joined and walk in that order. All methods can
  leave the question unanswered. That counts as a miss.

| Rule      | All 8,612 | Seen 4,919 | Absent 3,693 | Wrote something on absent targets | Wrote an unseen sequence on absent targets |
| --------- | --------: | ---------: | -----------: | --------------------------------: | -----------------------------------------: |
| Literal   |     1,711 |      1,711 |            0 |                             1,016 |                                          0 |
| Columns   |       619 |        603 |           16 |                             2,744 |                                      2,481 |
| Intervals |       767 |        747 |           20 |                             2,785 |                                      2,565 |
| Greedy    |       528 |        484 |           44 |                             2,716 |                                      2,408 |
| Walk      |       598 |        552 |           46 |                             3,117 |                                      2,805 |
| Joined    |       794 |        732 |       **62** |                             2,681 |                                      2,346 |
| Fallback  | **1,894** |  **1,837** |           57 |                             3,120 |                                      1,971 |

Of the 3,693 absent titles, 3,414 had all constituent words in training. Only
990 had every required capital-to-capital interval, including any intervening
lower-case words. Joining recovered 62 of these 990. Among the 933 absent titles
requiring at least one lower-case word, it recovered eight. One was
[Daytime Emmy Award for Outstanding Cinematography](https://en.wikipedia.org/?curid=50017198),
from `Daytime` and `DEAOC`. The two pieces had 798 and eight supporting
introductions in their respective samples.

An [independent scan](audit.py) compared all titles with every case-folded
training line, using the least frequent required word to skip impossible
comparisons. It agreed with the positional index on exact presence. Among the
3,693 absent titles, 13 appeared after removing punctuation-only tokens (zero
joined hits), 1,499 others had their distinct words together somewhere in a
single introduction (44 hits), and 2,181 had no such introduction (18 hits). The
last category includes titles containing unknown words.

On development the joined rule recovered 66 of 3,890 absent titles. The
synthetic task and its comparisons were explored on development following the
abbreviation study. Training materials and page subjects can overlap across
tasks. The same ranker can supply an unfamiliar but correct sequence and an
unrelated collage. Across _all_ test prompts it wrote 5,374 unfamiliar
sequences, of which 62 matched the reference (1.15%). The evidence supports
limited construction from overlapping Collections. Constraining their Meanings
at the shared origin remains an open problem.

## Reproduce

Run the [preparation and prose predictions](README.md) first. All commands run
from the repository root. Use the order below to keep prediction and scoring
separate.

```sh
python3 -m ai.training.name_endings.letters --ask National NFL
python3 -m ai.training.name_endings.explain --puzzle Mabuiag MIA
python3 -m ai.training.name_endings.explain --puzzle Apple ADMP
for split in dev test
do
  python3 -m ai.training.name_endings.letters --split "$split"
  python3 -m ai.training.name_endings.clues "$split"
  python3 -m ai.training.name_endings.clues "$split" --limit 2048
  python3 -m ai.training.name_endings.puzzle "$split" prepare
  python3 -m ai.training.name_endings.puzzle "$split" write
  python3 -m ai.training.name_endings.puzzle "$split" score
done
python3 -m ai.training.name_endings.audit test --scan
python3 -m ai.training.name_endings.audit test
```

The `clues` report defaults to the 512-occurrence prose comparison. The
`explain` commands give zero-based training row numbers. For `Mabuiag` the first
witnesses are rows 392284 and 1794352. See
[prediction checksums](predictions.sha256).

Examples from [Structured Wikipedia](../corpus/README.md), Wikipedia
contributors, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
