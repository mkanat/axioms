# What did moving the opening change?

The [single-occurrence comparison](../README.md) lets a single long match supply
a continuation. A second rule can use
[separated Collections](../../../../symbols.md#alignment-of-collections)
instead. It can also treat a training name's return as a position for the
current name X. On test, changing the literal writer's answer gained **3,544**
exact sixes. How many needed the exchange to take place **before** counting
answers?

On the same switches, using aligned sites and putting X into the ordinary
winning example **after** voting gave 2,904 of the gain. Moving X **before**
voting added 765 successes and lost 125. Of the net **640**, **478** came where
only the earlier substitution called for X to return. Treating the return as a
position allowed different names to support a single continuation.

These are retrospective tests on the
[same 2023 Wikipedia introductions](../../../corpus/articles/README.md). The
long matches and all proposed exchanges were fixed before this check. We
[recounted every eligible literal ballot](reproduce.md) and checked the winning
training passages and reported scores independently.

## Where the narrower comparison can still win

The writer sees only words to the left of `|`. Examples are from the November
2023 English Wikipedia by Wikipedia contributors. We restored capitalization for
display and chose these illustrations after checking outcomes.

```text
Mount Pleasant High School is a public high school | located in Mount Pleasant , Texas
        Sachse High School is a public high school | located in Sachse , Texas (
```

[The upper line](https://en.wikipedia.org/?curid=34722135) was a test opening. A
[training lead](https://en.wikipedia.org/?curid=2957961) matched its last
**eight** words, including `Pleasant`, and offered
`located in the Alum Rock district`. Matching just the **seven** words after X
let [Sachse](https://en.wikipedia.org/?curid=4270837) and other training
openings contribute to **219** votes for `located in X , Texas`. That was the
exact answer. The six tokens appeared together in no training paragraph. The
training example also puts a limit on this result. The selection supplied Texas
along with the other surrounding words. It does not show independent knowledge
of the state.

In
[Richards Independent School District](https://en.wikipedia.org/?curid=6167749),
**392** votes gave `based in Richards , Texas (`. The literal match gave the
author's `based in the unincorporated community of`. Richards comes later. A
genuine return at the wrong position can look plausible and lose the entire six.

## Compare the lengths before checking the author

Call the literal suffix length W. Write the opening as `X P`. L counts disjoint
matching positions at both ends of P in the
[aligned observations](../../structure/README.md). X contributes no positions to
L. **One** chooses a literal continuation at W. **Move** votes on the aligned
observations with the initial phrase represented by positions whenever it
recurs. A winning answer can leave X out entirely.

| Test cuts with six real positions ahead |    Cuts |    One |   Move |  Gain |  Loss |
| --------------------------------------- | ------: | -----: | -----: | ----: | ----: |
| L > W, no return                        | 140,658 |  9,000 | 10,490 | 2,770 | 1,280 |
| L > W, return                           |   9,623 |    205 |  1,168 | 1,048 |    85 |
| L = W, return                           |   5,509 |    103 |  1,147 | 1,122 |    78 |
| L < W, return                           |   1,521 |    131 |    178 |   141 |    94 |
| L = W, no return                        |  55,237 | 11,392 | 11,364 |   261 |   289 |
| L < W, no return                        |  18,453 |  4,182 |  3,242 |   428 | 1,368 |

The [fixed rule](../plan.md) takes Move on the first four rows. Taking it on
every eligible cut would give up 968 of its net gains. At L < W with a return,
the whole improvement is just 47 hits. Page scores favor Move on 55 pages and
One on 52. The Mount Pleasant example belongs to this small group. At L > W with
no return, almost all the gain comes from the choice of literal observations.
For [The Rosenbaum House](https://en.wikipedia.org/?curid=4197636), allowing an
extra comma in a [training opening](https://en.wikipedia.org/?curid=11618211)
retrieved `Frank Lloyd Wright and built for`. A continuous match ending
`house designed by architect` gave another name.

An exact P in the aligned sites guarantees W ≥ L. It cannot explain the gain on
L > W. Even checking article bodies, P was missing on 150,008 of those 150,281
opportunities. Move got 11,652 of these right against 9,197 for One. On the
67,399 eligible cuts with an exact P at an aligned site, the two writers got
15,399 and 14,555 respectively. This last comparison tries Move even where the
fixed rule would keep One.

### Is the precise cutoff reliable?

The simpler rule **L ≥ W** ignores return status. The two rules chose different
sources on 56,758 test cuts and wrote different replies on only 12,326. The
primary rule gained 430 and lost 355. Counting net gains by page, 228 favored
the primary rule and 224 favored the simpler rule. The first source disagreement
on each page gave 112 wins and 109 losses. The first different reply on each
page gave 198 and 185.

On development, the primary rule gained 143 on reference sixes absent from all
training paragraphs and 47 on familiar ones. On test it gained 94 on absent
sixes and lost 19 on familiar ones. The latter change of direction and the near
tie in pages give little reason to insist on the precise cutoff.

## What changes inside one vote?

**After** takes the first training site supporting the literal winner. If the
opening returned there, substitute X at the actual location. Move does the
substitution symbolically in every training proposal before the vote. The same
underlying observations enter both counts. Their winning sites can differ.

| On the 157,311 switches with six available |    Cuts |  After |   Move | Only Move | Only After |
| ------------------------------------------ | ------: | -----: | -----: | --------: | ---------: |
| Neither site returns its opening           | 140,564 | 10,487 | 10,488 |         1 |          0 |
| Only After returns it                      |      94 |      2 |      2 |         1 |          1 |
| Only Move returns it                       |   5,572 |    106 |    584 |       570 |         92 |
| Both, different positions                  |     358 |      4 |     88 |        88 |          4 |
| Both, same position                        |  10,723 |  1,744 |  1,821 |       105 |         28 |

Even when neither winning site repeats the opening, the other proposals can
change the winner. If both sites return X in the same position, the differences
concern the surrounding words.

These switches depend on whether Move would return X. Counting **every eligible
cut** before imposing that selection gives Move 780 gains and 128 losses against
After. Removing all ties in the two aligned votes and One leaves 105,546
eligible cuts. One got 22,690, After 23,341 and Move 23,576. Alternatively,
resolving ties for One by the last supporting occurrence throughout the switch
sample raises One from 9,439 to 9,499 against Move's 12,983. Changing the tie
order only for One is a sensitivity check.

## One chance per page

Mark each first opportunity **before** requiring six positions ahead. The
literal column below uses the same aligned observations as Move and After,
retaining the training words. Each row selects different openings. The first row
tries all the aligned methods even when the fixed policy would keep One.

| First on a test page    |  Pages |   One | Literal | After |  Move |
| ----------------------- | -----: | ----: | ------: | ----: | ----: |
| Eligible alignment      | 35,011 | 3,229 |   3,143 | 3,219 | 3,306 |
| Switch                  | 26,461 | 1,296 |   1,482 | 1,729 | 1,898 |
| Proposed return by Move |  6,504 |   172 |     121 |   469 |   668 |

On the first switch, Move beat After on 207 pages and lost on 38. On the first
eligible cut the difference between Move and One is much smaller, with 543 wins
and 466 losses.

## New answers and new proposals

A new six here occurs in **no paragraph** among 3,559,279,376 training tokens,
folding case and retaining punctuation. There are two different questions.

- **Starting from the author**, 118,964 eligible openings had a continuation
  whose next six tokens had never occurred together. Move recovered 1,834, all
  distinct, against 1,238 for After. Every one of those Move hits was at a
  switch. Screening out introductions found wholly or in runs of at least 32
  positions in training leaves 1,639 such hits on 598 pages.
- **Starting from the writer**, Move issued 15,785 new sixes and got 1,834 right
  (11.62%). After issued 10,744 and got 1,238 right (11.52%). These include
  misses where the author stopped earlier. Requiring six positions in the
  reference gives 1,834 of 14,762 (12.42%) and 1,238 of 9,859 (12.56%). Issuing
  more new proposals explains much of the gain in total matches.

On 9,704 switches both wrote the same new six, matching 1,218 times. On **809**
they wrote **different** new sixes. Move got **136** of those right against
**17** for After. On 5,272 only Move wrote a new six and matched 480 times. On
231 only After did and matched three times. These comparisons use the same rule
for when to switch.

On development, Move recovered more new sixes too, but a smaller fraction of its
new replies matched (1,935 of 16,113, or 12.01%, against 1,413 of 10,914, or
12.95%). Where both wrote new and different sixes, the advantage persisted with
113 against 20 on 797 cuts. This subset depends on what both writers proposed.

### How many times did X return?

Different cuts can cover the same proposed return. Count a return by page,
absolute start and width of X. Across all 16,653 proposed returns with six
tokens left there were 9,255 such events. Taking the **first** cut of each event
gave 855 exact matches against 220 for One and 613 for After. Of 6,476 first
cuts with a new reference, 617 matched, all distinct.

Allowing **any** cut at the same event gives more chances. The 1,834 new
successes came from **696** of the 6,831 events with at least one new reference.
Ignoring width leaves 694 different successful locations on 659 pages. The
winners used 659 distinct X strings. Counting the first supporting site of each
winner gives 676 different training pages. Of the 696 events, 235 accounted for
just one success each and 63 supplied six each. The result is far more
concentrated than the count of distinct strings suggests.

| Shape of X in a new exact answer                 | Test hits |
| ------------------------------------------------ | --------: |
| Only part of X fits                              |        69 |
| X fits in full and occurred in training          |     1,695 |
| X fits, unseen combination of familiar spellings |        20 |
| X fits, includes a previously unseen spelling    |        50 |

Of the 1,765 complete returns, 782 also lacked a training occurrence of P.
Requiring room for another position **after** X, excluding long overlaps and
still requiring P and the reference to be absent leaves 551 successes on 5,227
cuts, with 244 successful return events. Also requiring X to be absent leaves
**15 on 332 cuts** across just **eight** successful events on eight pages. After
got 11 of these 332.

The screen for a new reference uses the author's answer. A check using only the
prompt and training evidence is to require that both X and P be absent, leaving
room for at least one more position after X. Without either the overlap or
reference screen, this gave 26 exact hits among 417 cuts against 22 for After
and three for One. Move gained four over After on just two pages.

For one of the eight, the test prompt began
`Greekstore ( also , Greek Store ) is an unincorporated community in Placer County`.
The writer used four votes. Its first supporting
[training lead](https://en.wikipedia.org/?curid=32308527) returned the two-word
`Blue Canyon`. Substituting one word freed another position at the right. The
result `, California . Greekstore is located` agreed with
[the author](https://en.wikipedia.org/?curid=32350934). One supplied
`, California . the Emigrant Gap`. The new spelling was visible in the opening,
including a spaced version. These counts measure positions and exact agreement.
They cannot establish that the writer understood the place.

See the [reproduction and table guide](reproduce.md),
[development counts](dev.txt) and [test counts](test.txt). All selections beyond
the [parent comparison](../plan.md) are descriptive. Related pages and adjacent
cuts are dependent.
