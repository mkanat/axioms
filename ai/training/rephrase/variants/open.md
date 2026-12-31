# What happens when the word to change is also unknown?

This check followed the [comparison of written alternatives](references.md) and
the [readings at a specified word](README.md). We froze a separate
[plan](placement.md) before the new readings and used new sources. Brown
development yielded 4,096 eligible utterances and Books development 4,482. One
or more offers existed for 4,042 and 4,464 respectively.

## Try the whole task

Draw 96 utterances by hash from each corpus, whether or not the rules disagree.
Each rule chooses one word to change in the entire input and supplies a
replacement without an outside cue. An abstention misses. All six versions
abstained on one Brown and two Books inputs.

| Where    | Replacement | Brown strict | Books strict | Brown at least gist | Books at least gist |
| -------- | ----------- | -----------: | -----------: | ------------------: | ------------------: |
| Coverage | Coverage    |           15 |           13 |                  27 |                  26 |
| Coverage | Parallel    |           13 |           14 |                  24 |                  26 |
| Parallel | Parallel    |            9 |           15 |                  24 |                  27 |
| Apart    | Apart       |           18 |           16 |                  31 |                  35 |
| Apart    | Both        |           18 |           17 |                  31 |                  35 |
| Both     | Both        |           20 |           17 |                  33 |                  34 |

These small samples give the scale of the problem. Most proposals lose some part
of the original assertion. Two orders of evidence can give exactly the same
answer, which makes a comparison on a small arbitrary sample difficult.

## Where do the results change?

Consider each step down the first three rows of the table. First give parallel
support a vote in the replacement at the spot chosen by coverage. Then also let
it change the spot. Do the same for the last three rows, where support is
bounded and we charge for joint use. The table below samples the disagreements
at each step separately.

| Starting score | Change in decision | Corpus | Disagreements | Read | Strict before → after | Gained | Lost | At least gist before → after |
| -------------- | ------------------ | ------ | ------------: | ---: | --------------------: | -----: | ---: | ---------------------------: |
| Coverage       | Replacement        | Brown  |           337 |   96 |                 3 → 7 |      7 |    3 |                      46 → 15 |
| Coverage       | Replacement        | Books  |           346 |   96 |               13 → 15 |     11 |    9 |                      31 → 20 |
| Coverage       | Position           | Brown  |         1,022 |   96 |                 9 → 8 |      7 |    8 |                      23 → 26 |
| Coverage       | Position           | Books  |         1,327 |   96 |               13 → 14 |     11 |   10 |                      25 → 27 |
| Apart          | Replacement        | Brown  |           100 |  100 |                8 → 26 |     23 |    5 |                      35 → 40 |
| Apart          | Replacement        | Books  |            74 |   74 |               12 → 29 |     28 |   11 |                      39 → 36 |
| Apart          | Position           | Brown  |           278 |   96 |               18 → 26 |     21 |   13 |                      34 → 46 |
| Apart          | Position           | Books  |           398 |   96 |               23 → 29 |     18 |   12 |                      39 → 47 |

Changing only the replacement at the location selected by Apart was relatively
rare. We tracked **every** disagreement in those two rows. Since the remaining
proposals are identical, the difference for the whole panel under these readings
is known even without reading the rest. There are 35 additional strict passes
out of 8,578 sources. Giving one vote per affected source spelling within each
corpus, the average difference in strict passes among disagreements was +17.1
points across 37 spellings in Brown and +15.1 points across 24 in Books.

Where did the strict improvement come from? Of 51 gains, 35 moved a grade of 2
to a 3. The other 16 replaced seven broken proposals and nine proposals that
changed the meaning. Of 16 losses, 15 fell below grade 2. Among changes that
went neither to nor from 3, ten crossed the grade-2 threshold upward and nine
crossed it downward. So we gained 35 strict passes and only two passages
retaining at least the gist.

The same decisions can recur a great many times. In Books, choosing `large`
instead of `huge` as the replacement for `big` accounted for 14 of the 28 strict
gains in that comparison. Changing the replacement for `happy` from `glad` to
`busy` accounted for seven of the eleven losses. The other four came from
changing `shut` to `close` instead of `closed`.

Moving the edit sometimes helped in this reading even though it hurt direct link
recovery. Giving unbounded parallel evidence a vote in the word itself sharply
reduced preservation of at least the gist in Brown. These judgments distinguish
strict restatement from mere retention of the main idea. Neither tally measures
how often the system writes the specific alternative someone else supplied.

Two readers per display agreed on 1,653 of 1,729 grades. We sampled 879 distinct
sources across these overlapping checks and displayed proposals for the 876 with
offers. Identical proposals share the same grades. None of the displayed outputs
matched a training row after case folding and punctuation removal. The two Books
documents and the repeated spellings limit generalization.
