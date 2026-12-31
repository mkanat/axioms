# Learning from demonstrated English restatements

Suppose we start with some evidence about the Meaning of a **whole** Collection.
Can we use it to discover which parts can change, then use those parts to align
other Collections? This is the starting point in
[Alignment by Meaning](../../symbols.md#alignment-by-meaning).

**The clearest transfer was learning where to move a word.** Given a complete
utterance with no place marked, the procedure recovered a direct alternative for
115 of 170 sources where the change of order was new. A follow-up check exposed
a drawback in giving priority to previously observed movements. Removing that
preference gave 130 recoveries with supplied links and 126 from observations of
English alone.

We also recovered several exchanges by using one learned correspondence to
discover another. Most successes involved changes already exemplified somewhere
in the English text. A common position often helped a rewrite read better while
leaving its Meaning wrong.

## What was given

Use the [Tatoeba English partition](../corpus/tatoeba.md) with 1,635,630
training rows. **This experiment supplies 98,475 direct English links in
training.** A link is tentative evidence of related Meaning. All the position
checks can use the English training text without the links. We compare the two
sources of evidence.

Report exact recovery on separate test components. **D** means a direct English
link. **I** means a pair without a direct link whose English rows share
translations in at least two languages. Use the precomputed counts for this
check. Both measures are incomplete and I in particular can lose distinctions. A
miss can be a good revision.

We fold case and retain punctuation. All Tatoeba examples are from the
[contributors](../corpus/tatoeba.md) under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/). We show
excerpts or tokenized text, restoring ordinary spacing for readability.
Contributor links identify original rows. Proposed revisions are our changes.

## Four demonstrations produce one new exchange

First remove identical Masses from Start and End. A pair can leave two different
intervals, even of different lengths. Treat them as a possible local
correspondence.

