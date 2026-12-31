# Two ways to change the origin again

We saw [one exchange predict another](README.md). We tried two further
questions. Can an exchange that we just predicted tell us what changes next? Can
we infer a response even when we skip the direct observation?

These are follow-ups to the four-word test. The primary comparisons and the
first two extensions were fixed on [development](design.md). The forced two-step
and source-owner breakdowns below are exploratory. All Tatoeba excerpts and
adaptations on this page are
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/), with the
sentence IDs and owners linked alongside them.

## Let a predicted change become the origin

Start with the opening exchange `x` → `y`. Each time a following word changes,
make that last change the new origin for later words. If this origin supplies no
majority for the next word, ask the opening again. A decision to stay the same
still counts as a decision. Nothing inferred is entered into the training
observations.

In the [age example](README.md), `my` → `Tom's` first suggests `I` → `he` in 10
of 13 observed positions. The reverse has 10 of 10. `I` → `he` then suggests
`am` → `is` in 167 of 254 positions with 167 of 257 in reverse. These two steps
necessarily use different row pairs. A qualifying training pair can differ at
most twice.

Across the 94,693 questions, changing the origin again gave 7,057 complete
recoveries against 7,048 with one origin. Only **279** outputs changed. The
following table restricts each row to prompts with a matching source under the
indicated training conditions.

| Training      | Test restriction                                  | Prompts | Changed | Gained | Lost |
| ------------- | ------------------------------------------------- | ------: | ------: | -----: | ---: |
| All           | Any                                               |  82,513 |     279 |     14 |    5 |
| All           | Different named owners                            |  50,971 |     178 |     11 |    3 |
| All           | Different named owners and IDs at least 100 apart |  50,794 |     178 |     11 |    3 |
| All except CK | Any                                               |  80,174 |     106 |      6 |    0 |
| All except CK | CK only                                           |  26,054 |      52 |      2 |    0 |

Of those 14 gains, six involved a response never witnessed with the **original**
opening exchange in any of the recorded pairs, even counting single
observations. The [audit](audit.py) found all 14 complete utterances absent from
training. Only three of the endings were also absent. All three came from
undoing a change.

### When the new origin stops a change

Given `Mary gave a drum`, the writer used
[CK's 6221808](https://tatoeba.org/en/sentences/show/6221808),
`Tom gave a drum set to his son.` Changing `Tom` to `Mary` went with changing
`his` to `her` in 2,698 of 2,722 positions. It also went with changing `son` to
`daughter` in nine of fourteen. The first pass proposed `set to her daughter.`
Changing the origin to `his` → `her` kept `son` in eleven of seventeen
positions. This gave `set to her son.`, recovering
[CF's 7379858](https://tatoeba.org/en/sentences/show/7379858). Those four words
in sequence were absent from the training text. Both proposed endings make
sense. No part of the opening says which child received the gift.

```sh
python3 -m ai.training.utterances.run "Mary gave a drum"
```

The same operation can affect the sense of the sentence quite sharply. In
[CK's row 6240246](https://tatoeba.org/en/sentences/show/6240246), the word
`won't` followed `he`. Changing `Tom` to `Mary` led to both `he` → `she` and
`won't` → `will`. Using `he` → `she` as the nearer origin kept `won't`,
recovering [CF's 6415645](https://tatoeba.org/en/sentences/show/6415645).

## Pass through a third Mass

Take an opening change `x` → `y` and a later word `u` with no direct majority.
Look at the pairs of corresponding Masses in other alignments. Each arrow below
must be supported by a repeated majority in **both** directions.

```text
opening    x  →  z  →  y
response   u  →  w  →  v
```

Try every other opening Mass `z`. Use a path only if its response `w` in the
first alignment also supplies the starting point of the second. Each distinct
`z` votes once. Require two or more paths and a strict majority among paths for
the same conclusion `v`. Require the return trip to give `u` by the same
procedure.

### A success and its limits

The prompt in
[Amastan's 11933960](https://tatoeba.org/en/sentences/show/11933960) was
`Vladimir was deeply in`. The source found was
[OsoHombre's 6033706](https://tatoeba.org/en/sentences/show/6033706),
`Layla was deeply in love with Sami.` The following alignments gave
`love with Anna.`

| First exchange | Response     |  Votes | Second exchange  | Response     | Votes |
| -------------- | ------------ | -----: | ---------------- | ------------ | ----: |
| Layla → Tom    | Sami → Mary  | 86/127 | Tom → Vladimir   | Mary → Anna  |   3/3 |
| Layla → Yanni  | Sami → Skura |   9/10 | Yanni → Vladimir | Skura → Anna |   2/2 |

These counts describe repeated naming conventions in this corpus. The program
has no knowledge of whom the people love. It would keep making the same change
if the writer privately intended some other person.

The extension changed 465 endings, gained 14 and lost four. In just 63 of the
465, **every added change** lacked even a single direct witness with the opening
exchange. The Vladimir example was the only exact gain in that subset. All 14
gained endings already occurred somewhere as uninterrupted words. Using an
indirect path after a failed majority often rediscovers a response already
directly observed.

## What if we suppress all direct responses?

On the same test, force the two-step lookup on **every** following word,
including ones that could be answered directly. Skip `z = x` and `z = y`. The
lookup never consults `x` → `y` or its inverse. Its other edges can share source
utterances. This tests the removal of one kind of evidence at response time.

Selecting the source by its opening still uses counts of exchanges between `x`
and `y`. As a control we chose the earliest matching training row without any
use of exchange counts. Both give an ending for 82,513 prompts. The following
table counts complete recoveries on all 94,693 questions.

| Response                                            | Chosen by opening support | Earliest matching row |
| --------------------------------------------------- | ------------------------: | --------------------: |
| Keep the ending                                     |                     5,883 |                 2,320 |
| Direct forward majority                             |                     7,048 |                 2,817 |
| Suppress direct, allow all paths                    |                     6,916 |                 2,710 |
| Only paths with `w = u` or `w = v`                  |                     6,503 |                 2,576 |
| Only paths changing the response twice              |                     6,887 |                 2,691 |
| First step only at selected changes                 |                     6,225 |                 2,496 |
| Last step only at selected changes                  |                     6,526 |                 2,572 |
| Shared middle origin but ignore whether `w` matches |                     6,157 |                 2,443 |

The full indirect rule changed 5,672 supported-source endings. It gained 1,049
and lost 16 against copying. With the earliest source it changed 2,417, gained
399 and lost nine. This is a larger effect than using two steps only to supply
missing information. It shows how much of the **already available** response can
also be reached through other Masses.

The last three controls get to know which positions the full indirect procedure
changed. They choose the most common different response, with ties by first
appearance of the Mass in training. If no replacement is available, keep the
word. First step uses only the responses to `x` → `z` at `u`. Last step uses
only the responses to `z` → `y` at `u`. The last control requires both opening
changes. It counts each possible final word once per middle origin, regardless
of whether the response at that origin matches. All omit the direct opening
exchange.

[Code for the forced test](indirect.py) and [the raw witness audit](audit.py)
run with the [reproduction commands](README.md#reproduce-the-counts).
