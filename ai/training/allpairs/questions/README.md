# Which comparison should recur?

Consider `accepted` with alternatives `said` and `at`. In 160 training uses,
`at` follows once and `said` never does. But `accepted` shares 12 immediate
left-and-right contexts with `said` and none with `at`. Both choices recur in 32
new uses, with counts 1 against 0 and 2 against 0. This example was selected
after scoring.

**Keeping the question improves both answers.** Among 634 triples with decisive
answers to both questions in training half B and test, 363 test answers
conflict. Any rule giving one answer per triple, even with access to the test
text, can get at most 905 of 1,268 right across the two questions. Repeating
each question separately gets **1,181**. An algorithm can keep both
relationships. Their recurrence alone cannot tell it which one a particular use
requires.

## Make each question an origin

We used the [paper's](../../../symbols.md) signed positions, counts and
alignment on Mass. For every ordered pair of distinct Masses among 1,830
frequent alphabetic ones, ask 16 questions.

- At each of −2, −1, +1, +2, how often does the second occur there relative to
  the first?
- At each of those positions and each of the six pairs of positions, how many
  uses can be matched between the two Masses? Count each context up to its
  smaller multiplicity. Both words of a two-position context must come from one
  occurrence. A missing position supplies no evidence.
- Also sum the first four counts, and separately the four single-position
  matches.

The extension is to align **the answers themselves**. For an origin x and a
question, compare x's scores for two alternatives. Store the winner or tie in
the column for that pair. Compare rows across two disjoint training halves by
agreements less disagreements, ignoring ties. Repeat picks the question agreeing
most with itself. Proxy picks the other question in A agreeing most with a
specified question in B. These choices are separate for each x. The predictions
use B on different pairs. Vote counts one vote per strict B answer. AgreeVote
retains only answers repeated in A.

The [plan](plan.md) fixes the splits and rules. In
[Tatoeba](../../corpus/tatoeba.md) all 1,830 origins supplied 160 uses per half
and 32 in test. Match alternatives by adjacent training frequencies in bands
between successive powers of two. Of 455 evaluation pairs, 454 differ by at most
10%. Omitting comparisons of a Mass to itself leaves 831,740 triples.
Punctuation remains available as a context. Sampling the first uses controls
exposure, leaving order, sense, and the frequency of candidate words as
neighbors uncontrolled.

## Which rule generalizes?

Cells show **correct / tied / wrong** against decisive test comparisons. Direct
counts the following word, right matches the next position, and flanks matches
both immediate neighbors.

| Rule             |             Direct |                    Right |                 Flanks |
| ---------------- | -----------------: | -----------------------: | ---------------------: |
| Frequency        |  4925 / 489 / 4115 | 265567 / 191655 / 249911 |  88641 / 75890 / 92177 |
| Repeat           |  4747 / 244 / 4538 |  522031 / 12243 / 172859 |  198849 / 2487 / 55372 |
| Vote             |  5584 / 639 / 3306 |  488212 / 33222 / 185699 |  205446 / 8502 / 42760 |
| AgreeVote        |  5570 / 713 / 3246 |  492396 / 38451 / 176286 |  206979 / 9757 / 39972 |
| Proxy for target | 5588 / 1755 / 2186 |  508448 / 40935 / 157750 |  207849 / 3894 / 44965 |
| Target itself    |  5694 / 3421 / 414 |  584568 / 16785 / 105780 | 211431 / 18543 / 26734 |

Repeat always chose a single shared position or their sum. Its criterion rewards
coverage. Only 9,529 direct test answers decided, against 256,708 flank
decisions. Of the 1,354 deciding both, 797 conflicted. Restricting to the 634
above, Repeat gets 284 direct and 500 flank wins with four ties each. The
separate questions get 611 and 570 wins, reversing 337 losses against 14 wins on
Direct and 93 against 27 on Flanks relative to Repeat.

Giving a target can help choose a proxy. On Flanks the proxy reverses 21,664
Repeat losses and 11,970 wins, most often choosing the left neighbor (956
origins). The alternatives may overlap. For Direct the winning proxy includes
the target in a sum for 815 origins. Even voting counts related evidence
repeatedly. These comparisons use the same sampled rows.

## Can we identify the kind of lexical relationship?

After saving observations and question choices we checked unmarked
[Wiktionary links](../../corpus/entries/README.md) in either direction. The 10%
frequency restriction removes just one synonym comparison and no antonym
comparisons. An unlisted pair may still be related. For a harder contrast
choose, per origin, the closest training count ratio between a synonym-only
partner and an antonym-only partner. The last column requires a ratio at most
two. It counts a synonym as the win. This separate contrast can reuse Masses
from the selection pairs.

| Rule      | Synonym vs unlisted | Antonym vs unlisted | Synonym vs antonym | Within twofold |
| --------- | ------------------: | ------------------: | -----------------: | -------------: |
| Frequency |     488 / 259 / 581 |      151 / 60 / 151 |      154 / 0 / 155 |  109 / 0 / 118 |
| Repeat    |     1009 / 10 / 309 |        307 / 4 / 51 |      121 / 5 / 183 |   93 / 3 / 131 |
| Vote      |     1069 / 30 / 229 |        317 / 7 / 38 |     112 / 10 / 187 |  79 / 10 / 138 |
| AgreeVote |     1056 / 38 / 234 |        320 / 9 / 33 |     112 / 14 / 183 |  82 / 10 / 135 |
| Flanks    |     976 / 142 / 210 |       289 / 24 / 49 |     110 / 31 / 168 |  84 / 21 / 122 |

Vote reverses 107 Repeat losses against 36 wins on synonyms versus unlisted, and
25 against 12 on antonyms versus unlisted. It prefers antonyms in the direct
contest. These links cover senses beyond the samples. Shared flanks can reflect
incompatible meanings, and an immediately following word need not be a
description. The [earlier age example](../../scale_meaning/age.md) motivated the
distinction. We have tested positional recurrence and lexical relatedness,
leaving the choice of purpose open. The bounds apply to one answer for identical
inputs. Additional context could specify the purpose.

## Reproduce

Prepare the linked corpora first. Both appeared in
[earlier work](../../lexicon/observations/README.md). Run from the repository
root with Python 3.12 or newer.

```sh
python3 -m unittest ai.training.allpairs.questions.test_questions
python3 -m ai.training.allpairs.questions.observe
python3 -m ai.training.allpairs.questions.audit
```

[Full counts](counts.txt) include better and worse outcomes against Repeat with
a tie between a loss and a win, then strict reversals. Rows share words and
witnesses. Counts describe these samples and are dependent.
