# Rewriting an utterance before knowing where its words end

Give the program `yannicantakeacabhome`. It finds

```text
y ann ican take acab home
y ann ican take ataxi home
```

It found a useful exchange **inside a badly divided sentence**. Training
contained 19 different complete surroundings in which both `acab` and `ataxi`
fit. Two readers saw the original and the new letters `yannicantakeataxihome`.
Both judged the meaning preserved. The program still had the name in pieces.

This example adapts
[Amastan's 9992486](https://tatoeba.org/en/sentences/show/9992486) from Tatoeba.
Examples here and in the [checks](checks.md) are from the linked contributors
under [CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/). We change
case, punctuation, boundaries and, for generated answers, the indicated text.

## What moved?

We followed [Similarity from Symbols](../../symbols.md) from individual letters
to larger Collections and back. Start with 52,047,800 English letters in
1,635,630 [Tatoeba](../corpus/tatoeba.md) training utterances. Keep the row
boundaries. Use no dictionary or translation links.

1. **Mass.** Align identical letter runs. [Wordspaces](../wordspaces/stream.md)
   looks at the diversity of the positions on either side and repeatedly revises
   the cuts. This gives 12,669,276 proposed units.
2. **Mobility.** Align two complete rows that differ only in one interval of up
   to three units. Keep repeated [exchanges](../rephrase/methods.md). If a pair
   has `n` shared frames and the two sides occur `X` and `Y` times, rank by
   `n / (X + Y − n)`. This favors alternatives whose observed positions often
   coincide. Choose one change anywhere in a new utterance.
3. **Meaning.** Test whether this preserves the original assertion. We have two
   checks, recovery of a separately linked alternative and blind reading of
   proposals where the source has no known link.
4. **Return to Mass.** An exchange can expose a boundary inside a unit. For
   example, `doyou` alternates with `do we` and `would you`. The surviving
   prefix and suffix agree on the division `do you`. We can revise the units and
   relearn the exchanges.

The ranking, cut rules and thresholds are testable choices we made to implement
the paper's ideas. See the [development decisions](plan.md) and
[methods, code and reproduction commands](methods.md). After preparing the data
and inventories, try any string of English letters.

```sh
python3 -m ai.training.unspaced_rewrite.demo yannicantakeacabhome tomisdrivingmecrazy
```

## What came back after erasing spaces?

We wrote one answer per rule for **all 203,203 test inputs** before scoring the
rewrites. In 6,988 cases a directly linked alternative had one to three changed
words on each side. We counted any exact match to such an alternative once per
source. The stricter spelling subset also excludes shared changed words,
punctuation, short spellings, containment as a subsequence and matching first or
last two letters. Both columns of each pair use the same trials. Letters must
match the entire projected answer. Words additionally require all its internal
boundaries.

| Divisions used for learning and writing | Letters / 6,988 | Words / 6,988 | Stricter letters / 1,543 | Stricter words / 1,543 |
| --------------------------------------- | --------------: | ------------: | -----------------------: | ---------------------: |
| Reverse inferred unit lengths           |             265 |             8 |                       40 |                      0 |
| Every three letters                     |           1,106 |             2 |                      264 |                      0 |
| Every four letters                      |             828 |             2 |                      131 |                      0 |
| Every five letters                      |           1,313 |             0 |                      267 |                      0 |
| Supplied boundaries                     |           3,607 |         3,606 |                      256 |                    256 |
| Inferred boundaries                     |       **3,665** |     **1,229** |                      479 |                     83 |
| Supplied, also allow preceding origin   |           4,010 |         4,010 |                      688 |                    688 |
| Inferred, also allow preceding origin   |           3,838 |         1,272 |                  **657** |                **177** |

The bare inferred rule gets **52.45%** of the intended letter strings and
**17.59%** of the full word sequences. Even its letter score depends heavily on
repeated changes. The 3,665 hits span only 102 of 791 distinct letter changes.
Giving each change equal weight over directed pairs yields 9.05%. The
[controls](checks.md) show how contributor, spelling and selection effects
change the picture.

## A shared origin can distinguish two uses

On development, `planningto go` and `planningon going` fit 101 of the same
surroundings. The merged spellings retained a useful constraint. Given the
original cuts, the minimal contrast `to go` versus `on going` shared 293 frames,
but `to go` alone occurred 14,796 times. Including `planning` on both sides gave
157 shared frames in only 519 and 260 uses. The ratio rose from 1.95% to 25.24%.
This suggested allowing the same immediately preceding unit to belong to both
intervals. The example comes from CK's
[6224443](https://tatoeba.org/en/sentences/show/6224443) and
[6224444](https://tatoeba.org/en/sentences/show/6224444).

On test, the ordinary rule changed `tom is` to `tomandmary are` before
`driving me crazy`. The larger interval `me crazy` exchanged for `me nuts`
instead, supported by five frames in 80 and 17 uses. It preserved the subject
and recovered the directly linked answer from
[VirtuOZ's 2579453](https://tatoeba.org/en/sentences/show/2579453) and
[Hybrid's 5776933](https://tatoeba.org/en/sentences/show/5776933).

On the 1,543 stricter cases, the extra origin gained 236 letter matches and lost
58 with inferred boundaries. With supplied boundaries it gained 474 and lost 42.
Much of the apparent advantage of guessing spaces came from what those guesses
happened to group together.

## How often does the assertion survive?

We drew 96 unlinked inputs with five to twelve words before examining their
outputs. Two fresh AI readers per batch saw the source and an unspaced answer
with the method hidden. Both had to grant each property. The
[rubric](reading.md) requires a natural, unambiguous reading with the same
assertion for the strictest grade.

| Choice                             | Grammatical | At least closely related | Same assertion |
| ---------------------------------- | ----------: | -----------------------: | -------------: |
| Most shared frames                 |          73 |                       16 |              1 |
| Proportion of shared positions     |          76 |                       35 |             22 |
| Also allow a preceding origin      |          84 |                       38 |             25 |
| Same rule with supplied boundaries |          84 |                       38 |             25 |

Grammatical substitutions often change the facts. Two shared translations even
linked [adjusting's 490921](https://tatoeba.org/en/sentences/show/490921) to
[sundown's 10708207](https://tatoeba.org/en/sentences/show/10708207). Changing
`you can trust him` to `you can trust her` therefore passed the indirect letter
and word checks. It changes the person being trusted. The large linked scores
should not be read as chances of preserving an arbitrary assertion.

## Can learning go back the other way?

Yes, for some boundaries. Exchange evidence led to 301 further divisions. Of the
27,217 new gaps on test, 17,609 were correct. Whole-word F1 rose from **77.34 to
78.34** and correctly divided rows from **65,179 to 69,975**. But just requiring
both pieces to occur separately and to have been seen next to each other already
gave 78.20. All 3,369 new gaps in `doyou` were right. All 914 new gaps in
`being` were wrong.

With a preceding origin, relearning on the revised training rows took the strict
letter matches **down** from 657 to 622 and full word matches **up** from 177
to 202. Simply adding the new boundaries after writing also got 202. Each route
succeeded on 11 sources the other missed. The improved divisions gave no net
evidence here for better meaning selection.

The [additional checks](checks.md) include a separate split to test evidence
from both ends, a transfer to longer Wikipedia rows, and every major negative
comparison.

In a [follow-up on the errors](edges.md), the proposed **ending** gave a useful
warning. Is it usually a whole unit or a piece of something longer? Checking
this before adding a space raised whole-word F1 from 78.47% to 79.96% on 59
books and from 79.28% to 80.09% on WikiText. We also checked what the new
divisions do to [next-word prediction](edge_next.md).
