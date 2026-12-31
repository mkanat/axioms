# When a second position amounts to reading the answer

These checks followed the [planned comparisons](plan.md). We reopened the
candidate lists to see which reference spellings ever had a chance. We also
looked at the passages supplying positions for some successes and errors.
Neither check changes the [main results](README.md).

## Where a position comes from

Consider `Lansing` near `capital` in the 2026 training abstracts. Michigan had
no direct or discovered-order answer to either request. But page 14815515,
_Lansing Mall_, calls Lansing the state capital and names Michigan. On page
8111588, _Lansing (disambiguation)_, splitting at the first period of an
abbreviation leaves `Lansing is the capital of the U .` in one segment and the
name Michigan in another. That first segment counts as a witness without X. No
whole abstract with Lansing in the tested positions around `capital` omits
Michigan as an exact token.

In the stricter test the answer for Michigan becomes `Sac Bay`. Page 9260019,
_Cul de Sac River_, mentions Grand Cul de Sac Bay south of the capital,
Castries. The lower-case `de` leaves `Sac Bay` as a Collection at position −5
from `capital`. A string can have precisely the requested Mobility under our
test while referring to an unrelated place.

An even clearer case of **one Mass and two Meanings** occurs for Alberta. The
separate-article rule chooses `Nanton` as its capital. Page 21227408, _Canadian
Grain Elevator Discovery Centre_, supplies `Nanton , Alberta`, an instance of
the most common interval `Y , X`. Pages 48389964 and 59973858 supply Nanton at
positions −4 and −3 from `capital`. They describe Nanton in Ghana. Both
observations can be perfectly good evidence for the positions of the written
name. Joining them to infer something about a single place is the mistake.

There is also a loophole in the whole-article check. The three 2026 successes
each had a witness where the final word and apostrophe were joined in one token.
On page 47092255, _Doménica Tabacchi_, `Ecuador's` appears between Guayaquil and
`largest`. Page 60798824, _Almaty Light Rail_, mentions
`Kazakhstan's largest city Almaty`. Page 70298691, _Culture of Auckland_, calls
Auckland `New Zealand's largest city`. None contains the corresponding place as
an exact token sequence. The occurrence of a possessive does not tell us whether
it decided the winner. That requires another intervention.

After removing such possessives, Almaty loses all qualifying positions around
`largest` outside articles naming Kazakhstan. Guayaquil and Auckland each retain
just one position, +5. In page 9253743, _Malecón Simón Bolívar_, that comes from
the size of an urban development project. In page 4349583, _Māngere Mountain_,
it comes from the size of a volcanic cone. These are examples of eligibility.
Neither observation establishes a city's population rank.

These examples are from the prepared text by
[Wikipedia contributors](../../corpus/README.md) under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). To inspect
those abstracts in the same snapshot, run from the repository root.

```sh
folder=tmp/symbols/structured
paste "$folder/train.ids" "$folder/train.titles" "$folder/train.txt" |
  awk '$1 ~ /^(14815515|8111588|9260019|21227408|48389964|59973858|47092255|60798824|70298691|9253743|4349583)$/'
```

To recover **all** qualifying positions for those three largest-city labels
after excluding possessives, scan the full training file. Each position stores
the places present in every abstract witnessing it. X missing from that
intersection means that some witness lacks X.

```sh
python3 - <<'PY'
from ai.training.facts.contrast.coverage import screens
from ai.training.facts.contrast.score import labels

wanted = {"Ecuador", "Kazakhstan", "New Zealand"}
with open("tmp/symbols/structured/train.txt", encoding="utf-8") as rows:
    _, strict = screens(rows, wanted, {"largest"})
for x, _, city in labels():
    if x in wanted:
        offsets = strict.roles[("largest", city)]
        print(city, sorted(d for d, common in offsets.items() if x not in common))
PY
```

## What to remove

The [diagnostic](coverage.py) first repeats the search. It checks each winner
against the stored output for co-presence, transfer, role and separate role.
Only after obtaining the scores does it use the reference names to check if they
were eligible.

- Keep the interval scores and ask what happens if Y receives the same
  adjustment for exposure regardless of any cue. Divide by one plus the number
  of transfer segments containing Y.
- Require at least one position near the right cue. Try both raw transfer and
  the exposure adjustment above. Compare the latter to counting the distinct
  signed positions with exactly the same candidate pool and denominator.
- For separate evidence, hold transfer to articles with neither cue. First allow
  X elsewhere in an article that supplies a role position. Then exclude it
  throughout that article. Finally repeat the exclusion also treating `'s`, `’s`
  or a trailing apostrophe as part of the same name. This changes only the
  requirement on the role witness. It still permits other forms of a place name,
  abbreviations, demonyms and facts repeated on other pages.

### Candidate coverage

An eligible pair means both exact names could be selected for their respective
requests. A hit still requires two unique winners. Every column below is out of
the same 55 places.

