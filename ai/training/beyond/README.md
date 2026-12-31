# Writing two sentences after an opening

**A second sentence can reveal the topic even when the passage fails.** With two
different openings and their second additions alone, two blind readers recovered
the assignment in 19 of 19 eligible pairs for the Length construction. There
were 40 pairs in all. For the same construction only **one of 80 openings** both
passed that test and received two favorable readings of the whole passage. No
method did better on that joint test. A stricter reading rejected even that one
Length passage.

The [follow-up experiment](order.md) tests fresh openings in two word orders.
Giving preference to words seen near the chosen origin revealed the topic in 48
of 55 individual endings where the writer had picked that topic as its origin.
When it had chosen a different word, readers recovered the topic in zero of 15.
Those 70 endings came from 128 openings.

Requiring and ranking separate uses of each piece between periods helped the two
additions read as complete sentences. In 129 attempts at the same lengths this
gained 44 successes and lost eight. A rule carrying a new word from the first
addition into the next often helped those two sentences go together. Both
effects left the hardest problem largely unsolved. **What the opening already
said about the subject matters.**

A [separate check](carry.md) distinguishes repetition from matching word
positions. Under one ranking, requiring the new word gained 14 local connections
and lost 14. Using the positions in the last part of the previous sentence while
excluding that word gained 18 and lost six.

## What belongs to the text and what the reader supplies

Consider this example selected from the later [lead panel](lead.tsv). The first
sentence is the opening. The next two were constructed. Only capitalization and
punctuation spacing have been restored here and below.

> The bell could be heard quite plainly from here. The bell was ringing, and the
> door was opened. The church was crowded, and the signal was given.

The first addition uses the word `bell`. The second still uses it as an origin
in the source paragraphs, leaving the word itself out. Both readers accepted
this passage. Two different readers, shown only the openings for `bell` and
`owl` and the two final sentences, made the intended assignment.

| Words taken together   | Source book | Places from bell to comma | Separate use |
| ---------------------- | ----------- | ------------------------: | ------------ |
| the bell was ringing   | pg55529     |                         3 | pg58395      |
| the door was opened    | pg34402     |                        17 | pg9548       |
| the church was crowded | pg35873     |                        16 | pg43921      |
| the signal was given   | pg1759      |                         2 | pg396        |

The last source describes a gun, a bell and an anchor in a harbor. Both readers
in the stricter review rejected the unexplained signal in a church. Change the
origin to `door`, taken from the first addition, and the final sentence becomes
“The room was dark, and the window was open.” Require the new origin to appear
and it becomes “The door was closed, and the window was open.”

Compare this failure from the original panels.

> The bark of the oak has many uses. He began to bark, and he sprang to his
> feet. The wind was rising, and the game was up.

Both readers found the sentences individually intelligible. The first uses the
wrong Meaning of `bark`. Our rule admits a piece because of one word and allows
the evidence about `oak` to drop out.

## Where the words come from

[Similarity from Symbols](../../symbols.md) asks which positions a Mass can
occupy relative to several origins. Apply that question to Collections long
enough to make short statements. For example, can the words before a comma also
stand between two periods?

1. Work in [PG-19 training paragraphs](../corpus/) with case folded. Try the
   three least frequent known alphabetic words in the opening, in reading order.
   Use the first one that supplies a whole first sentence. Call it $x$. Require
   2,000 to 1,500,000 occurrences so there are witnesses and the word is
   relatively distinctive.
2. Choose the most frequent alphabetic Mass one place after a comma in a sample
   of at most 100,000 comma positions. This gives `and`. Find this two-Mass
   Collection inside positions +1 through +40 from $x$ in one paragraph. Keep up
   to 120,000 occurrences of $x$, counting only the first sampled occurrence per
   paragraph. Both samples take every $k$th indexed position starting with the
   first, using the smallest integer stride that respects the cap. The
   [index](../completion/index.py) groups occurrences by their two preceding
   Masses.
3. Take `A , and` from one book and `, and B` from another. Require `A` to start
   a paragraph or follow a period. Require `B` to end just before a period. In
   the main test require both `. A .` and `. B .` somewhere else, each in a book
   other than the book which supplied that piece. Match the two origins to
   construct `A , and B .` Keep $x$ in A. Construct `C , and D .` from two
   further books. The second sentence uses the last part of the first sentence
   as its previous Collection. No distinctive word from the opening or first
   addition may occur in the second.
