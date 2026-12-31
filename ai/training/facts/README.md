# Can a different word order supply a factual continuation?

Give the procedure `The capital of Cambodia is`. It produces **Phnom Penh** even
when the second pass sees no paragraph containing `capital`. The discovery that
makes this possible is a change of order. WikiText often names the city first,
as in `Y , the capital of X`. The procedure discovers this order by comparing
aligned positions. It then uses those pairs to find _other_ ways the two names
are positioned together.

Of 100 country prompts, exact order supplies **no answers**. The discovered
order plus transfer earns **41⅓ exact answers** with fractional credit on ties.
Many errors are a neighboring country or another prominent city. Changing the
requested relation exposes how little some of these answers depend on the
specific Meaning of `capital`.

A [replay on two larger Wikipedia snapshots](encyclopedia.md) shows how much the
choice of row matters. The same procedure earns 6.12/100 using whole 2026
abstracts and 93/100 after splitting at punctuation. Of those 93 hits, four
match directly, 87 use the discovered order and two need transfer.

## Reproduce it

Prepare [WikiText-103](../corpus/README.md) first. Run from the repository root.
The program streams the training paragraphs. A country run took 33 seconds and
about 345 MiB here. No knowledge base, tags or answer options enter the
analysis.

```sh
python3 -m ai.training.facts.run --prompt "The capital of Cambodia is"
python3 -m ai.training.facts.run --details
python3 -m ai.training.facts.run --states
python3 -m ai.training.facts.run --contrast
python3 -m ai.training.facts.run --states --contrast
python3 -m unittest ai.training.facts.test_run
```

The supplied task is a family of prefixes `The capital of [X] is`. Only X
varies. Brackets select the origin. For an individual prompt the program can
infer it when there is exactly one internal capitalized Collection. The output
is a continuation of one or more words. We supply the assumption that the answer
has the same initial-case pattern as X. The procedure receives no answer length
and no list of acceptable words. It does not parse the question or establish
that X is a country. The final `is` matters to the direct match. The order
search aligns on the words to the left of X.

## How each pass changes the origin

[Similarity from Symbols](../../symbols.md) supplies the ideas of aligning on
Mass, using signed positions relative to several origins, and allowing a
Collection to occupy a position. The following choices turn those ideas into one
experiment.

1. **Start with Mass.** The row is a paragraph. Retain case. Treat a token
   starting with an uppercase letter and up to three following alphabetic tokens
   with uppercase initials as a single position. This lets `Phnom Penh` move as
   one Collection. It can also merge unrelated words or split a name with a
   lowercase word.
2. **Learn the order.** Locate `the capital of` ignoring case and align on each
   capitalized X immediately after it. Find the nearest other capitalized
   Collection on either side, up to eight positions away. Record Y's signed
   displacement and the intervening Masses in their written order. Call this
   combination an interval. Keep the interval witnessed by the most distinct
   pairs after excluding _every_ evaluation subject in the X position. Break
   equal discovery counts by first occurrence. For the country panel this is
   displacement −5 with `, the capital of` between Y and X, from 90 other pairs.
   The state panel gives the same order from 109. This suggests a relation. It
   is fallible even in its examples.
3. **Realign on pairs.** Find the least frequent fixed prompt Mass, here
   `capital`. Set aside every paragraph containing it as a case-folded token. In
   the remaining paragraphs find all intervals of the same 90 pairs. Each pair
   contributes once to each distinct interval. In the country run, 35 pairs
   witnessed `Y , X`, 17 witnessed `Y in X`, and 7 witnessed `X , Y`. Neither
   the comma nor `in` is specified in advance.
4. **Continue the new prefix.** Across those remaining rows consider every
   capitalized Y observed with the query X. Let W be the total number of pair
   witnesses across the distinct matching intervals of X and Y. Let C count
   paragraphs containing both. Let D be the number containing X plus the number
   containing Y. Rank by $(W/D)(C/D)$. Each side of the product asks how much
   supporting evidence there is relative to the amount of text available about
   the two symbols. We use integer ratios so ties are exact. This ranking rule
   is an experimental choice. We selected it after trying multiple ways of
   combining counts on the 90 corpus pairs, holding one subject out at a time,
   before inspecting the independent capital labels.