| Segment evidence                          | 2026 eligible | 2026 hits | 2023 eligible | 2023 hits |
| ----------------------------------------- | ------------: | --------: | ------------: | --------: |
| Co-presence                               |            53 |         0 |            53 |         0 |
| Transfer                                  |            52 |         1 |            52 |         1 |
| Transfer with exposure adjustment alone   |            52 |         0 |            52 |         0 |
| Transfer restricted to any cue position   |            52 |         6 |            50 |         7 |
| Same restriction with exposure adjustment |            52 |         2 |            50 |         4 |
| Also count distinct signed positions      |            52 |        19 |            50 |        23 |

In 2026, `Washington, D.C.` and `Dar es Salaam` cannot be emitted as single
Collections under the capitalization and punctuation rules. Palau's `Ngerulmud`
co-occurs with the place but has no matching transfer interval. Those three
cases remain in every denominator. Even among the other 52 pairs, transfer chose
both answers for just one. Simply requiring the city to have appeared near the
cue helped. Keeping the candidate pool and exposure adjustment fixed, counting
distinct positions raised the score from two to 19.

### Separating pages

The article check changes two boundaries. We can separate their effects. Exclude
entire articles from transfer if either cue occurs anywhere. Leave the
requirement on the role witness at the segment level. This removed 197,632
abstracts from transfer in 2026 and 146,366 leads in 2023. The 2026 score moved
from 21 to 22. Requiring the role witness to omit X throughout the article then
brought it down to three.

| Transfer excludes cues from | Role witness must omit X from  | 2026 eligible | 2026 hits | 2023 eligible | 2023 hits |
| --------------------------- | ------------------------------ | ------------: | --------: | ------------: | --------: |
| Segment                     | Segment                        |            49 |        21 |            46 |        19 |
| Article                     | Segment                        |            49 |        22 |            46 |        18 |
| Article                     | Article                        |            16 |         3 |            18 |         5 |
| Article                     | Article, including possessives |            13 |         2 |            12 |         2 |

Compare the first and third rows for 2026. Of the 21 original successes, **17**
lost at least one correct candidate entirely. For Pakistan and Turkey, both
names remained eligible and the search chose another name. Ecuador and New
Zealand remained correct and Kazakhstan became correct. The change in
eligibility explains most of the drop. It leaves open whether any surviving
witness actually describes the requested relation.

After the [main run](README.md#reproduce) the following commands print both the
number of reference answers eligible and the number selected, separately for
each question and together. In the `missing` lists the two flags indicate
eligibility of the capital and largest city, in that order. Each command
rebuilds its own evidence.

```sh
for source in structured encyclopedia
do
  python3 -m ai.training.facts.contrast.coverage --source "$source"
  python3 -m ai.training.facts.contrast.coverage --source "$source" --article
done
```

## Is it enough to count repetitions?

After seeing the main results we added a [control](positions.py) that holds the
cue, eligible candidates, transfer scores and exposure adjustment fixed. Replace
the count of distinct signed positions by the number of qualifying segments,
giving at most one vote per segment for Y. Also cap that count at ten, the
maximum number of positions available under the original rule. Finally count
only distinct absolute distances, which merges left and right. Compare all 55
places, then the subset with neither exact order. Keep the original segment
boundary throughout.

Every method below returned a single answer to every request. Gains and losses
count complete pairs relative to the distinct signed positions rule on the same
text. The last column gives complete pairs among places without a direct or
discovered-order answer to either request, 22 in 2026 and 25 in 2023.

| Text | What counts near the cue    | Capital | Largest | Both / 55 | Gains | Losses | Neither order |
| ---- | --------------------------- | ------: | ------: | --------: | ----: | -----: | ------------: |
| 2026 | Distinct signed positions   |      37 |      30 |        19 |     0 |      0 |             9 |
| 2026 | Distinct absolute distances |      31 |      22 |        14 |     3 |      8 |             8 |
| 2026 | Segments                    |      47 |      42 |        37 |    18 |      0 |            12 |
| 2026 | Segments, at most ten       |      34 |      33 |        23 |     7 |      3 |            11 |
| 2023 | Distinct signed positions   |      41 |      32 |        23 |     0 |      0 |             8 |
| 2023 | Distinct absolute distances |      38 |      23 |        16 |     0 |      7 |             6 |
| 2023 | Segments                    |      47 |      37 |        33 |    10 |      0 |            12 |
| 2023 | Segments, at most ten       |      44 |      33 |        27 |     6 |      2 |            11 |

Merging left and right lost more complete pairs than it gained. But counting
qualifying segments kept **every** complete pair found with signed positions and
added 18 in 2026. Capping that count removed much of the advantage. Repetition
can carry information that vanishes when ten possible positions are nearly
filled.

This check still uses the original transferred intervals between X and Y and a
five-position window between the cue and Y. It tells us how to count the latter
observations in this panel. It leaves open how often several witnesses amount to
repetitions of a single explicit fact. Cue segments can name X directly and
multiple segments can come from the same article. The stronger article checks
above used distinct positions.

```sh
python3 -m ai.training.facts.contrast.positions --source structured
python3 -m ai.training.facts.contrast.positions --source encyclopedia
```
