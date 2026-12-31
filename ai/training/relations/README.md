# Which relation do the examples ask for?

```text
Citizen Kane = Orson Welles | Goodfellas = Martin Scorsese | Jaws (film) =
Citizen Kane = 1941         | Goodfellas = 1990            | Jaws (film) =
```

The continuations are **Steven Spielberg** and **1975**. The question ends the
same way both times. Only the answers in the earlier rows have changed. The
training article contains both answers in prose.

We asked two questions apiece about 120 titles. Using eight examples per prompt,
the procedure gave **both answers uniquely for 96 titles**. The biggest help was
combining what the example answers looked like with the words near them in their
own articles. Once we had both clues, the exact order of the nearby words added
little.

## What transfers from a prompt?

We combine the [prompt rows](../parallel/README.md) and
[transfer between word orders](../facts/README.md) experiments. The ideas from
[Similarity from Symbols](../../symbols.md) are to align by Mass, give a
Collection one position and compare positions relative to several origins. Here
we use the _answer_ as the origin. We have to find it in a different kind of row
before we can ask what occupies its position elsewhere.

1. Supply the row boundaries and the equals signs. Look up the exact article
   title on the left of each example. In its opening paragraph find every
   occurrence of the answer on the right. The lookup, tokenization and match all
   retain case.
2. Treat each entire answer as position zero. Record the four Masses on either
   side, where present. Count one vote per example for each observed (signed
   position, Mass), pooling repeated occurrences within the example. Seven of
   the eight film director examples have `directed` at −2 and `by` at −1. Seven
   film year examples have `is` at −2 and `a` at −1. The procedure receives none
   of these words as instructions.
3. In the paragraph for the new title try **every contiguous span of one through
   five Masses**, punctuation included, as position zero. Add the example votes
   for matching Masses at matching signed positions. Keep the strongest
   occurrence of each proposed answer. Return all distinct answers tied for the
   highest positive count. With no support, abstain.
4. The **form** variant requires the sequence of token forms to have occurred in
   a prompt answer. For words keep only the case of the initial letter. For
   decimal numbers keep only the number of digits. Keep other tokens literally.
   This constrains the span by the visible examples. A test answer's length is
   never supplied.

This [rule](transfer.py) assumes a suitable title and a short answer. The
article headed `Jaws` is different from the one headed `Jaws (film)`. We supply
the latter. There is no search for an alternative title or an interpretation of
a natural-language question.

## Changing only the examples

A separate agent chose the [questions and references](panel/README.md) using
published lists and title availability, without reading the paragraphs. The 2023
English Wikipedia training corpus contains 6,249,159 openings. The forward
procedure only needs the openings of the exact titles. We held out **questions
about training articles**. Factual statements in those articles are the evidence
we want to use.

Predictions were frozen before receiving the reference answers. Each question
earns one point for an exact tokenized answer, divided by the number of tied
winners. All abstentions and misses earn zero. The available column counts
reference spans present in the corresponding paragraph.

| Relation                 | Available / 30 | First matching form |     Signed | Signed with form |
| ------------------------ | -------------: | ------------------: | ---------: | ---------------: |
| Element → symbol         |             30 |                   0 |         29 |               30 |
| Element → atomic number  |             30 |                  30 |      29.20 |               30 |
| Film → director          |             30 |                   7 |      14.80 |               28 |
| Film → release year      |             30 |                  30 |         20 |               30 |
| Novel → author           |             30 |                   5 |      12.20 |            25.33 |
| Novel → publication year |             30 |                  25 |       7.50 |            25.50 |
| Composer → birth year    |             18 |                  18 |         15 |               18 |
| Composer → death year    |             29 |                  11 |      19.57 |               28 |
| **Total / 240**          |        **227** |             **126** | **147.27** |       **214.83** |

With form, the two prompts gave different unique answers on 104 titles. Against
the _other_ question's reference the same predictions earned just 5/240. All
five came from guessing the death year when the birth year was absent as a whole
token. Both questions have the same four-digit form.

