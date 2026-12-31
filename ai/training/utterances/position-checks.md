# When can a proposed change be rejected?

The [forward rule](README.md) can change one word on evidence from unrelated
positions. The [paper's final matrix](../../symbols.md) suggests a check. Take
every newly proposed Mass and ask whether it has occurred at the necessary
signed offsets from the others.

This is an exploratory follow-up. We already had the original test results and
blind readings when we asked this question. We used the four-word development
panel to decide which checks to emphasize before applying them to the test
outputs. We also asked whether to use those positions earlier, while choosing
the source.

## Check the positions after changing an ending

Record a signed offset from B to A whenever both occur at distinct positions in
the same simple training row of 4–12 words. Include Start, the final mark and
End as distinct positions. Each offset enters a set. The same position can be
supported in unrelated rows for different pairs. For a proposed ending we check
only pairs that include a changed word. An unsuccessful check restores the
**entire** copied ending.

The development panel gave 7,094 exact endings from the forward rule and 6,008
by copying. Among the checks below, requiring the signed distance from the new
word in the **opening exchange** to each changed word gave 7,099. It kept all
1,142 gains over copying and reduced the losses from 56 to 51. Requiring every
signed relationship gave 6,850. We took the first rule as the most promising for
exact recovery and the second as the strongest proposed test of whether the
output reads well. We also checked absolute distance only, sharing any row,
immediate neighbors, boundaries, and counting conflicts before and after a
change.

The [test program](matrix.py) reads only stored proposals to identify the needed
pairs, then the training text to populate their sets of offsets.

In the [age example](README.md), `he` appears at offsets −10 through −3 and +1
through +8 from `am`. The proposed `he am` requires −1. In another case, `else`
appeared at −1, +4, +5, +7 and +8 from `an`. It never occurred with `story` at
all. That suffices to reject `an else story`, the bad change to
[CK's 3201614](https://tatoeba.org/en/sentences/show/3201614) for
[CK's 314071](https://tatoeba.org/en/sentences/show/314071). But this check also
rejects the [successful family example](controls.md). It never saw `he's` four
places after `family`. The examples here and in the linked study use
[Tatoeba](../corpus/tatoeba.md) under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/).

On the 94,693 test examples, each row compares its decisions with copying. Only
8,187 endings could change.

| Require evidence from                 | Changed | Exact gains | Exact losses | Total exact |
| ------------------------------------- | ------: | ----------: | -----------: | ----------: |
| No further check                      |   8,187 |       1,228 |           63 |       7,048 |
| Changed origin only                   |   8,038 |       1,227 |           61 |       7,049 |
| Immediate neighbors                   |   7,129 |       1,191 |           48 |       7,026 |
| Every other word regardless of offset |   7,159 |       1,142 |           52 |       6,973 |
| Every absolute distance               |   5,778 |         993 |           41 |       6,835 |
| Every signed distance                 |   5,138 |         928 |           38 |       6,773 |

The strictest check prevented 25 losses and also gave up 300 gains. An absent
position can simply be underrepresented. On the original
[40 novel endings](controls.md) both readers judged 25 natural with or without
the strictest check. On the [book prompts](register.md) selected because Tatoeba
projected a change, the check raised that number from 22 to 27. In the
corresponding sample with book training the count fell from 22 to 20.

## Use positions before choosing a source

Keep the strongest opening support, as in the main study. Among sources tied for
that support, apply each one's forward changes to obtain its candidate ending.
Use the new visible word `y` as the origin. For each hidden word and the final
mark, count how often it occurred at that **signed offset** from `y` among
distinct simple training rows. Count pairs of positions. A row can supply the
same offset twice if both words repeat. Prefer the source whose least-supported
position has the highest count. Keep the earliest source on any remaining tie.

This gave 7,896 complete development recoveries. Omitting the final mark from
the minimum gave 7,906. We kept the full version as the main comparison and used
a count just for the first hidden position as a comparison for next-word
recovery. For controls we also removed the sign, reversed offsets to the lexical
words, pooled all positions, counted each Mass with no origin, or chose the
shortest candidate. To hold the original End fixed, we repeated several
comparisons keeping only candidates with the same length and final mark as the
original choice.

In the 94,693 test prompts there were 47,150 ties. These counts include untied
cases and failures to supply a source. “New” counts exact recoveries where the
reference ending was absent as an uninterrupted sequence of words anywhere in
training.

| Resolve ties by                         | Next word | Right length | Exact | Exact ≥3 words | New |
| --------------------------------------- | --------: | -----------: | ----: | -------------: | --: |
| Earlier ID, as before                   |    20,009 |       25,788 | 7,048 |          1,969 | 188 |
| Shortest continuation                   |    19,147 |       27,575 | 7,599 |          1,802 | 151 |
| Every offset attested at least once     |    20,659 |       26,787 | 7,533 |          2,023 | 179 |
| Highest minimum total word frequency    |    20,240 |       26,903 | 7,505 |          1,975 | 162 |
| Highest minimum shared occurrence count |    20,869 |       27,258 | 7,872 |          2,056 | 160 |
| Highest minimum absolute distance count |    20,895 |       27,406 | 7,881 |          2,028 | 161 |
| Highest minimum signed count            |    20,951 |       27,426 | 7,913 |          2,046 | 161 |
| Count only at the first hidden word     |    21,943 |       25,983 | 7,269 |          1,998 | 170 |

The full signed rule changed 23,140 answers, gained 1,535 complete matches and
lost 670. Copying its chosen endings would yield 6,623. Holding the original
length and mark fixed gave 7,262 exact by signed counts and 7,267 by shared
occurrences alone. Although using the origin made a sizable difference compared
with earliest ID, much of the advantage remained without exact positions. The
extra recoveries also included fewer wholly new endings. On the 36,915
[four-word book prompts](register.md), signed counts gave 124 exact, compared
with 107 originally, 130 by shared occurrences and 140 by shortest continuation.

## Can positions tell us when to change the origin again?

Of 285 development proposals altered by [moving the origin](indirect.md),
copying matched one reference, the single change of origin six and moving it
again thirteen. Compare the missing signed relationships for the positions where
those last two proposals differ. Use all other positions as origins, count each
pair once, and prefer the new proposal whenever its missing count does not
increase. That gave seventeen exact answers on development. We chose that check
before collecting new judgments. Requiring a strict decrease gave eleven. We
also tried only neighboring words, absolute distance, and simple cooccurrence.

For the four-word test, use **every** changed proposal. Show copy, single
origin, updated origins and reference separately, without labels, once to each
of two fresh teams. Give the same grade to repeated text. Use the existing
[rubric](rubric.md), count an answer as natural when both give the highest grade
and check the subset with two different known owners at least 100 IDs apart.

Each team had 14 AI readers. They agreed on 1,051 of 1,096 three-way
[judgments](walk-ratings.tsv). Each reader saw at most one version of a prompt.
All share a model and can share errors. Sixteen displays from five prompts had
also appeared in earlier studies. The new teams rated them again. The last
column is the natural count on the subset with separated IDs and different named
owners.

| Choice in the 279 disputed endings          | Exact | Both natural | Natural in subset of 178 |
| ------------------------------------------- | ----: | -----------: | -----------------------: |
| Copy                                        |     1 |          165 |                      109 |
| Forward from the opening                    |     5 |          114 |                       70 |
| Move origin again                           |    14 |          166 |                      103 |
| Move again only with fewer conflicts        |    13 |          152 |                       97 |
| Move again with the same or fewer conflicts |    15 |          173 |                      108 |
| Reference                                   |   279 |          271 |                      171 |

Moving the origin again gained 94 natural readings and lost 42 compared with
forward alone. Compared with copying it gained 53 and lost 52. The stricter test
of fewer conflicts allowed the additional step in just 65 cases. Relative to
forward this gained 39 natural readings and lost one.

What actually changed on that further step? Compare the words in the projected
ending and the updated ending to the original training row. “Added” means it
changed a previously unchanged word. “Restored” means it put back the original
word. “Replaced” means it used a third word.

| Effect of moving again | Cases | Exact gains | Exact losses | Natural gains | Natural losses |
| ---------------------- | ----: | ----------: | -----------: | ------------: | -------------: |
| Added                  |   148 |           4 |            0 |            42 |             29 |
| Restored               |    89 |          10 |            4 |            34 |              8 |
| Replaced               |    29 |           0 |            1 |            14 |              4 |
| More than one of these |    13 |           0 |            0 |             4 |              1 |

The [age example](README.md) is one of four exact gains from adding a new
change. Most of the exact gains **undo** an earlier change. This includes all
three gains with endings absent from training, such as the
[drum example](indirect.md#when-the-new-origin-stops-a-change).

## Let the unmodified ending compete too

After those judgments we tried a third option. In cases where the forward and
recursive answers differ, compare both with the unmodified ending. Check every
pair involving at least one position where any of the three differ. Count
missing signed offsets once per pair, including offsets to Start, the terminal
mark and End. Choose the fewest missing relationships. Break ties in favor of
the recursive ending, then forward, then unmodified.

On the 279 cases this exploratory choice gave 189 jointly natural readings
against 165 by copying, gaining 44 and losing 20. In the owner subset the counts
were 120 against 109. Removing the sign still gave 188 natural readings overall.
This observation prompted the following replication.

### Collect new judgments

The primary comparison is **both readers rate the result natural**, comparing
the three-way choice above against copying. Also examine direct, recursive, and
removing the sign or ignoring distance altogether. Use the same rubric and two
teams of ten fresh readers. The new test concerns the readings. The original
completions and exact-match scores had already been generated.

Start with every Tatoeba test component used at four words. Visit the five-,
six-, seven- and three-word panels in that order. Within each panel take every
case where changing the origin again changes the ending and the component was
absent from every previous panel. We get 69, 25, 14 and 24 cases respectively.
Also take every such change in the four-word [transfer to books](register.md).
Remove a case if any of its four complete displays already appeared in a blind
study here, including prior cases in this replication. This leaves 128 of 132
Tatoeba and 31 of 39 book cases.

The two teams agreed on 611 of 632 three-way [ratings](replication.tsv). Counts
here require both to give the highest grade.

| Ending                                         | Tatoeba, 128 prompts | Books, 31 prompts |
| ---------------------------------------------- | -------------------: | ----------------: |
| Copy                                           |                   73 |                17 |
| Forward                                        |                   54 |                 7 |
| Recursive                                      |                   81 |                15 |
| Three choices, require only shared occurrences |                   79 |                16 |
| Three choices, compare absolute distances      |                   86 |                17 |
| Three choices, compare signed distances        |                   89 |                17 |
| Reference                                      |                  125 |                24 |

Against copying, the signed choice gained 25 natural readings and lost nine on
Tatoeba. It gained and lost three each on books. It got three Tatoeba endings
exactly right and no book endings. The Tatoeba result is encouraging for these
**rare disagreements**. It gives little evidence that the sign itself made a
large difference. All readings were by AI agents from the same model family.

## Try the combined writer

The [interactive command](writer.py) puts three operations together. We tried
this combination after seeing the earlier test results. The readings above used
the original source choices. They do not evaluate this combined writer.

1. Take the one-change source with the most support for its opening. Resolve
   ties by the highest minimum signed count.
2. Compare forward and recursive endings. If they agree, use that ending. If
   they differ, let the original ending compete with both by fewest missing
   signed relationships.
3. With no source, use Nearest with the same 16-token limit.

The command needs the
[original Tatoeba index and forward counts](README.md#try-it). It attempts a row
alignment on openings of 3–11 known tokens. The reported test uses four. The
first two examples are from
[CK's 2044943](https://tatoeba.org/en/sentences/show/2044943) and
[CK's 3515183](https://tatoeba.org/en/sentences/show/3515183).

```sh
python3 -m ai.training.utterances.writer "Tom's family is happy" "Everybody knows who you" "Tom's wife is three" "Mary gave a drum"
```

The change in source selection actually loses the [age example](README.md). The
new choice, [CK's 8382620](https://tatoeba.org/en/sentences/show/8382620), gives
`years older than him.` instead of the actual ending in
[CK's 7736984](https://tatoeba.org/en/sentences/show/7736984). The bad
`an else story` also survives. Both proposals from that source agree so the
writer never asks the matrix to decide between them.

Even when the matrix decides, it can choose the wrong person. In the
[drum example](indirect.md#when-the-new-origin-stops-a-change) from
[CK's 6221808](https://tatoeba.org/en/sentences/show/6221808) and
[CF's 7379858](https://tatoeba.org/en/sentences/show/7379858), `her` was
witnessed three and two places **before** `drum`, never three after. The signed
check found three missing positions for `set to her daughter.`, one for the
exact answer `set to her son.` and none for `set to his son.` It selected that
last one.

| Tatoeba, 94,693 prompts                 | Answered | Next word | Entire | Exact new ending |
| --------------------------------------- | -------: | --------: | -----: | ---------------: |
| Copy the chosen ending                  |   82,513 |    19,744 |  6,623 |                0 |
| Forward                                 |   82,513 |    20,951 |  7,913 |              161 |
| Recursive                               |   82,513 |    20,951 |  7,921 |              160 |
| Decide between all three on differences |   82,513 |    20,953 |  7,921 |              159 |
| Also use Nearest when no source exists  |   94,534 |    22,981 |  8,268 |              159 |
| Nearest alone                           |   94,534 |    23,863 |  4,333 |                2 |

Require even the complete prompt plus reference words to be absent inside every
training row. This leaves 91,836 prompts. The combined writer with fallback
matched 7,702 entire endings there. Requiring just the ending to be absent
leaves 31,386 prompts. Only 159 match, fewer than the original forward
rule's 188. On the 36,915 [book transfer prompts](register.md), the combined
writer with fallback gave 3,854 next words and 190 exact endings. Nearest alone
gave 4,653 and 194. Neither recovered a single ending absent from the training
text.

## Reproduction

Start with the [original study](README.md#reproduce-the-counts), the
[other cut lengths](visible.md#reproduction), the three-word study, and the
[matched comparison](register.md#reproduce) through its judgments. The complete
book training run is optional. The saved ratings cover the four blind studies in
this directory and contain only display hashes and paired scores.

```sh
python3 -m ai.training.utterances.study test --width 3
python3 -m ai.training.utterances.matrix dev
python3 -m ai.training.utterances.matrix test --show 7736984 314071 2044943 7379858
python3 -m ai.training.utterances.matrix blind
for split in dev test books; do
  python3 -m ai.training.utterances.origins "$split"
done
python3 -m ai.training.utterances.walking dev
python3 -m ai.training.utterances.walking test
python3 -m ai.training.utterances.replication report
python3 -m ai.training.utterances.writer --score test
python3 -m ai.training.utterances.writer --score books
```
