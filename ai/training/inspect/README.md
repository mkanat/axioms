# See which rows support a word

Try changing the origins in the
[paper's six rows](../../symbols.md#a-multi-sentence-matrix), then remove one
observation. An origin can tell you that a candidate has occupied a particular
position. Even if every origin agrees, each may be talking about a different
occurrence.

From the repository root run

```sh
python3 -m ai.training.inspect.run
```

Open the printed file URL for `tmp/symbols/inspect/index.html`. It runs offline.
The paper and a text editor work with no downloads. To include the two small
[English corpora](../corpus/README.md), run
`python3 -m ai.training.corpus.prepare` first, then rebuild the page. The page
will contain copies of those training texts and document IDs. Keep that version
local. To build the small `paper.html` without them use
`python3 -m ai.training.inspect.run --paper-only`.

## Try changing a position

- **Paper · Horse.** The initial origins give `cold` and `wooden` among the four
  choices. Add `fence` by clicking it. Only `wooden` remains. In the aligned
  observations below, hide row #4. No choice survives. Restore the row and
  change the origin of the displayed matrix to the period. The counts above stay
  fixed when only the display changes.
- **Brown · Club** and **Brown · Bounds.** Choose **Neighbors**. Five words can
  fill `will ___ formally` according to separate columns. Only `be` has both
  positions at once. Three can fill `out ___ bounds`. Only `of` has both
  positions at once. Choose **All visible**. The extra origins leave a single
  word in each case, `be` and `the`. Neither word occupies all four positions
  together in training. **Reveal original** shows why the second answer fails.
  These are the two [development cases](../mobility/README.md) that motivated
  the comparison.
- **Brown · Horse.** Look at the different witnesses for `a`, including the
  uppercase A at +1 from `the`. Turn on **Match case** to separate the Masses.
- **Books · As fast as.** Here the unknown is the next word. The two occurrences
  of `as` provide different constraints, +4 and +2. With all four origins 39
  words pass the individual columns. Only `please` and `can` have all four
  positions together, in rows 32347 and 35651 of _The Parent's Assistant_. Clear
  both instances of `as`. A third word, `left`, now fits both remaining
  positions. Its witness in row 31278 reads `box shut fast when you left it`.
  The held-out prompt comes from Books development mask 82 with the following
  punctuation hidden. We chose it after looking for informative cases.

Use **Edit prompt** to enter any prefix or gap with one `___` separated by
spaces. For your own observations, set **Training rows** to **Your text**. Write
one row per line. A row can be a phrase, sentence or any other unit. Use spaces
between Masses, including punctuation. Start and End denote positions
immediately outside the row, distinct from any word you type. The browser does
not save edits.

## Reading the evidence

With the blank at $i$ and a chosen origin at $j$, test the signed position
$i-j$. A positive sign means the candidate follows the origin. Click a word in
the candidate table to see the first occurrence supporting all selected origins,
if available. Otherwise the page shows the first witness it finds for each
matched column. **Together** counts positions where every selected origin
agrees. Even two observations in a single row need not agree on the same
position. For example, in `x a z a x`, the word `a` has occurred one place after
and one place before `x`. Neither occurrence fills `x ___ x`.

Except when restricted to the paper's four choices, the browser lists alphabetic
words observed in at least one requested position. You can search for a spelling
and inspect misses. The order is by number of columns satisfied, then presence
of a joint witness, then spelling. Counts are occurrences. A word at two
positions contributes twice. Every matching position contributes even if the
alignment display is limited to the first 12 occurrences. Hiding a row removes
all its positions. Unchecking **Match case** uses browser lowercase. The
separate Python audit uses Unicode case folding, which can differ for some
writing systems.

## Does requiring a joint witness help?

We replayed the [fixed test masks](../mobility/README.md) with all alphabetic
words eligible and case folded. This is an exploratory comparison on existing
tests. The first rule admits any word witnessed separately relative to each
selected origin. The second requires a joint witness. The third uses the joint
set whenever nonempty and falls back to the separate set otherwise. None of
these methods breaks ties by frequency.

**Retained** counts originals among the proposed words. **Credit** awards $1/k$
if the original is among $k$ proposals, zero otherwise, and averages over all
cases including abstentions. The word counts in the table are for the two
neighbors, one on either side of the gap.

| Source | Rule            | Cases | Nonempty | Retained | Only one | One and right | Credit |
| ------ | --------------- | ----: | -------: | -------: | -------: | ------------: | -----: |
| Brown  | Separate        | 4,908 |    4,300 |    2,223 |      278 |            63 | 4.426% |
| Brown  | Together        | 4,908 |    2,805 |    1,114 |      513 |           165 | 5.673% |
| Brown  | Prefer together | 4,908 |    4,300 |    1,667 |      777 |           221 | 8.774% |
| Books  | Separate        | 3,983 |    3,728 |    2,544 |      107 |            29 | 3.604% |
| Books  | Together        | 3,983 |    2,895 |    1,579 |      416 |           165 | 7.683% |
| Books  | Prefer together | 3,983 |    3,728 |    1,969 |      516 |           189 | 9.750% |

In Brown the preference removed **556 correct possibilities**, yet nearly
doubled credit by eliminating alternatives in other cases. Removing options is
costly when the original word has never occupied both positions together but
another word has. For a different comparison that uses occurrence counts to
select a word, see
[choosing a word](../reciprocity/README.md#can-we-choose-a-word).

A further check uses all available positions within two of the gap. The final
two rows use only the four preceding Masses, hiding the rest and omitting masks
with fewer than four preceding tokens. All three rules have the same denominator
within each row. The joint evidence becomes scarce.

| Source | Visible positions | Cases | Joint set nonempty | Separate credit | Together credit | Prefer together credit |
| ------ | ----------------- | ----: | -----------------: | --------------: | --------------: | ---------------------: |
| Brown  | Radius two        | 4,908 |                400 |          5.261% |          1.193% |                 6.189% |
| Books  | Radius two        | 3,983 |                541 |          5.093% |          3.642% |                 8.422% |
| Brown  | Four before       | 3,782 |                194 |          3.462% |          0.642% |                 3.955% |
| Books  | Four before       | 2,839 |                403 |          2.187% |          1.738% |                 3.684% |

These are single-word choices at positions chosen for an internal blank. They
give no test of when to end a sentence. See
[free completions](../completion/README.md) for continuation with an unknown
length.

## Check the counts

The audit needs prepared Brown and Books files. The tests run without them. With
Node available, the last test compares the browser calculation against
[Python](audit.py) on all 511 nonempty selections of the nine possible origins,
including Start and End, with and without case distinctions. It also checks each
column count against direct alignment by occurrence.

```sh
python3 -m ai.training.inspect.audit
python3 -m unittest ai.training.inspect.test_run
```