For example, try
`Hector Berlioz = 1803 | Antonio Vivaldi = 1678 | Alban Berg =`. The signed rule
returns `9 February 1885` and the form rule narrows it to `1885`. Change just
the two examples' answers to `1869` and `1741`. Both rules now return `1935`. In
the two earlier articles the first pair of years falls just before a dash, the
second just before a closing parenthesis.

Order **among complete example rows** has no effect on the sum. Using one, two,
four and eight rows gave 89.13, 113.19, 132.28 and 147.27 points with signed
positions alone. These are averages over every subset of each size. Reassigning
each example answer to the preceding title, wrapping once, left no matching
examples and caused complete abstention.

## How much does direction matter?

The next table uses the same 240 questions. The last column requires two unique
correct answers for the same subject. The first group was frozen with the
predictions above.

| Evidence                                    | Points / 240 | Both / 120 |
| ------------------------------------------- | -----------: | ---------: |
| Most repeated prompt answer                 |            0 |          0 |
| Most repeated span with matching form       |        99.33 |          0 |
| Same start positions as examples, with form |       114.50 |         35 |
| First matching form                         |          126 |          8 |
| Nearby Masses in any order                  |        92.20 |         25 |
| Absolute distances                          |       141.30 |         47 |
| Reverse all example signs                   |            0 |          0 |
| Match the whole interval to each neighbor   |       137.69 |         44 |
| Signed positions                            |       147.27 |         47 |
| Signed positions with form                  |       214.83 |         96 |
| **Exploratory controls with form**          |              |            |
| First span sharing no token with the title  |          185 |         66 |
| Position from Start among matching spans    |          179 |         66 |
| Nearby Masses in any order                  |       212.83 |         93 |
| Absolute distances                          |          213 |         96 |
| Reverse all example signs                   |        22.33 |          1 |

Copying a demonstration is excluded by panel design. No literal completed
`title = answer` or `answer = title` row occurred in the training text for these
questions. Frequency counts occurrences in the title's paragraph. The first span
rule splits ties at the same start. Start positions count demonstrations with an
answer beginning at that token index. The exploratory position rule counts only
compatible spans, ordered by start and then width. The exclusion of title tokens
exploits a property of this panel and ignores case.

The unordered and absolute-distance rules collapse duplicate observations within
each set, just as the signed rule does. The interval rule scores agreement at
distance three, for example, only if the nearer two words also match on that
side. Reversing the observed signs can be disastrous. Simply forgetting them
often works almost as well as retaining them.

A good position can still identify the wrong role. For `The 400 Blows`, the form
rule gives `Antoine Doinel` for the director. Form can also prevent the answer.
All eight example authors have two words. For `Kidnapped (novel)`, the signed
rule finds `Robert Louis Stevenson` and form cuts it to `Robert Louis`.

## Reversing the question

Give [the reverse search](inverse.py) `Cu = Copper | B = Boron | C =`. It
returns **Carbon** among 61,721 training paragraphs containing the Mass `C`.
Here the query supplies the inner Mass, and we have to find the title. We
specify this direction explicitly. We use only the element questions, whose
symbols and numbers have unique intended inverses.

Reverse the two fields of the eight examples. Score every occurrence of each
query Mass in the entire 2023 training corpus with the same signed rule. Each
heading keeps its best occurrence. The former answers are now the queries. No
list of candidate titles is supplied.

| Training evidence                                     | Symbols / 30 | Numbers / 30 |
| ----------------------------------------------------- | -----------: | -----------: |
| Most occurrences of the query per paragraph           |         0.56 |            0 |
| Nearby Masses, absolute distances or signed positions |        29.50 |           27 |
| Reversed signs                                        |            1 |            0 |

The three local rules tie on credit. Five signed results tie the exact title
with a disambiguation page. The one outright error is informative. For `96`, the
Curium article supplies `and atomic number` at −3 through −1, worth 7 + 7 + 7
votes. Bloomingdale Firehouse supplies `. It is a` after `96` in a date range,
worth 8 + 5 + 5 + 4. The common ending wins **22 to 21**. Adding agreement over
positions gives no special priority to the words that express the intended
relation.