4. Each piece has four to eight different alphabetic words with at least 2,000
   uses apiece. For its last word, require at least one in twenty sampled
   periods immediately following the word to close a paragraph (cap 256). This
   helps with abbreviations. Each sentence has 9–17 words. The halves cannot
   share a distinctive word, meaning a word other than the connector used at
   most 1.5 million times in training. Reject a sentence if more than three
   quarters of its tokens occur consecutively in any training row. Omit the
   final period and try both with and without the comma.

**All four pieces are reused verbatim.** The construction changes their
neighbors. It does not supply evidence for writing thirty unfamiliar words one
after another. A period can also occur after a heading or an abbreviation.

### How one proposal wins

The [writer](run.py) counts rows where another distinctive word $v$ occurs one
through forty places after the origin $x$. Rank a possible connection between
their Meanings by

$$
\frac{\max(0,\text{rows}(x,v)-1)}{\text{occurrences}(x)+\text{occurrences}(v)}.
$$

A lone observation gives no preference. The strongest connection to a word other
than the origin in a piece is its score. Repeated nearby use can signal a common
topic or a particular sense, with no guarantee of either. This criterion, the
following choices and the use of paragraph positions extend the paper.

Align two Collections on Start. Give one point for a match in the first column
and one for any match interior to both. Keep up to 32 pieces required to contain
the origin, ordered by alignment with the previous Collection then count of
available comma positions. For the other pieces keep up to 60 per side,
preferring the connection score, count and then alignment. Ties take larger
tuples of first-seen Mass IDs. Use the first available position outside the
books used by the first sentence.

- For a sentence naming its origin, prefer agreement between the two halves,
  then between the previous Collection and the first half, then evidence that
  both halves can stand alone, then the second half's connection score.
- Otherwise prefer agreement between the halves, standalone evidence, the lower
  then higher connection scores, then alignment with the previous Collection.
  Standalone evidence counts books, capped at four per piece, and takes the
  lower count. Remaining ties prefer earlier source positions. Take the first
  proposal passing the reuse check.

## Which origin should persist?

Call the added sentences S1 and S2. Each of the first three rules shares S1. Let
$y$ be the word in B with the greatest connection to $x$ among distinctive words
absent from the opening. Ties take the earliest. Its score may be zero.

| Rule     | What changes                                                                    |
| -------- | ------------------------------------------------------------------------------- |
| Hold     | Keep $x$ as the origin for C and D.                                             |
| Move     | Use $y$ as the origin for C and D.                                              |
| Repeat   | Move and require $y$ in C, the one exception to the ban on distinctive repeats. |
| Position | Hold, dropping the independent use between periods for all four pieces.         |
| Length   | Position with each piece restricted to its corresponding length under Hold.     |
| Copy     | Take two intact adjacent sentences from a single row with $x$ in S1.            |
| Swap     | Keep S1 from Hold and displace S2 among openings.                               |

Repeat uses the same ranking as other sentences that name their origin. In
addition to requiring $y$ it changes C's limit from 60 to 32, prioritizes
matching positions in B and changes the ranking of C and D together. The
original contrast with Move measures the combined effect.

The Position and Copy comparisons also require a viable first sentence under
Hold and use its $x$. Position asks what happens if a piece is accepted at a
single observed Position. Checking another use tests evidence for Mobility.
Dropping this requirement both admits more words and removes the book count from
the ranking. The Length comparison was added after seeing that the requirement
selected shorter pieces. It preserves the lengths and origin while allowing new
choices for all four pieces. The [follow-up](order.md) keeps S1 itself fixed
across methods.

For Copy, require 9–17 words per sentence and at most 18 tokens including
optional commas before each period. Exclude distinctive opening words from S2.
Search up to 120,000 sampled occurrences of $x$. Prefer greater alignment of S1
with the opening, then more shared words, then the earlier occurrence. Copy
permits distinctive repeats between S1 and S2. For Swap, rotate by seven pairs
among written openings, reversing orientation by a hash of the pair. Rotate by
eleven openings among books. A missing donor or recipient gives a missing
output.

### Openings and judges

An early trial of joining pieces at a shared word often gave broken syntax.
After trials on hand-written examples and the development books, the comma rule
produced both sentences for 29 of 30 development openings. Neither later words
from the target paragraph nor reader decisions enter construction.

- Two independent writing agents supplied [one](one.tsv) and [two](two.tsv),
  each 20 pairs of 8–15 word openings. A single early word changes and at least
  four words follow it. Some topics recur across panels.
- The [corpus overlap screen](../corpus/overlap.py) left 59 test books. Of
  82,955 rows, 3,087 started with 8–15 alphabetic words followed by a period. Of
  3,082 distinct openings, 3,048 were absent from training. Pick one per book by
  smallest hash of the row number. This gives 55 more openings and **135
  original openings** in all. The same screen on development left 32 books,
  27,742 rows, 1,509 qualifying distinct openings, 1,499 absent and 30
  represented books. No written opening appeared intact in training either.