For Cambodia, zero-based training paragraph 300396 contains
`Phnom Penh in Cambodia`. Paragraph 473246 contains `Phnom Penh , Cambodia`.
Three additional paragraphs repeat the latter interval. Each distinct interval
contributes only once for this candidate. Cambodia occurs in 446 paragraphs and
Phnom Penh in 92, with 37 shared. That gives $W=35+17=52$ and the winning score
$52\cdot37/538^2$. No other country prompt is needed to run a single query. A
standalone prompt excludes just its own X, so it can have more source pairs and
give different counts. In the standalone Cambodia command, co-presence returns
`Cambodian`, reversing the intervals returns `Laos`, and both direct orders
abstain.

## Evidence from the reference panels

[Country prompts](probes.tsv) are a deliberately chosen sample of 100 with 21
space-containing answers. Another agent prepared the labels without looking at
the corpus, using the US Department of State lists for
[2017](https://2009-2017.state.gov/s/inr/rls/4250.htm) and
[2020](https://2017-2021.state.gov/independent-states-in-the-world/).
[State prompts](states.tsv) use all 50 US states with nine space-containing
answers, checked against
[NASA in the 50 States](https://spaceplace.nasa.gov/nasainthe50states/). The
second panel changes the domain. Both use the same training text, which includes
some state pairs examined during development.

Exact credit counts a tie of size $k$ containing the written answer as $1/k$. An
abstention earns zero. No alias, punctuation, or time adjustment is made. For
example, `Port Vila` fails the exact comparison with `Port-Vila`. Three country
names with a lowercase `and` never form a single input Collection. `Georgia` can
refer to more than one place. The country sample is not random and many
historical references have a different answer.

| Rule                                                | Countries answered | Credit / 100 | Multiword / 21 | State credit / 50 |
| --------------------------------------------------- | -----------------: | -----------: | -------------: | ----------------: |
| Direct prompt order                                 |                  0 |            0 |              0 |                 0 |
| Discovered order alone                              |                 20 |          17⅓ |              2 |                 3 |
| Co-presence C/D alone                               |                 97 |            9 |              0 |                 9 |
| Count all local intervals without the learned pairs |                 97 |            4 |              0 |                 7 |
| Match only signed displacement                      |                 97 |           10 |              1 |                10 |
| Reverse the learned interval directions             |                 97 |            7 |              0 |                 6 |
| Use W alone                                         |                 97 |          27¾ |              4 |                 2 |
| Transfer using both ratios                          |                 97 |           32 |              4 |                12 |
| Try direct, then discovered, then transfer          |                 97 |          41⅓ |              5 |                15 |

Direct and discovered rules use all text at prediction time. They count exact
witnesses of the two orders. Only three state prompts have a discovered-order
answer. The intervening rows of the table use the second pass alone, excluding
`capital`. Counting all local intervals replaces W with the number of distinct
intervals of X and Y. Matching only signed displacement collapses each pair’s
intervals to a set of positions and at each position adds the number of seed
interval witnesses there. No interval evidence means abstention. All 50 state
answers and 84 of the country answers have some matching interval in this pass.
Coverage alone leaves a large choice problem.

## Exploratory checks after seeing the country results

How much does the full set of learned intervals contribute? Keep just the most
widely witnessed one, `Y , X`, and retain the same ranking formula. This yields
27 country answers on 96 attempts, compared with 32 when all matching intervals
count. Both versions get 12 states. Some of the transfer comes from a single
recurrent way to write place names.

### Does the reverse order matter?

Drop an interval for X and Y if the _same two names_ were also seen in the other
order with the same intervening Masses. The written order of the intervening
words stays fixed. We tried several ways to use this difference. Removing such
intervals outright changed 22 wrong country answers to right ones, and lost
four. This gives **50/100** on transfer alone, 8/21 multiword. With both direct
rules tried first the result is 54⅓/100. On the subsequent state panel, transfer
moves only from 12 to 14, with four gains and two losses. Trying direct evidence
first moves 15 to 17.

For example, `Austria , Germany` and `Germany , Austria` both occur. The
procedure drops both. `Berlin , Germany` survives and Germany's answer changes
from Austria to Berlin. The same test _loses_ Paris because `France , Paris`
also occurs. This is a cue for separating parallel items from differently placed
ones, with real counterexamples.

### Change the origin to the cue

Take the original transfer result and ask what positions the proposed Y has
occupied relative to `capital` anywhere else in the text. Count distinct nonzero
signed positions within five places, then divide by one plus the number of
non-cue paragraphs containing Y. Multiply the transfer score by this ratio. This
is the `role` rule. We tried dozens of variants after seeing the panels, varying
which positions to keep and how to scale by exposure. Treat all results in this
section as exploratory.

A more stringent check asks whether Y ever occupied the position **away from
X**. The `separate` rule counts a position only if at least one witnessing
paragraph lacks X. The check looks for the case-folded raw tokens of X, even
within a longer capitalized Collection.

| Rule                                | Countries / 100 | Multiword / 21 | States / 50 | Multiword / 9 |
| ----------------------------------- | --------------: | -------------: | ----------: | ------------: |
| Co-presence C/D times role evidence |              49 |              6 |          19 |             4 |
| Transfer                            |              32 |              4 |          12 |             3 |
| Transfer times role evidence        |              59 |              9 |          23 |             6 |
| Require separate role evidence      |              34 |              2 |           5 |             2 |

For Germany, plain transfer chooses Austria. Dropping reversible intervals gives
Berlin. Anchoring on `capital` instead gives Bonn. For France, plain transfer is
right and both changes lose the answer.

Role evidence adds considerable information even to co-presence alone. The extra
origin helps most when the two names and the cue occur in the same paragraph.
Even though the prompt's exact order gives nothing, proximity in another order
can supply very direct evidence. The stronger check eliminates most of the gain.
It can also exclude good answers completely. Of 100 written country answers, 76
survive transfer with role evidence and 56 survive the separate rule. For states
those counts are 42 and 23. A witness in another paragraph can still come from
the same article.

### Are we learning “capital” or just finding a related city?

Change the prefix to `The largest city in [X] is` and repeat discovery. For a
paired comparison, both procedures build the second-pass table on the same text,
excluding every paragraph containing either `capital` or `largest`. This
explains small changes from the single-prompt figures above. We keep scoring
against the **capital** labels under both prompts. This comparison had no
largest-city labels. Identical predictions can be correct under both prompts.

A [later test with both labels](contrast/README.md) uses 55 places whose two
answers differ. In the 2026 abstracts, transfer gave both names correctly for
one place and transfer with role evidence for 19. Holding the role cue fixed
across both questions took that count to zero. A later
[check on repetition](contrast/checks.md#is-it-enough-to-count-repetitions)
counted all qualifying segments near the cue and recovered 37 pairs.

| Country rule                           | Capital prompt hits / 100 | Largest-city prompt hits / 100 | Identical winners among 97 answered by both |
| -------------------------------------- | ------------------------: | -----------------------------: | ------------------------------------------: |
| Transfer                               |                        34 |                             22 |                                          65 |
| Transfer omitting reversible intervals |                        50 |                             45 |                                          70 |
| Transfer with role evidence            |                        59 |                             11 |                                          20 |
| Transfer with separate role evidence   |                        33 |                              7 |                                          21 |

Most country answers survive a change of relation when the procedure relies on
intervals between names alone. Changing the origin to the cue makes the answers
more sensitive to the relation. The advantage for `capital` is partly a matter
of evidence. The other prompt gets only nine pairs for
`Y , the largest city in X`, and `largest` can describe almost anything. With
states held out, the most frequent alternate pattern for the changed question is
simply `X . Y`, from eight pairs. A repeated interval can even reach across a
sentence boundary and describe a different relation entirely.