## Changing the unit of Mass

Inspection after the first run showed that some dates had run together in the
corpus. One prompt example has `1810` at the start of the Mass `181029`. Could
alignment within a word supply an answer missing at the word level?

[The extension](checks.py) also aligns the paragraph on a token when a
demonstration answer occupies one end of it. Record which end, how many letters
the answer occupies, and the form at each character position in both pieces.
Offer the same cut on new tokens, scored by the positions around the whole
token. **Fixed** requires the entire character pattern to match. **Variable**
lets each run of the same form in the leftover part change length. No date
arithmetic enters either rule.

For Schubert, both recover `1797` from `179719`. Of 30 composer birth years, the
form rule got 18, fixed got 23 and variable got 26. Variable also cut legitimate
words into spurious chemical symbols, reducing those 30 successes to 16 points.
Across the original panel fixed got 219.83 and variable 208.83.

### A fresh test with the same eight composer examples

The panel designer prepared
[60 further biographies](panel/README.md#transfer-to-other-occupations). We
again froze predictions before seeing these answers. The first 30 are British
prime ministers and the next 30 visual artists. Both requested answers have the
same form. Just 98 of 120 answers occur as whole spans, and 115 as substrings.

| Evidence                                    | Ministers / 60 | Artists / 60 | Both years / 60 people |
| ------------------------------------------- | -------------: | -----------: | ---------------------: |
| First matching form                         |             30 |           26 |                      0 |
| Nearby Masses in any order with form        |          42.33 |        51.50 |                     39 |
| Signed positions with form                  |             43 |           52 |                     39 |
| Fixed cut                                   |             52 |           54 |                     49 |
| Variable cut                                |             57 |           54 |                     52 |
| First matching form including variable cuts |             44 |           28 |                     16 |

Variable cuts recovered **111/120** compared with 95 before the inner alignment.
Position from Start among matching whole spans gave 81/120 and 38 pairs in a
subsequent check. A first or second four-digit Mass is already a strong clue.
The sample and the joined dates are specific to this source.

### Changing the source

We repeated the original 240 questions on 7,024,915 training abstracts from the
May 2026 snapshot, realigning the same examples. Signed positions got 116.75
points, rising to 162.33 with form. Only 188 answers were present. One film
title had no exact match in the training index. All eight example birth years
and all 30 requested composer birth years were missing from their respective
abstracts. This comparison changes both the text and its preparation. It also
reuses the questions.

## Reproduce it

Prepare [the Wikipedia training files](../corpus/README.md) from the repository
root. Only the `structured` run requires the 2026 snapshot. The tests require
neither download. The two-step commands write predictions in
`tmp/symbols/relations/` before [scoring](score.py). Use `--details` with the
score command to inspect individual answers.

```sh
python3 -m unittest ai.training.relations.test_transfer
python3 -m ai.training.relations.run --prompt 'Citizen Kane = Orson Welles|Goodfellas = Martin Scorsese|Jaws (film) ='
python3 -m ai.training.relations.run --prompt 'Citizen Kane = 1941|Goodfellas = 1990|Jaws (film) ='
for study in original checks people structured; do
    python3 -m ai.training.relations.run --study "$study"
    python3 -m ai.training.relations.score --study "$study" --audit
done
python3 -m ai.training.relations.inverse --details
python3 -m ai.training.relations.inverse --prompt 'Cu = Copper|B = Boron|C ='
```

The frozen SHA-256 digests were
`17294a9be214ad8379d4b5dbc49e42f742a1b22ca59a96f4773ed9f5e764b719` for
`original` and
`3be9c690acea64d9c8aa15a60fd837e5d3cf94b5f1ea51f8529cbb6b8532d30a` for `people`.
The `checks` run applies the exploratory controls to the original subjects. The
`--audit` comparisons are subsequent checks on the given study.