- After seeing how often the changed word was ignored, another writer made 20
  more pairs with that word always second and relatively neutral surroundings.
  Report this [lead panel](lead.tsv) separately. Its topics include weather and
  the outdoors, and some had appeared earlier.
- Sixteen reading agents in eight pairs saw 1,170 distinct displays in hash
  order with no method labels. Each saw the opening and both additions. They
  judged five yes/no questions. Can S1 and S2 each stand as grammatical
  intelligible sentences? Does S1 plausibly continue the opening? Does S2
  continue S1 even disregarding the opening? Does the passage work as a whole,
  developing the original situation? They ignored case and spaces around
  punctuation. They were asked to reject invented background, wrong senses,
  fragments, unexplained shifts and contradictions, and give a reason for each
  full pass. Credit requires both readers. They agreed on all five judgments for
  1,051 displays. Identical displays share ratings.
- Two other readers saw 262 distinct assignment questions. They saw the openings
  and the two versions of S2 in separately shuffled order, with S1 hidden. They
  could match, reverse or decline. One specific clue could decide the pair. Both
  had to agree for a match or reversal. They agreed on 253 questions. These are
  agent judgments from a shared model family, with likely shared biases. The
  model never chose the generated words. The [exact instructions](reading.md)
  cover the reading tasks.

### Readability and continuity

All columns count successes out of the original 135 openings, including failures
to write. S1 and S2 are rated separately even when the first sentence is shared.
Both requires two readable additions. The next two columns are local links.
Whole requires every judgment to pass.

| Rule     | Wrote both |  S1 |  S2 | Both | Opening to S1 | S1 to S2 | Whole | Whole by panel, 40 / 40 / 55 |
| -------- | ---------: | --: | --: | ---: | ------------: | -------: | ----: | ---------------------------- |
| Hold     |        129 | 106 | 123 |  103 |            32 |       23 |     7 | 4 / 0 / 3                    |
| Move     |        129 | 108 | 120 |  102 |            32 |       26 |     9 | 3 / 2 / 4                    |
| Repeat   |        124 | 106 | 116 |  100 |            31 |       46 |    11 | 3 / 4 / 4                    |
| Position |        127 |  78 |  96 |   57 |            15 |        9 |     1 | 1 / 0 / 0                    |
| Length   |        129 |  86 | 100 |   67 |            14 |       14 |     3 | 2 / 0 / 1                    |
| Copy     |        129 | 125 | 125 |  122 |            27 |      105 |    21 | 6 / 4 / 11                   |
| Swap     |        123 | 101 | 118 |   97 |            28 |        7 |     3 | 0 / 2 / 1                    |

One opening had no candidate origin and five more had no viable S1. All 129
first sentences supplied a new origin. The Repeat rule cost five further
attempts. On the 124 shared attempts, Repeat gained 34 S1-to-S2 links over Move
and lost 14. It gained seven whole passages and lost five. Moving alone gained
14 links over Hold and lost 11. Even the intact sentences from Copy rarely went
with the opening.

Only 41 of the 55 natural openings had a next token within the row. Hold
reproduced the actual next token in three of those, the next three in zero of 41
and the next nine in zero of 40. Every method missed every three-token and
nine-token continuation. These are very small samples.

### Does the second sentence identify the changed word?

In each original panel the origin differed in 11 of 20 pairs, counting one
missing attempt in the first panel. In only seven pairs per panel did both
versions choose the manipulated word itself. For instance, replacing `wolf` by
`monk` in “At dawn a wolf stood outside the kitchen door” left both additions
unchanged under Hold. They described the dawn, air, sun and rain. Both versions
received two positive whole-passage readings.

Each row below starts from **40 pairs**. Remove missing and identical outputs
and any pair with either changed word anywhere in S2. The next three columns
count the remaining questions. Joint counts individual openings out of **80**
with a successful assignment and two whole-passage passes. A pair can be
assigned by a clue in its other member.

| Rule     | Missing | Same | Literal | Correct | Reversed | Unclear | Joint |
| -------- | ------: | ---: | ------: | ------: | -------: | ------: | ----: |
| Hold     |       1 |   18 |       1 |       9 |        0 |      11 |     1 |
| Move     |       1 |   18 |       1 |       4 |        3 |      13 |     0 |
| Repeat   |       5 |   17 |       0 |       7 |        0 |      11 |     1 |
| Position |       2 |   18 |       1 |      18 |        0 |       1 |     1 |
| Length   |       1 |   18 |       2 |      19 |        0 |       0 |     1 |
| Copy     |       1 |   17 |       1 |      13 |        0 |       8 |     1 |
| Swap     |       2 |   17 |       0 |       1 |        2 |      18 |     0 |

