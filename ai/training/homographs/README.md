# Which Python, and what word follows?

> The CSO Classifier is an open-source python ___ for automatically annotating
> documents with

Two Wikipedia articles describe `Python`. One concerns snakes and the other a
programming language. Neither introduction shares a distinctive word with this
prompt. Can we choose the right article anyway? Can that choice tell us what to
write?

**We could often tell the readings apart.** In 277 examples with no repeated
name, qualifier word or retained descriptive word in the visible context,
matching signed positions scored **67.26%**. Allow the same words anywhere
nearby and the score rose to **72.96%**. Directly matching words from the
introductions always tied, earning 50%.

**Choosing a reading could also discard useful positions.** On 4,295 gaps,
matching the local positions of the name scored 47.24%. Keeping only
observations assigned to one of the two readings scored 36.74% with both groups
pooled and 34.94% after choosing a group. The percentages give equal weight to
each spelling.

## How `tool` became possible

In the example above, Structured test row 5414, the name is at position zero.
The word at +1 is hidden. Here are some of the observed counts around `python`
on other pages. We provisionally assigned 303 occurrences to the snake article
and 929 to the language article.

| Position | Mass            | Snake | Language |
| -------: | --------------- | ----: | -------: |
|       −3 | `is`            |     3 |       35 |
|       −2 | `an`            |     0 |        8 |
|       −1 | `open-source`   |     0 |        5 |
|       +2 | `for`           |     1 |       24 |
|       +3 | `automatically` |     0 |        0 |

Compare each count as a fraction of the group size. Four of these positions
favor the language and one ties. Across all visible positions the language wins
by five votes. Looking for a word previously observed after `python` with these
local neighbors gives **`library`**. The original author wrote **`tool`**. The
entire case-folded training text contains no `python tool`.

Change the origin. What has appeared immediately **before** the Collection
`for automatically`? Among 30 alphabetic possibilities, `method` and `tool` lead
with four occurrences apiece. Within six places of `python` in the language
group, `method` occurred three times and `tool` nine times. For example,
training row 4017927 has `python based tool`. This gives
`python tool for automatically`. The same exchange works with all occurrences of
`python` pooled, 5 versus 16. This example demonstrates a new placement. It
cannot attribute that success to separating the two Meanings.

## Start with two descriptions

We used [Structured Wikipedia](../corpus/README.md), with 7,024,915 training
articles and 596,602,881 tokens. We chose
[24 spellings and two training articles per spelling](names.tsv) after checking
the availability of titles, openings and rough mention counts. A title can
include a parenthesis, as in `Mercury (planet)` and `Mercury (element)`. A dash
in the file denotes the bare title. **The two possible references are
supplied.** The experiment asks which description fits a fresh use. It does not
discover the inventory of Meanings.

We use [Similarity from Symbols](../../symbols.md) on aligning by Mass, changing
origins, Collections and the reciprocal use of Meaning and Mobility. Our choices
of passages, comparisons, counts and tie rules follow below. Prediction sees the
text of the selected introductions. The title suffix identifies the page for
lookup. Its words can recur naturally in the article. We check for such echoes
separately.

Fold case throughout. A description runs up to the first period or 32 tokens,
whichever comes first. Keep as origins the distinct alphabetic words other than
the name with at most 500,000 training occurrences. This drops many frequent
words. For `Mercury`, one description keeps `planet`, `smallest`, `solar`, `sun`
and `system`. The other keeps `atomic`, `chemical`, `element`, `hg`, `number`
and `symbol`.

[Build two tables of positions](evidence.py) in each of two ways.

- **Same Mass.** Align the other training articles on each occurrence of the
  name, excluding pages whose title before the first opening parenthesis is that
  name. Compare the number of distinct origins from each introduction found in
  the article **more than six positions away**. Assign that occurrence to the
  introduction with the larger count. Leave ties unassigned. Save the twelve
  **nearby** positions from −6 to +6 excluding zero. They can include
  punctuation and cross sentence boundaries within one article. Each occurrence
  counts separately.
- **Other Masses.** Find other one-word titles whose introductions share an
  origin distinctive to this description among the two. Rank by the number of
  shared origins, then shared adjacent pairs containing an origin and excluding
  the name. Break ties by fewer pages for the title Mass, more uses, then
  earlier page. Take up to twelve distinct Masses per description. For `Mercury`
  they include `Saturn`, `Eris` and `Pluto` on one side and `potassium`,
  `fluorine` and `barium` on the other. Align on each new name and record the
  same near positions. Drop the selected page and every article containing the
  original Mass.

