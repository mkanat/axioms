# Where does the partner go?

Take `both agreed and`. In the screened books the most common continuation after
`agreed and` is **concluded**. We never saw the longer opening there. But agreed
and disagreed share three whole-utterance positions, and they appear together in
the [retained alignments](README.md) in two books. The transfer rule offered
**disagreed**. That was the author's next word in the
[Crocs article](https://en.wikipedia.org/?curid=4777876).

Now take `both the male and`. The most frequent continuation in the books is
**female**. In the
[Lesser siren article](https://en.wikipedia.org/?curid=5639973) the author
continued with **the female**. We found the partner, but put it one position too
soon.

These examples are from the development articles in the follow-up below. We
chose them after scoring, to show different reasons a continuation can work. The
short fragments here are from English Wikipedia contributors, 1 November 2023
snapshot, case and spacing normalized,
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The page links
identify articles which may since have changed. The page IDs and zero-based
paragraphs in [the source](../../corpus/articles/README.md) are 4777876 at
34,117 and 5639973 at 64,209.

## Does being in the right position help?

The [first writer](write.py) issued all its replies before seeing any evaluation
passages. Each X is one of 17,986 first words with an eligible partner. Each M
is one of seven exact intervals. **Joint** takes the partner found with X in the
most books at any of the 29 U X M Y alignments, in either order. That choice
stays the same whether the author writes U or leaves it out. This lets us
measure the information in U separately from changing the choice.

We counted the first occurrence of each X M in each full article or turn. For
example, we can compare how often the same Y follows `X and` after an earlier
`between`, `both` or another matching U, against how often it follows `X and`
with none of them. Restrict the comparison to X M openings observed both ways.
If U appeared on 100 pages for a particular X M and Y followed on 4% of the
other pages for that same X M, we would expect four hits in the first group at
that rate.

| Writer held fixed                           | Article hits with U | Expected from uses without U | Turn hits with U | Expected from uses without U |
| ------------------------------------------- | ------------------: | ---------------------------: | ---------------: | ---------------------------: |
| Joint                                       |              85,652 |                       37,677 |            3,909 |                        2,021 |
| Only the observed order X then Y            |              90,134 |                       40,373 |            4,019 |                        2,082 |
| Gap alone                                   |              79,131 |                       42,019 |            3,567 |                        2,013 |
| Joint using only different interiors        |              79,370 |                       38,173 |            3,659 |                        1,904 |
| Gap using only different interiors          |              77,435 |                       39,387 |            3,480 |                        1,860 |
| Most shared utterance frames                |              32,552 |                       14,809 |            1,009 |                          470 |
| Most frequent unrestricted answer after X M |             146,500 |                       84,522 |            6,181 |                        3,797 |

There were 849,867 article uses with U and 36,921,033 without across 37,616
distinct X M openings. The corresponding turn counts were 36,707 and 1,147,845
across 6,289. The observed and expected Joint rates are **10.08% and 4.43%** in
articles, **10.65% and 5.51%** in turns. This effect also appears for the
unrestricted literal answer. U can narrow the likely choices even without
evidence that the next word will be an opposite.

The rise is uneven. Of 37,616 article openings, 3,345 had a higher Joint hit
rate with U and 7,941 had a lower rate. The rest tied. A single miss on the U
side can give a zero rate there. Averaging the rates equally across openings
still gave 2.75% with U and 1.21% without. In a [later audit](audit.md),
dropping half the openings with the most uses in the books left 2,400 hits
against 1,168 expected. [Article counts](results/articles.matched) ·
[Turn counts](results/speech.matched)

### Which relationship appears in the actual next word?

After the original results, we used the same first occurrences to look up what
authors actually supplied. Keep X's that had **both** kinds of dictionary links
in the original exchange inventory. Count a listed opposite or synonym where it
really occurred after X M. Keep every other answer in the denominator. We used
the links only to classify the observed endings.

| Source   | X M with both exposures | Uses with U | Opposites | Expected | Synonyms | Expected |
| -------- | ----------------------: | ----------: | --------: | -------: | -------: | -------: |
| Articles |                     809 |      47,014 |    15,452 |    5,402 |      398 |      477 |
| Turns    |                     274 |       2,594 |       734 |      256 |       22 |       40 |

For the articles these cover 231 different X's. The listed-opposite rate rose
from 11.49% expected to **32.87%** observed. The listed-synonym rate was 1.02%
expected and **0.85%** observed. Requiring the alternatives to be listed under a
common sense still gave 4,873 opposites against 1,855 expected. The synonym
result changed direction there, with 171 against 134. If we require a listed
answer on each side and condition on such answers, there are only 329 comparable
article openings. Opposites were already very common among those answers, at
14,661 expected against 15,332 observed out of 15,726 uses. This helps explain
why the big rate difference above does not translate directly into success
choosing between two words.

Across the 235 matched triples from the utterance study, the authors supplied
the proposed alternative after U only 168 times in 52,331 comparable article
uses, against 97 expected. They supplied the control 101 times against 112
expected. In turns the two choices occurred only four and two times. These are
associations of spellings. We cannot infer the author's intended sense from the
label. [All audit counts](results/usage.txt)

## Actually writing the next word

Here every match of U X M counts, including later uses on the same document. The
books supplied 713,724 such positions. We applied the forecasts to
[6,249,159 training articles](../../corpus/articles/README.md) and
[536,113 parliamentary turns](../../corpus/speech/README.md) from 2015–20.
Neither corpus entered the forecasts. These were not specially selected
questions. Of 45,539,975 X M occurrences in the articles, 999,715 also had U. Of
1,809,175 in turns, 40,414 had U. The table counts exact next tokens at these U
positions. Punctuation, End and spellings unknown to the books all remain in the
denominator.

| What the writer used                          | Articles, 999,715 | Turns, 40,414 |
| --------------------------------------------- | ----------------: | ------------: |
| Most shared utterance positions               |            37,891 |         1,091 |
| Most nearby books                             |            84,820 |         3,474 |
| Gap                                           |            93,886 |         3,911 |
| Joint                                         |           100,746 |         4,252 |
| Joint in the requested order                  |           105,579 |         4,352 |
| Mixed votes through a third word              |            22,107 |           868 |
| Literal votes restricted to possible partners |           106,474 |         4,365 |
| Unrestricted literal X M                      |           176,125 |         6,826 |
| Unrestricted literal U X M                    |       **188,793** |     **7,740** |
| Replace unsupported answers with Joint        |           187,942 |         7,728 |

The unrestricted literal writer uses the most frequent answer in the books after
U X M, then a shorter qualifying U, then X M, then M across eligible first
words. The first occurrence breaks ties. The change we tested keeps all answers
through the U stage. Where there is no such witness and the strongest Joint
partner has at least two books of support, it substitutes that partner.

It changed 15,242 answers in articles, gaining 652 hits and losing 1,503. In
turns it changed 782, gaining 27 and losing 39. The first use per article gave
397 gains and 1,015 losses. The result can look much better if we only count
cases where the **actual** answer was a possible partner. On those 208,863
article cases it gained 652 and lost 395. Even on the 20,567 cases where such an
X M Y was completely absent from the books, it gained 95. We could only select
these subsets after observing Y. [Article results](results/articles.txt) ·
[Turn results](results/speech.txt)

## A second writer on fresh passages

One opening accounted for 678 of the 1,503 article losses, `both the X and`. But
`both the X and the` was also a retained alignment. The paper's
[alignment of Collections](../../../symbols.md) allows the distance between
endpoints to vary. What if the next position still belongs to M?

We [fixed new actions](next.md) and issued [new replies](next.sha256) before
applying them to the remaining article, speech and PG-19 splits. We kept the old
book and utterance counts. These are follow-up tests, informed by the earlier
failures.

- **Settle ties.** When multiple literal answers are tied at the highest count,
  choose by the number of times the same X M Y appears ignoring U. Use first
  occurrence if still tied.
- **Expand.** With no direct witness through U, check for a learned longer
  alignment with the same U and one extra word after M. Write that word if it
  follows a majority of the shorter openings across all eligible X. Only
  `between the X and` and `both the X and` qualified. In both, the extra word is
  `the`.

| Source   | Openings | Literal | Settle ties | Expand alone | Both actions |
| -------- | -------: | ------: | ----------: | -----------: | -----------: |
| Articles |   20,349 |   3,747 |       3,861 |        3,800 |        3,914 |
| Turns    |   11,040 |   1,771 |       1,819 |        1,838 |        1,886 |
| Books    |    4,038 |   1,216 |       1,229 |        1,225 |        1,238 |
| WikiText |   38,026 |   7,127 |       7,324 |        7,245 |        7,442 |
| Brown    |      538 |     109 |         116 |          111 |          118 |

In the articles the two actions together raised the exact hit rate from 18.41%
to 19.23%. In turns it went from 16.04% to 17.08%. The expansion question
applied to just 396 article openings. It gained 69 hits and lost 16 there. In
182 turn openings it gained 74 and lost seven. A simpler majority control made
exactly the same decisions in these sources. The experiment isolates a useful
**position**, while giving no evidence that recognizing a longer alignment beats
the simpler count.

Other tie rules did not give a consistent advantage over the X M Y count. Using
the ordered pair under any retained U and M gained 38 and lost 28 relative to
that count in articles. In turns it gained 12 and lost 20. Realigning X through
other words that shared its utterance positions lost nine net hits in articles.
Requiring those words also to have Joint support with X lost six. Enlarging the
set of origins this way was unreliable.

### Supply both words without seeing either

For every opening with a licensed extension, write the extra word and then use
the forecast for that longer opening. Score the pair only if both tokens match,
even if the very first token was wrong. The unrestricted literal comparison
issues its own first word, then takes the most frequent second word among the
original witnesses supporting that first word. Stop on End.

| Source   | Questions | Literal pair | Extend then literal | Also settle ties by X M Y | Instead use ordered pairs to settle ties |
| -------- | --------: | -----------: | ------------------: | ------------------------: | ---------------------------------------: |
| Articles |     2,889 |          109 |                 117 |                       122 |                                      126 |
| Turns    |     1,150 |           60 |                  63 |                        64 |                                       66 |
| Books    |       528 |           72 |                  72 |                        72 |                                       71 |
| WikiText |     5,927 |          214 |                 201 |                       212 |                                      211 |
| Brown    |        71 |            5 |                   4 |                         4 |                                        4 |

The article gain of 17 for ordered pairs came entirely from development. On the
test split both writers got 59 of 1,416. The effect does not hold across the
other sources. Even in the combined articles only 4.36% of the two-token
continuations matched exactly.

The first three sources pool the separately reported development and test
splits. WikiText uses its training articles and Brown uses all three splits for
descriptive comparisons. WikiText and the full articles share topics and text.
The book splits can repeat passages or editions. These observations should stay
separate. [All follow-up results](results/unseen.txt) ·
[Reproduce and try a prefix](reproduce.md)
