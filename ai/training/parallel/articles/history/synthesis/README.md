# An ending that needs two earlier paragraphs

Consider this opening from held-out paragraph 878,675 in the
[Emma Slater article](https://en.wikipedia.org/?curid=40600416).

```text
Season 28 : with celebrity partner : James
```

The program gave the author's next six positions exactly.

```text
Van Der Beek ( average :
```

It combined a three-word extension of `James` with a different paragraph's
continuation. **No paragraph in the preceding 64 contains both `Van` and
`average`**, and neither word occurs in the opening. The sequence
`van der beek average` was absent from all training paragraphs after removing
punctuation and numbers.

| Earlier paragraph | Observed Collection | Immediately following |
| ----------------: | ------------------- | --------------------- |
|           878,674 | John Schneider      | `( average`           |
|           878,643 | John Schneider      | period                |
|           878,645 | James Van Der Beek  | period                |

The first row shares the words immediately before the changing name in the
opening. The second shows the same name moving to a position before a period.
The third shows how far the alternative name extends before that same period.
Changing the origin this way lets the program substitute three positions for one
and then resume the first row.

The frozen rule recovered **16 exact continuations on 283 selected openings in
176 held-out articles**, with 13 of the correct word sequences absent from
training. The best direct copying rule recovered 14. That difference is too
small to establish an overall advantage. There is stronger evidence that the
procedure can construct short stretches from separate rows.

## How the construction works

This is a separate experiment from
[agreement among earlier paragraphs](../README.md). The current prefix can end
in a changed Mass, so a different selection of openings is needed. The method
uses alignment by Mass, changing the origin, the positions of Collections and
their variable internal distances from
[Similarity from Symbols](../../../../../symbols.md).

```text
Earlier A       ... P X U T ...
Earlier R       ...   X U b ...
Earlier S       ...   Y V b ...
Opening         ... P Y |
Continuation            V T ...
```

1. Find an A among the preceding 16 paragraphs with at least three matching
   positions before X and Y, counting Start once. Require the two positions
   immediately before X and Y to be actual tokens.
2. Look across the preceding 64 paragraphs on this page. Find a second
   occurrence of X U in R and an occurrence of Y V in S. Require **every**
   observed X to continue with U and every Y to continue with V. Each extension
   has one to five positions.
3. Align R and S on the same following Mass b, which can be End. A must continue
   with something different from b. Thus the collection can occur in more than
   one setting. R and S can be the same paragraph.
4. Propose V followed by the remainder T from A. Rank possibilities by the
   leading agreement, then the signed positions matched around the two
   Collections, then the similarity of their widths. Resolve remaining ties in a
   fixed order.

A second check makes both word sources indispensable. The first word of V must
be absent from A and the visible prefix. Within the next six positions, a word
from T must be absent from the prefix and every preceding paragraph containing
that first word of V. We check this with case-folded alphabetic tokens. This
rules out assembling the answer from the opening and any one earlier paragraph,
even by arbitrarily rearranging their words.

The **proof length** is the position of the first such word from T. We fix it
before reading the author text. In the example it is five, at `average`.
Reaching that word exactly demonstrates the combination. A mistake after that
point still loses credit for the full ending. The [plan](PLAN.md) specifies the
selection, comparisons, tie rules and diagnostics.

## What happened on held-out articles?

We examined every cut from position 4 through 64 inclusive, allowing the cut to
fall at the end of a paragraph. The 63,625 test articles contained 22,626,278
such openings. Only **507** satisfied the main conditions. The comparison
therefore concerns a small, highly structured subset.

For the main result, remove examples with whole-paragraph overlap or at least 32
consecutive case-folded tokens shared with training in the target or sources.
The filter includes the rows supplying the observed X and Y extensions for
competing combinations. It applies only in evaluation. The remaining 283 cuts
span 280 target paragraphs. Score exact case, punctuation and End, up to six
positions.

| Test panel                        | Openings | Direct | One position | Equal widths | Omit shared boundary | Join |
| --------------------------------- | -------: | -----: | -----------: | -----------: | -------------------: | ---: |
| Main conditions before exclusions |      507 |     46 |           24 |           26 |                   26 |   35 |
| Main after exclusions             |      283 |     14 |           11 |           12 |                   11 |   16 |
| First retained cut per paragraph  |      280 |     14 |           11 |           12 |                   11 |   16 |
| Through the proof length          |      283 |     21 |           26 |           29 |                   29 |   35 |
| Next three when available         |      272 |     29 |           47 |           56 |                   58 |   73 |
| Six text positions before End     |      221 |      3 |            7 |            8 |                    7 |   12 |

**Direct** takes a previous continuation after Y, preferring a long exact suffix
and then support from other occurrences. Replacing whole changed intervals from
that donor's opening gave the same 14 hits in the main comparison. Simply
copying A after X recovered zero, and copying S after Y recovered 13.

**One position** changes only the first token after X. **Equal widths** takes as
many available tokens from S as the length of U before resuming A. **Omit shared
boundary** allows matching only two earlier positions, drops the requirement of
a common b in R and S, and ranks without the right-hand agreement. Each
comparison uses the same held-out openings. The proof-length comparison uses the
same length for every method on a given opening.

The 16 exact outcomes came from 16 paragraphs on 13 pages. Compared with direct
copying, the join gained 16 exact answers and lost 14. Twelve articles improved
and 11 worsened. The page-weighted mean change was +0.10 percentage points.
Removing the single article with the largest gain left a tie. Against the
one-position switch it gained five answers and lost none. All five gains
involved unequal widths and all five word sequences were absent from training.

Only 17 of the 283 reference endings were available among all eligible
proposals. Selection recovered 16 of those. The missing cases usually require a
different proposed continuation. Merely breaking ties differently could add at
most one whole answer here.

### Shorter and longer stretches

The proof lengths ranged from two to six. There were 35 openings of length two,
102 of length three, 56 each of lengths four and five, and 34 of length six. The
join reached both required words in 35 cases and then diverged before the full
horizon in 19 of those. It gained 35 proof-length answers over direct copying
and lost 21. Twenty-four articles improved and 17 worsened.

At a fixed three positions, the gain over direct copying was 59 wins to 15
losses. The gain over the one-position substitution was 27 wins to one loss. A
three-position hit can still be part of the name from S alone. Only the
proof-length and whole-output checks require both origins.

Some useful distinctions from the test articles follow.

| Condition within the main comparison     | Openings | Direct | Join | Join reaches both words |
| ---------------------------------------- | -------: | -----: | ---: | ----------------------: |
| R and S are separate paragraphs          |      240 |     13 |   13 |                      29 |
| R and S are the same paragraph           |       43 |      1 |    3 |                       6 |
| U and V have different widths            |       90 |      5 |    5 |                       8 |
| Four or more earlier matching positions  |      150 |     10 |    9 |                      20 |
| R and S also agree on the preceding Mass |      143 |      8 |   10 |                      18 |

A broader screen kept the two indispensable words but relaxed the earlier
agreement and the shared boundary. On its 5,036 additional overlap-clear
openings, the join recovered **22** and direct copying recovered **124**. The
rule should be used cautiously. Even before applying overlap exclusions on the
main screen, direct copying had more hits.

Development articles guided these choices. On 255 development openings after
exclusions, the join recovered 12 whole endings versus eight by direct copying
and ten by one-position transfer. It reached both required words 34 times versus
18 and 27. The test was measured after freezing the plan. Other investigations
use the same article split.

## What goes wrong?

On the [Denver Pioneers page](https://en.wikipedia.org/?curid=14786334),
paragraph 330,700 ends after naming a player and giving a position. The join
recovered both and appended another player's name from the earlier row. The
direct donor correctly stopped. Knowing how long one component extends does not
guarantee that the remainder of the earlier paragraph carries over.

In the [1997 playoffs article](https://en.wikipedia.org/?curid=17295470),
paragraph 382,351 instead worked well. Aligning team names just before a dash in
two earlier records showed how to turn `Mighty` into `Mighty Ducks of Anaheim`.
The continuation of a different record then supplied `vs . (`. Other successes
also include lists, sports tables, citations and short labels. These are useful
tests of structure in written English. They give little evidence about sustained
narrative.

One failure suggested [a further transfer](retrospective.md) from the
surrounding words. We tested it after inspecting the results. That exploratory
analysis does not change the comparisons above.

## Checking for reuse

The [streaming audit](assess.py) re-created all 7,252 proposed test openings
from earlier paragraphs before reading each current paragraph, then verified the
visible prefix. It checked the two-word requirement on each proposal. The
[training search](seen.py) used the [alphabetic scan](../../words/README.md) on
all 3,559,279,376 token positions. It searched within paragraphs after case
folding and removing every token whose spelling was not wholly alphabetic. It
rechecked every reported match in the original training text.

Of 283 main proposals, 251 word sequences were absent from training, including
**13 of 16 exact answers**. Of the proof-length proposals, 184 were absent,
including 16 of the 35 hits. This check permits all individual words and shorter
fragments to have been observed. It tests whether the complete run of words had
occurred together.

### All sixteen exact examples

The [audit table](test_hits.tsv) lists every full-window hit on the main test
panel, including the source article, the final four visible tokens, the
continuation and the two required words. A, R and S are global paragraph
numbers. The columns x, z and y locate X, X and Y in those paragraphs. These
indices start at zero. The cut is the visible token count, u and v give the two
extension widths, and stop is the proof length. A training row of `-1` means
that the word sequence was absent. Otherwise the table gives the first matching
training paragraph. These English Wikipedia pages also contain titles, names and
text in other languages.

## Try it

This example needs no corpus. The period and comma are separate Masses.

```python
from ai.training.parallel.articles.history.synthesis.construct import predict
from ai.training.parallel.articles.history.synthesis.project import History

h = History()
h.add(0, tuple("Two teams from Blue Finch played today .".split()))
h.add(1, tuple("Try Blue Finch , then Red Apple Tree , together .".split()))
p = predict(h, "1", 2, ("Two", "teams", "from", "Red"))
if p is not None:
    print(" ".join(p.answers["join"]))
```

The continuation is `Apple Tree played today . <paragraph-end>`. The second
paragraph supplies `Apple Tree` and the first supplies `played`.

For the corpus experiment, prepare the
[complete articles](../../../../corpus/articles/README.md), overlap reports and
all four training indices. Run from the repository root. The scan needs a C++20
compiler.

```bash
python3 -m unittest ai.training.parallel.articles.history.synthesis.test_project
sha256sum -c ai/training/parallel/articles/history/synthesis/freeze.sha256
for split in dev test; do
    python3 -m ai.training.parallel.articles.history.synthesis.construct --split "$split"
    python3 -m ai.training.parallel.articles.history.synthesis.seen --split "$split"
    python3 -m ai.training.parallel.articles.history.synthesis.assess --split "$split"
done
python3 -m ai.training.parallel.articles.history.synthesis.examples --split test | cmp - ai/training/parallel/articles/history/synthesis/test_hits.tsv
```

The ignored `tmp/symbols/parallel-articles/history/synthesis/` directory
contains predictions, origins, alternatives and training witnesses. Article
examples use zero-based global test paragraph numbers. The short excerpts are
tokenized and abridged from the November 2023 snapshot by
[English Wikipedia contributors](https://huggingface.co/datasets/wikimedia/wikipedia/tree/main/20231101.en)
under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