Other titles must consist of at least three letters, occur in their own first
six tokens and have 128 to 500,000 occurrences. Exclude all 24 questions' names.
Sample 128 evenly spaced occurrences per alternative before dropping articles,
using the index order by the preceding two tokens. The lists can share names.
These are candidate alignments. For example, `Android` as a robot drew
`workpiece` and `packet`.

## Read a new occurrence

The [blind panels](panel.py) take the first use per spelling per held-out page.
We chose other pages for this check because a repeated mention in an article can
refer to something else. For instance, a film article can name a novel with the
same title. Select up to 32 pages per spelling by increasing first ten hex
digits of SHA-256 of the folded spelling, slash and page ID. The readers see up
to 16 tokens on each side, including the answer, with the marked spelling
capitalized consistently. The [prediction rules](study.py) see at most six
positions on each side and **never see +1**. Apart from the direct overlap
comparison, remove any repeated name and any origin from either description from
the voting positions. These removals preserve the coordinates.

For each remaining word, compare how often it occupied that signed position as a
fraction of all observations in each group. Give one vote to the larger
fraction, none for equality. Prefer the group with more votes. The comparison
ties when a group has no observations. For a reflection, read position $-d$ in
place of $d$. For the unordered comparison add counts over all twelve positions
before comparing. We also tried summing over just the six positions on the same
side, or on the opposite side. The direct comparison counts distinct shared
origins in the visible context.

### Independent readings

Two fresh AI readers per excerpt assigned A, B, another reading or unclear. They
worked separately without predictions, in panels of twelve spellings each, using
the same underlying model. Their agreements can include shared mistakes. A
personal name had to play the indicated role. Place names and titles counted
only where the marked part retained the proposed meaning. A medal rank did not
count as the metal.

- For the [test readings](test.tsv) the readers had brief glosses. They agreed
  on 448 A or B, 268 other and five unclear, with 18 disagreements out of 739.
  Both examples counted as snakes for `Python` were the mythological serpent.
  This illustrates how a gloss can be broader than the article.
- For the [repeat](dev.tsv) they instead saw the actual openings, with the same
  comparisons on other articles. They agreed on 365 A or B, 312 other and 17
  unclear, with 28 disagreements out of 722. We used development pages for this
  check after seeing the first results. Aggregate development word-recovery
  scores had already informed the choice of local origins.

Keep spellings with both A and B represented by definite agreements. Average
within each reading, then equally across readings and spellings. A tie earns
half. Exactly 336 uses of 17 spellings qualify on test, and 323 uses of 20
spellings on the repeat. Some readings have just one observation. Pages can
contribute to multiple spellings.

| How we compared the positions | Same Mass, test | Repeat | Other Masses, test | Repeat |
| ----------------------------- | --------------: | -----: | -----------------: | -----: |
| Direct overlap with opening   |          55.72% | 54.53% |                  — |      — |
| Signed                        |          67.71% | 69.63% |             61.95% | 70.20% |
| Reflected                     |          61.84% | 65.15% |             58.31% | 50.79% |
| Signed, prefix alone          |          70.29% | 65.92% |             64.99% | 67.85% |
| Unordered                     |          73.39% | 76.82% |             70.83% | 67.18% |
| Same side                     |          71.69% | 78.40% |             73.30% | 71.79% |
| Opposite side                 |          66.18% | 76.24% |             66.47% | 67.19% |

Exact positions often beat reflection. Allowing movement within a side or
anywhere nearby also provides more witnesses. Even reversing the sides can leave
substantial information about the subject. The side comparisons were introduced
after looking at the first test scores.

### Could the answer just repeat the introduction?

In the rows labeled **no echo**, the visible positions contain none of the
retained origins, alphabetic qualifier words or the name itself. Direct overlap
always ties. **New** also requires both visible neighbors in `L name ___ R` and
no training occurrence of that pattern with any token in the gap. Reapply the
two-reading requirement separately in each subset. The case check groups uses by
the original, exactly spelled Mass while still hiding that case from prediction.
We also checked pairs where both articles have a parenthetical qualifier and
spellings with at least three uses per reading. Each percentage pair gives test
first and repeat second.

