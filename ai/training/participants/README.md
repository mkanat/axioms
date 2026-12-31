# Moving two participants while preserving who did what

Given [“Layla paid Sami.”](https://tatoeba.org/en/sentences/show/6064794)
(OsoHombre, Tatoeba 6064794), the program writes **“Sami was paid by Layla.”**
It found the change in free text from WikiText. The final search was given a
form of exchange to look for and no specific insertion words. WikiText contained
`paid` in each position separately, with no exchanged pair of endpoints for that
middle.

| Change applied to the same input              | New sentence            | Both readers' judgments    |
| --------------------------------------------- | ----------------------- | -------------------------- |
| Exchange the two ends and change the interior | Sami was paid by Layla. | Same assertion             |
| Change only the interior                      | Layla was paid by Sami. | Natural, changed assertion |
| Exchange only the ends                        | Sami paid Layla.        | Natural, changed assertion |

On **55 of 72** sampled Tatoeba inputs the joint edit preserved the assertion
and each partial edit read naturally while changing or obscuring it. Both
readers accepted the joint change in 62. The harder question is how much of a
longer sentence must move with the two ends. In Wikipedia, even with evidence
for the middle word in both positions, the joint change preserved the assertion
in only **39 of 96** sampled inputs. The individual changes each preserved it
once.

The readings are independent judgments by fresh AI agents. None trained the
position tables. The following studies separate three questions the headline
numbers leave open.

- [How much of the sentence moves with the ends?](scope.md) An apparent exchange
  sometimes needs **no** new words. The clearest example was `married`.
- [Can the exchange supply a continuation?](continuation.md) On 3.52 million
  real prefixes, the joint change added 55.83 full continuations beyond direct
  lookup, sharing ties. A control that often gets the assertion backwards added
  more.
- [Can the new positions teach us Meaning?](variation.md) Holding the learned
  positions fixed exposed both `acquired` / `bought` and `invaded` / `occupied`.
  Of these two pairs only the first supported successful substitutions here.

## Try it

After [preparing WikiText](../corpus/README.md), run from the repository root
with Python 3.12 or later. Separate punctuation with spaces. The first two
commands build the observations. The last prints the evidence checks and all
three edits, including controls. It uses the first ranked exchange.

```sh
python3 -m ai.training.participants.extract wiki
python3 -m ai.training.participants.discover wiki
python3 -m ai.training.participants.rewrite --ask 'Nina helped Zed .' 'Uncut was produced by Jack Lavin .'
```

The first prompt is invented. The second comes from
[Wikipedia contributors, page 41725997](https://en.wikipedia.org/?curid=41725997).
The outputs are `Zed was helped by Nina .` and `Jack Lavin produced Uncut .`

## Discovering the change

[Similarity from Symbols](../../symbols.md) distinguishes an observed position
from the ability to move there. We use its alignment by Mass, Collections,
signed positions and then alignment by Mobility.
[Movement](../movement/README.md) asks where one Collection can move.
[Reversal](../reversal/README.md) studies, among other things, possession. Here
two potentially interchangeable names occupy opposite positions. Getting the
positions right can still change the answer to “Who did it?”

1. **Choose a tractable geometry.** In one supplied row find two different
   maximal runs of one to four capitalized words `X`, `Y`, with one to five
   lower-case words between them. Use ASCII letters only. A capitalized word
   here starts with a capital and can have either case thereafter. A run moves
   as one Collection. This deliberate surface restriction admits `He`, `When`
   and fragments of names. Many actual participants never qualify.
2. **Find changed distances.** For every `X M Y` with a single intervening word,
   look anywhere in training for `Y P M S X`. Align at the same `M`. Test every
   split of one to four added words around it, including an empty `P` or `S`.
   Also count `X P M S Y`. Keep the first pair of witnesses to each distinct
   ordered triple and change. Neither document IDs nor paraphrase links enter
   the search.
3. **Prefer diversity.** Rank each `P _ S` by distinct `M` among exchanged
   triples, then their number of distinct triples, then descending spelling of
   the displayed pattern. This tests for a change shared across different words.
   A repeated pair of popular names with one middle can only supply one triple
   for that change. The search space and ranking are our experimental choices.
   The hypothesis that the two rows can express the same event still needs
   testing.

We set out to test a reversal like English active and passive constructions. An
early pilot counted `was _ by` explicitly alongside an unrestricted ranking,
using a wider range of letters. The final discovery code ranks all insertions in
the search space without naming any words. The subsequent transfer code requires
a winner with nonempty positions on both sides of the middle. This is a targeted
investigation, and its success does not establish that arbitrary constructions
can be found.

[WikiText-103](../corpus/README.md) train contains 99,203,929 tokens and 762,692
different short triples under this extraction. Here are the first five changes
in rank order.

| Insertions     | Exchanged middles | Exchanged triples | Fixed middles | Fixed triples |
| -------------- | ----------------: | ----------------: | ------------: | ------------: |
| `was _ by`     |                42 |                80 |             5 |            35 |
| `_ the`        |                33 |             1,608 |           111 |         3,307 |
| `and _`        |                12 |                38 |            33 |           222 |
| `then _`       |                 8 |                18 |            53 |           101 |
| `was _ by the` |                 8 |                10 |             1 |             1 |

Raw triple count alone picks `_ the`, including 1,309 triples with `and` in the
middle. Subtracting fixed from exchanged middle counts keeps `was _ by` first,
with an excess of 37. Of its 80 witness pairs, 76 have different paragraphs and
53 have different article IDs. Restricting to those first witnesses in different
articles makes it second by diversity (26 against 28 for `_ the`) and first by
excess (23). Repeating the entire search separately in two halves of the
articles ranks it first in each (26 and 18 middles). [Recheck](recheck.py)
assigns article IDs by parity of the first byte of SHA-256.

**Are frequent endpoints enough?** A later control leaves the long rows
unchanged and disrupts the pairing of the short endpoints. Within each middle,
order the distinct short triples by the SHA-256 of their tab-separated
endpoints. Rotate the column of right endpoints by a nonzero distance derived
from the middle and repetition number whenever at least two rows exist. Each
column keeps its counts up to this point. Then collapse duplicates and disallow
identical ends as before. Over 20 rotations, the most diverse exchange of
**any** form had just 6–13 middles per run. The original `was _ by` had 2–8.
These controls discard which two endpoints tend to co-occur, so they also
disrupt associations such as two frequent opponents. They test the value of
keeping the pair together. The cause of the pairing remains open.

This discovery depends on the corpus. In 14.63 million Tatoeba training tokens,
`_ that` comes first with 31 middles. `was _ by` ranks ninth with 17 exchanged
and 52 fixed middles. Even after removing all CK contributions it ranks fifth,
10 against 15. Recurrent names can support almost any alignment. This second
search is a diagnostic only. All rewriting uses the WikiText winner.

## What can move?

Taking positions in units of the indicated Collections gives the whole
operation, including its inverse.

| Form     | −2 | −1  | 0 | +1 | +2 |
| -------- | -- | --- | - | -- | -- |
| Short    |    | X   | M | Y  |    |
| Expanded | Y  | was | M | by | X  |

There are 11,228 different `M` in the short position and 888 in the expanded
one, with 769 in both. We distinguish three increasingly speculative uses.

- **Paired** (`linked` in the code) uses one of the 42 observed with an actual
  exchanged pair. This includes `hit`, `shot` and `sold`.
- **Separate** uses one of the other 727 observed in both arrangements without
  an exchanged pair of endpoints. A match in fixed order is allowed.
- **Letters** extends to any other middle with the most common final two letters
  among the 42, namely `ed`. This ending occurs on 39/42 paired middles, 706/769
  in both positions and 2,067/11,228 short middles.

Two additional checks use
[observed sets of positions](../../symbols.md#2-similarity-by-set-of-positions).

- Count appearances of each endpoint as the left or right end across **all**
  extracted spans in WikiText. Block moving a left endpoint to the right if
  observed at least twice on the left and more than twice as often there as on
  the right. This catches many uses of `He`. We chose this threshold after
  examining Structured training counts at several ratios.
- Take the immediately preceding Mass and immediately following Mass of each of
  the 80 witness pairs, including explicit row boundaries. Require each of the
  proposed outside neighbors on its own side to have occurred there in both
  arrangements. Different witnesses can supply each observation.

## Blind construction test

[Rewrite](rewrite.py) keeps everything visible up to the closest `.`, `?` or `!`
on each side, allowing a row start, requiring a closing mark and limiting the
original to 36 tokens. An abbreviation can fool this rule. Reject any unordered
endpoint pair seen in **any** of the 1,619,382 pairs extracted from WikiText,
regardless of the middle. The examples are from the project's test splits of
[Structured Wikipedia and Tatoeba](../corpus/README.md). We explored the
development examples before making the test panel.

Structured had 240,860 extracted spans in 71,432 articles. Of these, 102,889 had
one of the two interior shapes and 54,099 also met the new-pair and sentence
conditions. Tatoeba had 40,692, 17,898 and 12,194 respectively across 203,203
utterances. Most such spans have an unsuitable middle.

[Panel](panel.py) sampled 24 inputs per row below in ascending hash order of
row, byte offset and source sentence. No complete case-folded sentence,
Structured article or Tatoeba split group occurs twice. Pool sizes are before
this last restriction. The three diagnostic rows deliberately include rejected
cases. The left-end rejection takes precedence over the outside check. The
arbitrary group fails all three middle evidence categories and can fail the
other checks too. These controls also differ in content.

Each cell gives **natural / preserved** out of 24. Both readers must agree on
each property. “Words” changes the interior only and “ends” exchanges only the
endpoints.

| Source     | Direction | Evidence             |   Pool |   Joint |  Words |    Ends |
| ---------- | --------- | -------------------- | -----: | ------: | -----: | ------: |
| Structured | Expand    | Paired               |    120 |  16 / 9 | 19 / 0 |  21 / 0 |
| Structured | Expand    | Separate             |    329 |  14 / 9 | 18 / 1 |  14 / 1 |
| Structured | Expand    | Letters              |     78 |  19 / 2 | 20 / 0 | 20 / 10 |
| Structured | Expand    | Blocked left end     |    529 |   1 / 0 | 16 / 0 |   1 / 0 |
| Structured | Expand    | Failed outside check |    621 |   8 / 4 | 12 / 0 |  16 / 2 |
| Structured | Expand    | Arbitrary middle     | 51,154 |   0 / 0 |  0 / 0 |  14 / 7 |
| Structured | Shorten   | Paired               |     45 | 17 / 11 | 20 / 0 |  21 / 0 |
| Structured | Shorten   | Separate             |     66 | 18 / 10 | 17 / 0 |  20 / 0 |
| Tatoeba    | Expand    | Paired               |     54 | 23 / 22 | 22 / 0 |  22 / 0 |
| Tatoeba    | Expand    | Separate             |    502 | 23 / 23 | 22 / 0 |  23 / 0 |
| Tatoeba    | Expand    | Letters              |    235 | 19 / 17 | 15 / 0 |  21 / 0 |

For each input three different pairs of AI readers saw the three edits in
separate, shuffled batches. Twelve fresh agents in total saw only an anonymous
ID and the original and edited text. They could infer a condition from the
words. Scores were 2 for natural English preserving the assertion, 1 for natural
English changing or obscuring the assertion, 0 for awkward or broken English,
and `?` when the source was too incomplete. They ignored tokenization spaces,
minor capitalization and existing problems when possible. For naturalness both
scores must be 1 or 2. Preservation requires two 2s. Uncertain cases stay in all
denominators. Agreement was 764/792 on the exact grade. These readers share a
model and may share mistakes.

**Examples.** In addition to the opening example, both readers accepted these
joint changes and judged both partial changes natural but different.

- [Wikipedia contributors, page 65412143](https://en.wikipedia.org/?curid=65412143).
  “Tim Ryan replaced Davis in 2014.” → “Davis was replaced by Tim Ryan in 2014.”
- [CK, Tatoeba 3171333](https://tatoeba.org/en/sentences/show/3171333). “Tom hit
  Mary.” → “Mary was hit by Tom.”
- [Amastan, Tatoeba 10206947](https://tatoeba.org/en/sentences/show/10206947).
  “Ziri kissed Rima.” → “Rima was kissed by Ziri.”

The same letter extension produced “Mary was wanted by Tom to drive.” from “Tom
wanted Mary to drive.”
([CK, Tatoeba 3618965](https://tatoeba.org/en/sentences/show/3618965)). Both
readers rejected its English.

**Checks on concentration and copying.** [Audit](audit.py) found neither the
input interval nor its joint edit anywhere in case-folded WikiText training for
the 120 Structured and 72 Tatoeba cases outside the three rejection rows. One of
the 72 proposed intervals was in Tatoeba training. None of the 120 was in
Structured training. The two Wikipedia sources may cover the same events. In the
96 Structured examples with evidence in both positions, the joint change was
preserved and both partial changes natural while changing or obscuring the
assertion on 35. The corresponding Tatoeba counts are 41/48 for those two groups
and 55/72 overall.

The 72 Tatoeba inputs cover just 33 unordered endpoint pairs. One supplies 22
questions. Giving each pair equal weight gives 83.9% preservation, compared with
86.1% per question. Giving each of the 50 middles one vote gives 85.0%.
Excluding CK leaves 42/50. Also excluding either exact endpoint `Tom` or `Mary`
leaves 34/39.

For a stricter check, remove the **entire** interval including the middle.
Case-fold each surrounding token, strip non-alphanumeric characters and drop
empty tokens. Group by the exact remaining left and right word sequences. There
are 55 such forms on Tatoeba. Giving each equal weight gives 81.8% preservation.
Excluding the 18 inputs with no surrounding words leaves 44/54. The 96
Structured questions with both positions observed have 95 surrounding forms and
40.0% preservation at equal weight.

Do not extrapolate these deliberately balanced samples to all sentences. Among
the 50,678 development and 44,167 test
[Tatoeba reference links](../corpus/tatoeba.md), none joined eligible short and
expanded intervals in opposite order. Only one such row pair even co-occurred in
development and none in test. This is why the reading test matters.

## Checking recurrence in much larger text

[Cross](cross.py) starts from every distinct new-endpoint training triple in the
first three groups within each source. It asks whether each of the three edits
occurs as an exact interval elsewhere in the same source, even in the same
document. There is no need for a full sentence here. We compare the left-end
test with applying it to the opposite endpoint. No outside check enters this
comparison. All numbers count different short triples.

| Collection                | End screened | Triples | Joint | Words | Ends |
| ------------------------- | ------------ | ------: | ----: | ----: | ---: |
| Structured, 596.6M tokens | Neither      | 172,129 |    79 |    65 |  654 |
| Structured                | Left         | 124,395 |    77 |    17 |  644 |
| Structured                | Right        | 163,994 |    78 |    59 |  644 |
| PG-19, 2.38B tokens       | Neither      | 211,070 |    78 |   178 |  494 |
| PG-19                     | Left         | 144,373 |    75 |    73 |  476 |
| PG-19                     | Right        | 194,956 |    74 |   112 |  476 |
| Tatoeba, 14.63M tokens    | Neither      |   5,553 |    17 |    43 |  368 |
| Tatoeba                   | Left         |   4,645 |    17 |    43 |  368 |
| Tatoeba                   | Right        |   5,502 |    17 |    43 |  368 |

Of the joint hits with the left screened, 72, 66 and 14 respectively have
witnesses in different articles, books or connected groups. Of the 65 raw
Structured hits for changing words alone, 48 begin with `He`, `It` or `She`. In
PG-19 `I` alone accounts for 60 of 178. On Tatoeba `Tom` accounts for 29 of 43.
Repetition of an opposite relationship can easily outrun repetition of the same
assertion.

## Reproduce the full study

Start with the WikiText commands above and [prepare](../corpus/README.md)
Structured, PG-19 and the [pinned Tatoeba export](../corpus/tatoeba.md). The
scans and ledgers below use about 2.3 GiB under `tmp/symbols/participants/`
beyond the shared inputs and indexes. All the study code uses the standard
library. For the optional case-folded audits, use the shared
[position indexes](../completion/README.md). Building the large index requires a
C++20 compiler. Existing shared indexes suffice.

```sh
python3 -m ai.training.participants.extract tatoeba structured pg19
python3 -m ai.training.participants.discover tatoeba
python3 -m ai.training.participants.recheck
python3 -m ai.training.participants.cross tatoeba structured pg19
python3 -m ai.training.participants.rewrite --split dev
python3 -m ai.training.participants.panel --prepare
python3 -m ai.training.participants.panel
python3 -m ai.training.participants.scope --prepare
python3 -m ai.training.participants.scope
python3 -m ai.training.participants.scope --echoes
python3 -m ai.training.participants.complete --cache
python3 -m ai.training.participants.variation
python3 -m ai.training.participants.vary_read --prepare
python3 -m ai.training.participants.vary_read
python3 -m unittest ai.training.participants.test_participants
```

```sh
python3 -m ai.training.completion.index wiki
python3 -m ai.training.completion.build_large structured
python3 -c 'from ai.training.completion.index import ROOT, build; d = ROOT / "tatoeba"; build(d / "train.txt", d / "index")'
python3 -m ai.training.participants.audit
python3 -m ai.training.participants.trace
```

The three `--prepare` commands rebuild `keys.tsv`, `scope.tsv` and `vary.tsv`
under the temporary directory. Scorers check display IDs against frozen pairs of
readings in [ratings.tsv](ratings.tsv), [scope.tsv](scope.tsv) and
[vary.tsv](vary.tsv) in **this** directory. Each ID is the first 16 hexadecimal
digits of SHA-256 over the exact original, a tab and the exact edit. The ledgers
also include row and byte positions, methods, and source IDs. The blind reading
files contain just ID, original and edit. Recomputing scores does not require
new agents. A different Tatoeba snapshot may change the selected sample and
invalidate the readings.

Tatoeba excerpts and their edits are credited inline under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/). Structured
Wikipedia excerpts and changes are credited to Wikipedia contributors under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The
[corpus guide](../corpus/README.md) identifies the dated snapshots. Examples
here collapse punctuation spacing.