| Evidence in training                                                                                                                         | What the alignment leaves                     |
| -------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------- |
| Library visits, CM [1588719](https://tatoeba.org/en/sentences/show/1588719) and [1588720](https://tatoeba.org/en/sentences/show/1588720)     | `going` ↔ `to go`                             |
| Bike rides, sundown [1308746](https://tatoeba.org/en/sentences/show/1308746) and CK [2800718](https://tatoeba.org/en/sentences/show/2800718) | `do you fancy going` ↔ `would you like to go` |
| Peaches, CK [240665](https://tatoeba.org/en/sentences/show/240665) and CM [1578554](https://tatoeba.org/en/sentences/show/1578554)           | `like` ↔ `want`                               |
| Food, Dejo [25229](https://tatoeba.org/en/sentences/show/25229) and CK [69619](https://tatoeba.org/en/sentences/show/69619)                  | `do you want` ↔ `would you like`              |

1. Align the ends of the bike questions using the library correspondence. This
   leaves `do you fancy` ↔ `would you like`. Separately, remove `want` ↔ `like`
   from the food questions. The common `you` also drops out, leaving `do` ↔
   `would`.
2. Now use the second result at the start of the first. Remove the common `you`
   again. The remainder is **`fancy` ↔ `like`**.

Mark the word **fancy** in “I don't fancy that idea” by curtisdavid
[1046747](https://tatoeba.org/en/sentences/show/1046747). The only lexical
proposal is **like**, recovering WestofEden
[2698862](https://tatoeba.org/en/sentences/show/2698862) under I. **Without the
mark**, the system changes the speaker from “I” to “we” and misses this answer.
The four demonstrations come from different training components. No supplied
link differed only by that exchange. A search of **unlinked** training rows did
find such a pair.

After [preparing the data](checks.md#reproduce), try both decisions and inspect
the contributing English rows on a single input.

```sh
python3 -m ai.training.demonstrated.compose --trace "I don't [fancy] that idea."
```

## Can we choose a replacement?

Mark the old interval and ask for its replacement. Give the chooser that
interval and its immediate neighbors. It sees no answer list. Test each
reference in both directions. In this table both intervals have one to three
alphabetic words with no identical words, apostrophes or shared two-letter
beginnings or endings across the change. There are 283 distinct unordered
exchanges under D and 1,367 under I.

For the positional check, ask where the proposed replacement has appeared in
ordinary English training rows. Prefer both signed neighbors witnessed together,
then more of them witnessed individually. Resolve ties by earlier discovery,
more supporting examples and then alphabetical order.

| First choice                                                           | D out of 1,394 | I out of 5,068 |
| ---------------------------------------------------------------------- | -------------: | -------------: |
| Most demonstrated exchange                                             |            984 |          1,517 |
| Add the position check                                                 |            997 |          1,880 |
| Reuse linked ends once, with positions                                 |          1,007 |          1,905 |
| Reuse linked ends twice, with positions                                |          1,007 |          1,911 |
| Use a shared literal Mass to expose smaller pairs instead              |          1,003 |          1,932 |
| [Repeated English frames](../rephrase/README.md) alone, with positions |            923 |          2,140 |
| Use those frames if no demonstrated option exists                      |          1,023 |          2,201 |

The gain from checking Mobility is larger than the gain from repeated alignment.
With two passes, giving each distinct exchange equal weight yields 39.52% under
D and 18.96% under I. The counts in the table give frequent exchanges more
weight.

**How new was the change?** When the required difference had no demonstration of
its own, the two passes recovered 14/316 D and 35/2,566 I. Unlinked frames alone
got 49 and 527. When no two training rows differed by exactly that change, the
two passes recovered **0/104 D and 2/574 I**. Those two were opposite directions
of one link.

We also gave a **whole unmarked utterance** and asked the system to choose both
the place and the change. Allowing apostrophes and shared spelling, two passes
recovered 4,306 direct alternatives among 20,399 source IDs and 1,417 indirect
alternatives among 12,369. Only 6,997 and 9,131 sources respectively had a
reference reachable by this kind of edit. Using the original demonstrated
differences alone with the same position check gave 4,316 and 1,417.

## When the rules need one another

Remove **all 5,592** direct demonstrations of the lexical changes tested above,
covering 1,565 distinct exchanges. Also remove other nonidentical links
connected to these by English ID. For this check, work solely from the remaining
links.

- One procedure cuts a wider pair where the same Mass is exposed on both sides.
  A second procedure aligns on earlier linked intervals. Running each twice and
  pooling their results proposes 756 distinct lexical exchanges. Of these, 141
  turn up in the removed demonstrations.
- Let the procedures use one another's discoveries on the next pass. This adds
  **102 proposals**. Five have direct corroboration among the removed examples.
  Missing links cannot tell us whether the other proposals are good.

For instance, sundown [292588](https://tatoeba.org/en/sentences/show/292588) and
CM [451744](https://tatoeba.org/en/sentences/show/451744) supply “he is mad
about football” and “he's crazy about soccer”. The shared `about` exposes
`he is mad` ↔ `he's crazy`. Zifre
[1325](https://tatoeba.org/en/sentences/show/1325) and ulumills
[1148746](https://tatoeba.org/en/sentences/show/1148746) supply `he is` ↔
`he's`. Reusing that alignment leaves `mad` ↔ `crazy`. A removed pair from
BlueLagoon [664251](https://tatoeba.org/en/sentences/show/664251) and sundown
[6176221](https://tatoeba.org/en/sentences/show/6176221) corroborates the
change.

### Trying the same exchange in a different context

Does `mad` still mean `crazy` without `about football`? In CT
[6491721](https://tatoeba.org/en/sentences/show/6491721), “I wonder whether Tom
and Mary are mad”, the rewrite loses an ordinary reading involving anger.

For 101 of the 102 new proposals we could try a revision on development text.
For each, draw three comparison exchanges matched in both lengths and as closely
as possible in word or phrase frequency. Try a random occurrence, then seek the
best supported placement of the **same** change. Exclude revisions already seen
as whole training rows.

Each cell below counts revisions out of 101. Two AI readers independently saw
each original and revision with the method hidden. Use their lower
[grade](../rephrase/reading.md). The arrows go from random to position-selected
context.

| Source of exchange                         | Broken or incoherent | Material change | Shift of nuance | Full preservation |
| ------------------------------------------ | -------------------: | --------------: | --------------: | ----------------: |
| Requiring both procedures                  |              69 → 59 |         15 → 20 |          7 → 11 |           10 → 11 |
| Obtainable separately                      |              56 → 37 |         20 → 27 |          8 → 14 |           17 → 23 |
| Unrestricted cuts outside the combined set |              82 → 77 |         15 → 18 |           3 → 5 |             1 → 1 |
| Original lexical demonstrations            |              46 → 23 |         13 → 26 |         16 → 23 |           26 → 29 |

Choosing the context reduced broken English much more than it increased full
preservation. Even a demonstrated exchange was often wrong in another use. The
readers shared a model and can share errors. They agreed on 658 of 689 distinct
displays. These judgments concern the sampled contexts, including accepted
dialect differences.

## Can we discover where to move a word?

Learn from pairs related by moving one word across one to eight words, leaving
everything else intact. Given an unmarked source, compare possible movements to
observations of that word. Compare both outside neighbors, the first and last
words crossed and how many words were crossed. In the original rule, a
previously observed crossing takes priority over these five comparisons. Break
ties by the number of equally good placements, then by how many different
Collections the word has crossed.

For example, the system moves `off` across `this book` in CK
[56804](https://tatoeba.org/en/sentences/show/56804), obtaining CK
[8338213](https://tatoeba.org/en/sentences/show/8338213). Even the combination
of outside neighbors was new for this mover. Ninety-five observed patterns tied
for best with only two of the five agreements.

The following sources each have a reachable reference. For **every** reachable
reference, no pair of whole English training rows had shown the same change of
order. Take one attempt per source, accepting any of its references.

| What guided the movement                              | D out of 170 | I out of 127 |
| ----------------------------------------------------- | -----------: | -----------: |
| Three new adjacent pairs seen in English              |           12 |           16 |
| Five observations in reverse order                    |           36 |           17 |
| Two outside positions, same priority and tie rules    |          112 |           44 |
| All five observations from demonstrated movements     |          115 |           44 |
| All five from whole English row pairs without links   |           81 |           46 |
| Unlinked, matching observations per mover, five draws |       81–104 |        41–55 |

**A check after seeing these results changed the interpretation.** On these
sources, copying a known crossing can only distract. The unlinked observations
offered one on 71 of the 170 D sources. The supplied links offered one on
just 22. Removing the preference for copying changed the D comparison from 115
versus 81 to **130 versus 126**, and I from 44 versus 46 to **47 versus 52**.
This leaves little evidence that the supplied links themselves give the
advantage on new movements. Signed positions transfer well from either source. A
[retrospective check across 1,419 more examples](checks.md#does-the-copying-effect-recur-across-components)
found much the same pattern.

Only 748 D and 221 I sources had any reachable movement, including previously
seen changes. The original demonstrated rule recovered 629 and 119. Without CK
at either end of the reference, both original rules got 10 of 20 new D
crossings.

Try both movement preferences on the book example.

```sh
python3 -m ai.training.demonstrated.compose --move "I just have to drop this book off."
```

A change of order need not preserve the role of a symbol. Compare CK
[7236284](https://tatoeba.org/en/sentences/show/7236284) and
[7236287](https://tatoeba.org/en/sentences/show/7236287). The word `that` moves
from after `anything` to after `suspect`. This could also be the omission of one
`that` and the insertion of a different one. The exact order alone leaves that
distinction open.

See [the procedures](methods.md) and
[the controls and reproduction commands](checks.md).