| Subset                                  | Test uses | Repeat uses | Same signed, test / repeat | Same unordered |   Other signed |
| --------------------------------------- | --------: | ----------: | -------------------------: | -------------: | -------------: |
| Same original case                      |       233 |         252 |             67.36 / 69.08% | 72.97 / 75.07% | 62.18 / 72.03% |
| Both titles qualified                   |       157 |         167 |             65.63 / 68.77% | 71.69 / 73.32% | 57.24 / 70.07% |
| At least three per reading              |       223 |         178 |             71.60 / 73.09% | 72.91 / 78.52% | 63.06 / 66.78% |
| No echo                                 |       277 |         274 |             67.26 / 68.70% | 72.96 / 75.53% | 63.78 / 68.35% |
| No echo and new                         |        66 |          78 |             62.02 / 66.74% | 72.58 / 76.17% | 61.35 / 59.04% |
| No echo, erase qualifiers from openings |       277 |         274 |             63.70 / 66.70% | 65.59 / 71.05% | 64.94 / 61.49% |

The last row is an exploratory intervention. Remove the words of both qualifiers
from both selected descriptions, including any affected pairs, while keeping the
original query exclusions. Rebuild the observations. This can remove all support
for one reading. For example, the programming description of `Java` loses both
`programming` and `language`. The signed Same Mass comparison went from 18 to 91
ties among the 277 test uses.

## Read the positions back to write a word

Given two prompts about the same spelling, one per agreed reading, assign two
supplied alphabetic followers to them. Require distinct followers and distinct
preceding words. Compare the A minus B vote margins for the two prompts. Compare
the A minus B shares of observations showing each follower at +1. Give the word
with the greater preference for A to the prompt with the greater preference for
A. Either comparison can tie. With the readings given, the first comparison is
supplied. Direct counts compare the two possible sums of observed `L name word`
counts.

| Assignment rule              | Test, 321 pairs | Repeat, 245 pairs |
| ---------------------------- | --------------: | ----------------: |
| Direct counts                |          78.12% |            71.83% |
| Same Mass, signed            |          66.06% |            73.35% |
| Same Mass, prefix alone      |          67.53% |            69.01% |
| Same Mass, readings given    |          69.34% |            67.95% |
| Other Masses, signed         |          66.61% |            63.00% |
| Other Masses, readings given |          77.30% |            62.09% |

Pairs reuse excerpts. Average equally over 15 test spellings and 16 repeat
spellings. Only 24 and 15 pairs respectively have all four possible triples
absent from training. On those, direct counts always tie. Other Masses signed
earned 14.5 and 11.5 points before averaging over spellings.

### Without supplied answers

Take **every** first use per spelling per held-out page with an alphabetic token
at +1, including readings outside our two choices. Give a correct word among $k$
tied leaders $1/k$ credit. Average within each spelling, then equally across
all 24. Local matching counts words at +1 with both `L` at −1 and `R` at +2. If
no alphabetic candidate survives, sum the two individual counts. If neither
helps, use all +1 counts in the chosen group.

| Observations used                        | Test, 4,295 | Repeat, 4,387 | New test, 1,071 | New repeat, 1,037 |
| ---------------------------------------- | ----------: | ------------: | --------------: | ----------------: |
| All, ignore L and R                      |      17.43% |        18.46% |          14.46% |            14.33% |
| All, local matching                      |      47.24% |        49.17% |          29.80% |            31.37% |
| Same Mass, pool both assigned groups     |      36.74% |        39.77% |          25.03% |            28.17% |
| Same Mass, choose by signed positions    |      34.94% |        38.30% |          22.50% |            26.10% |
| Same Mass, exchange the choice           |      24.63% |        27.94% |          18.58% |            20.73% |
| Other Masses, pool both groups           |      13.42% |        14.31% |          17.38% |            16.51% |
| Other Masses, choose by signed positions |      12.98% |        13.09% |          16.96% |            14.63% |

Tied choices use both groups. For test row 14628,
`William Charles Langdon Brown ___ a British banker of the`, the surname group
gives **`was`**, the actual next word. Pooling gives `with` and using all
observations gives `is`. Training never supplied `Langdon Brown ___ a`. But
choosing one group improved on pooling in just 112 of 4,295 cases and hurt
in 167. Breaking ties in the all-observations answer by +1 counts from the
inferred group scored 47.05%.

On test row 69320, `fuming it with mercury ___`, both sets of signed positions
correctly preferred the element. With the rest of the visible context, local
matching in the element group gave **`records`**. The author wrote `vapor`. An
observation assigned by a distant word can itself have the wrong reading.

### If the word never followed the name

On 196 test gaps the original adjacency never occurred in training, even
including the titles' own articles. Just 14 answers occurred at +1 around the
alternative names. Local matching on those names recovered **none**.