Length obtained 9 of 9 eligible on the first panel and 10 of 10 on the second.
**No original pair had two accepted passages and a correct assignment under any
one rule.** Across all five constructions only three original openings ever
passed jointly, for `coffin`, `flood` and `funeral`. Even those readings can be
generous. The one Length success introduces an unexplained “her”.

> The flood reached the foot of the stairs before help came. The flood had come
> so suddenly, and the waters had closed over her. The sky was clear, and the
> water was dropping down to normal.

### What changes with a conspicuous topic?

On the exploratory lead panel both versions chose the changed word in 13 of 20
pairs. All rules wrote both sentences for all 40 openings. A selected success
under Length illustrates the narrower task.

> The rain had kept us indoors for most of the week. The rain had ceased to
> patter, and the wind had slackened. The leaves were wet, and the clouds were
> dispersing.

| Rule     | Both readable / 40 | S1 to S2 / 40 | Whole / 40 | Correct / eligible pairs | Reversed | Joint / 40 |
| -------- | -----------------: | ------------: | ---------: | -----------------------: | -------: | ---------: |
| Hold     |                 36 |            10 |          7 |                   5 / 17 |        2 |          3 |
| Move     |                 38 |            15 |          7 |                   7 / 18 |        1 |          1 |
| Repeat   |                 37 |            18 |          5 |                   8 / 18 |        0 |          3 |
| Position |                 24 |             8 |          7 |                  17 / 18 |        0 |          7 |
| Length   |                 28 |            12 |         11 |                  17 / 18 |        0 |         10 |
| Copy     |                 38 |            31 |         14 |                  12 / 19 |        3 |          8 |
| Swap     |                 36 |             5 |          2 |                   4 / 16 |        1 |          0 |

Position and Copy each had one correct pair with both passages accepted. The
lead panel changes the subjects and settings along with the position of the key
word. See the [order experiment](order.md) for the same words in two different
orders.

### Can readers do it with just one ending?

Twelve new readers in six pairs [rechecked](recheck.py) the strongest assignment
results. They agreed on 220 of 222 displays. For each method and panel, sort
eligible pairs by a hash and split into alternating halves. Within each half,
rotate pairs of endings by the first nonzero offset that keeps every question
eligible. Reverse the nominal assignments by a hash. Each reader saw one half
intact and the other displaced. Two further sets of readers saw Length endings
singly, one member of each pair per set.

| Test               | Original correct / wrong / unclear | Lead correct / wrong / unclear |
| ------------------ | ---------------------------------- | ------------------------------ |
| Length             | 19 / 0 / 0                         | 18 / 0 / 0                     |
| Length displaced   | 1 / 3 / 15                         | 4 / 4 / 10                     |
| Position           | 17 / 0 / 2                         | 17 / 0 / 1                     |
| Position displaced | 1 / 1 / 17                         | 3 / 2 / 13                     |
| Length one ending  | 30 / 1 / 7                         | 29 / 1 / 6                     |

Even excluding any pair where an ending shares the first four letters of a
changed word, Length had 18 of 18 and 16 of 16 correct. With one ending it had
28 of 36 and 26 of 32. Before that spelling screen, just one of the 38
individual original endings and 11 of the 36 lead endings were both correctly
matched singly and part of an accepted passage. The strength of the evidence for
topic and the weakness for continuity survive separate tests. This controls for
obvious copies and matching by elimination. It does not establish an
understanding of the entire opening.

### What survives stricter reading?