After seeing this failure we [changed the origin](shift.py), as in the
`python tool` example. Take the longest Collection of one to three tokens
starting at +2 with any eligible alphabetic predecessor. Use up to 10,000 evenly
spaced observations in index order. Prefer any predecessor also seen within six
places of the name, then greater count before the Collection, then greater
nearby count. Compare using all name occurrences, the assigned groups pooled or
just the inferred group. As a separate task explicitly require a **new**
adjacency by excluding all known followers before choosing the Collection. These
are total points including fractional ties, with no averaging by spelling.

| Evidence                     | Test / 196 | Repeat / 211 | Require new, test / 196 | Require new, repeat / 211 |
| ---------------------------- | ---------: | -----------: | ----------------------: | ------------------------: |
| Answer among candidates      |         44 |           48 |                      46 |                        52 |
| Right Collection alone       |       5.75 |            7 |                   12.32 |                     11.83 |
| All nearby observations      |          7 |            6 |                      14 |                        10 |
| Assigned observations pooled |          5 |            6 |                       8 |                        11 |
| Inferred reading             |          4 |            7 |                       8 |                        12 |
| Exchange the choice          |          2 |            5 |                       8 |                       7.5 |

The new origin made some exact completions possible. The comparison gives little
reason to prefer a single inferred reading when writing freely. A different word
can be sensible, and correct recovery can reuse a familiar phrase. No one judged
the resulting prose for coherence.

## Which spellings benefited from ignoring order?

We checked the same decisions again after seeing these results. In nine spelling
pairs at least one supplied title has the qualifier `given name` or `surname`.
For example, `Brown` could be a colour or a surname. These pairs contributed
3,344 of the 4,295 test gaps. We therefore separated them from the other fifteen
pairs. The distinction enters only the report.

First take the **no echo** judgments, again requiring both readings per spelling
and giving each reading and spelling equal weight. Both columns use observations
of the same Mass.

| Titles                   | Set    | Spellings | Uses | Signed | Unordered |
| ------------------------ | ------ | --------: | ---: | -----: | --------: |
| Includes a personal name | Test   |         6 |  109 | 60.47% |    60.87% |
| Includes a personal name | Repeat |         7 |   88 | 65.82% |    66.49% |
| Other titles             | Test   |        11 |  168 | 70.96% |    79.56% |
| Other titles             | Repeat |        13 |  186 | 70.26% |    80.41% |

The overall advantage of ignoring order came mostly from the second group. Some
readings there had only one judged example. This exploratory split uses the same
short list of spellings in both sets.

Now take **all** alphabetic gaps, again giving equal weight to each spelling. In
both groups, matching local positions among all observations recovered more
original words than choosing one reading. Even using the unordered choice made
little difference to the test completions.

| Titles                   | Set    |  Gaps | All, local | Assigned groups pooled | Choose by signed | Choose by unordered |
| ------------------------ | ------ | ----: | ---------: | ---------------------: | ---------------: | ------------------: |
| Includes a personal name | Test   | 3,344 |     46.87% |                 35.16% |           33.34% |              33.51% |
| Includes a personal name | Repeat | 3,394 |     47.80% |                 35.91% |           34.55% |              34.51% |
| Other titles             | Test   |   951 |     47.46% |                 37.69% |           35.89% |              35.97% |
| Other titles             | Repeat |   993 |     49.99% |                 42.09% |           40.55% |              41.58% |

## Reproduce

Prepare the [Structured corpus](../corpus/README.md) first. The shared index
needs a C++20 compiler and about 4.6 GiB of disk. Skip its build if it already
exists. From the repository root run the following commands.

```sh
python3 -m ai.training.completion.build_large structured
python3 -m ai.training.homographs.panel
python3 -m ai.training.homographs.study test
python3 -m ai.training.homographs.study dev
python3 -m ai.training.homographs.study test --redact
python3 -m ai.training.homographs.study dev --redact
python3 -m ai.training.homographs.shift
python3 -m ai.training.homographs.ask 'The CSO Classifier is an open-source python ___ for automatically annotating documents with' 'William Charles Langdon Brown ___ a British banker of the'
python3 -m unittest ai.training.homographs.test_study
```

The question command accepts space-separated tokens with the blank immediately
after any of the 24 names. The study verifies keys against the archived
judgments and saves the per-use decisions, tied answers and alternative names
under `tmp/symbols/homographs/`. Split output lines on tabs, treating quotation
marks literally. The archived judgment columns are key, reader one and reader
two. Unit tests use a small fixture without downloads.