After noticing generous interpretations here and in the [follow-up](order.md),
we mixed all unanimous passes with the same number of other passages in each
study, selecting the others by hash. Twelve fresh readers in six pairs applied
[additional checks](reading.md#additional-review) for grammatical coordination,
clear reference and support for the whole sequence. Each saw at most one passage
per opening. They gave a reason for every reading and agreed on 315 of 328
displays across the studies. In the original and lead panels together, 60 of 108
distinct unanimous passes and zero of 108 other displays received two further
approvals. This extra test keeps all original ratings. A strict pass requires
all four approvals.

| Rule     | Strict / 135 | Strict and assigned / 80 | Lead strict / 40 | Lead strict and assigned / 40 |
| -------- | -----------: | -----------------------: | ---------------: | ----------------------------: |
| Hold     |            2 |                        0 |                4 |                             1 |
| Move     |            6 |                        0 |                4 |                             1 |
| Repeat   |            8 |                        1 |                3 |                             2 |
| Position |            0 |                        0 |                2 |                             2 |
| Length   |            0 |                        0 |                4 |                             4 |
| Copy     |           12 |                        1 |               11 |                             6 |
| Swap     |            2 |                        0 |                2 |                             0 |

The rain example survived. The flood passage under Length lost both new readers
because nobody introduced the woman. The only constructed passage to pass
strictly and have the correct assignment on the original written panels also
concerned the flood, this time from Repeat.

> The flood reached the foot of the stairs before help came. The tide was at its
> flood, and the earth was covered with water. The water was deep, and the cold
> was intense.

The repeated `water` here comes from the first addition, making this a weaker
demand than identifying the opening without any distinctive repeat from either
previous sentence.

### How much was copied?

The [audit](audit.py) counts completed outputs only. Words gives the mean number
of alphabetic words across both additions. Run gives the mean fraction of a
sentence body found consecutively in a training paragraph. Pair measures the
same over both sentences with the intervening period. Plain removes
punctuation-only tokens from training and generated text before measuring a
sentence. The last column counts sentence bodies whose two pieces occurred
intact in order somewhere in one training paragraph, possibly with intervening
material.

| Original rule | Outputs | Words |    Run |   Pair |  Plain | Both pieces in one paragraph |
| ------------- | ------: | ----: | -----: | -----: | -----: | ---------------------------: |
| Hold          |     129 | 20.40 | 66.10% | 36.84% | 63.13% |                      5 / 258 |
| Move          |     129 | 20.67 | 66.05% | 36.29% | 63.24% |                     10 / 258 |
| Repeat        |     124 | 21.00 | 65.53% | 36.28% | 62.57% |                      9 / 248 |
| Position      |     127 | 27.68 | 61.72% | 34.24% | 59.02% |                      0 / 254 |
| Length        |     129 | 20.40 | 63.98% | 35.54% | 60.47% |                      2 / 258 |
| Copy          |     129 | 26.07 |   100% |   100% |   100% |                       intact |

Across original and lead constructions there were 1,100 distinct sentence
bodies. After removing punctuation **zero** occurred intact, six exceeded 75%
consecutive reuse and 24 had both pieces somewhere in order in one paragraph. To
verify this over all paragraphs, each half with the common link is already known
to occur. Any longer match must include the link and a word on either side.
Check every occurrence of the link, extending matches both ways within each
paragraph.

All 516 Hold pieces in the original study had a separate use in another book. So
did 67 of 516 under Length and 28 of 508 under Position. Hold had 438
distinctively infrequent words summed across 129 second sentences. Length had
573 at the same lengths. The filter for standalone use changes which words can
be carried, a plausible cost of requiring highly reusable phrases. The four
separate witnesses may overlap other donors and distinct book identifiers cannot
exclude repeated editions.

## How to reproduce the experiment

Prepare [PG-19](../corpus/) first. The first command is only needed if the
[large index](../completion/) has not already been built. The ordinary unit
tests use a small local fixture.

```sh
python3 -m ai.training.completion.build_large pg19
python3 -m ai.training.beyond.run "The bell could be heard quite plainly from here."
python3 -m unittest ai.training.beyond.test_beyond
python3 -m ai.training.beyond.study dev
python3 -m ai.training.beyond.study one
python3 -m ai.training.beyond.study two
python3 -m ai.training.beyond.study test
python3 -m ai.training.beyond.study lead
python3 -m ai.training.beyond.study length
python3 -m ai.training.beyond.score --blind
python3 -m ai.training.beyond.audit
python3 -m ai.training.beyond.score
python3 -m ai.training.beyond.recheck --blind
python3 -m ai.training.beyond.recheck
```

The [study](study.py) writes ledgers under `tmp/symbols/beyond/`. For a
completed output the last two fields give witness positions and maximum
consecutive reuse. Each side of the slash gives comma positions for two pieces
and the starts of their separate uses, or negative ones when those uses were not
required. For a copied passage each side gives the start of a sentence.
Positions index the same integer array as the completion command. The three
reuse lengths cover each body and the pair with its intervening period. The
[scorer](score.py) checks that the blind IDs match the exact displays before
reading the [passage](whole.tsv) and [assignment](match.tsv) ratings. The
[recheck ratings](fresh.tsv) use display IDs computed in the same way. The
[follow-up commands](order.md#reproduction) reproduce the stricter audit for
both studies and check the [additional readings](order-strict.tsv).
