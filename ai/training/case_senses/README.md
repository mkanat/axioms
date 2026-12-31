# What does capitalization tell us about Meaning?

Given `but may ___` and `in may ___`, put `be` in one place and `the` in the
other. The original capitalization is hidden. Here are four columns of the
observed position counts, with the central word at zero.

| Mass | `but` at −1 | `in` at −1 | `be` at +1 | `the` at +1 |
| ---- | ----------: | ---------: | ---------: | ----------: |
| may  |           1 |          0 |          7 |           0 |
| May  |           0 |         12 |          0 |           1 |

Neither way of filling either hole occurred in the 48 observations. The first
two columns suggest `but may` and `in May`. Reading the other two columns back
through this tentative choice gives **`but may be`** and **`in May the`**. Those
agree with WikiText paragraphs 52868 and 411552.

Does capitalization also tell us about Meaning? In three blind readings, **163
of 268** pairs that differed in capitalization had different Meanings, compared
with **85 of 278** pairs with the same capitalization. But the spellings with
the most divergent positions often had similar Meanings. The sequence
`the Principality of` accounted for 20 of the 24 capitalized observations versus
five of the 24 lowercase ones. The readers agreed that the word had the same
Meaning in all four pairs they saw.

This extends [Similarity from Symbols](../../symbols.md) on different Masses,
observed position counts and changes of origin. The comparison rules, samples
and evaluation criteria are ours. Related experiments
[restore hidden case](../mass/README.md) and
[compare uses of one Mass](../senses/README.md).

## Evidence

Use [WikiText-103 training articles](../corpus/README.md) with headings removed.
Keep the first copy of each case-folded paragraph. Take ASCII alphabetic words
of at least three letters in lowercase or with only the initial letter
capitalized. Require an immediately adjacent lowercase alphabetic Mass on
**both** sides. This excludes paragraph starts and many strings of capitalized
names.

Pick one occurrence per article per spelling, either case, by the hash of the
article ID modulo the number available. Reserve about a third of the articles
when the hash of `hold/` followed by the ID is divisible by three. Among the
others, use 24 different articles per case. Keep four per case in reserve.
Choose by increasing hash of lowercase spelling, slash and article ID. All
hashes use SHA-256. **868 spellings** meet these requirements. The selection
uses the availability of both forms in reserve. Only the first 48 articles per
spelling contribute positions. A particular article can supply several
spellings.

## Does capitalization separate Meanings?

For each spelling, compare two occurrences. Award one point per identical
neighbor at the same signed position. Average over all distinct pairs within
each case, pooling both cases, then subtract the average across cases. We call
this the **count difference**. The largest belongs to `order`. We observed
`in order to` in 12 of 24 lowercase uses and `the Order of` in 21 of 24
capitalized uses. No words were supplied for discovery.

Match the highest quarter of spellings to the lowest quarter, requiring the same
article count bands (16–31, 32–63, etc.) separately for each form before
limiting to 24. Break score ties alphabetically. Visit the high group in
increasing hash order of spelling, taking the remaining match with the largest
hash. This yields 159 pairs. The first two panels use the first 24 and next 24
pairs respectively. The first panel includes both `principality` and `will`. The
latter scored in the lowest quarter, yet the readers agreed on different
Meanings in both of its mixed pairs.

For each spelling, show two excerpts at a time from the eight reserved articles.
Use one pair of lowercase occurrences, one of capitalized occurrences and two
mixed pairs. No occurrence repeats within that spelling. Show at most eleven
tokens per side. Fold case throughout, mark the target and mix displays by
opaque ID. Two fresh AI readers per panel, using the same underlying model,
independently assigned S for the same lexical meaning, D for different and U for
unclear. Different things fitting the same ordinary definition count as S. Two
personal names count as S, as do two place names. A personal name versus a place
or ordinary word counts as D. In a title, retain the ordinary reading if it
describes the referent. Grammatical role alone does not decide.

The table gives **agreed D / all agreed S or D** for mixed pairs. Each cell
starts with 48 pairs. The second comparison ranks each panel's 48 spellings by
the overlap of their two sets of distinct signed neighbors, intersection size
divided by union size. Compare the two halves. This comparison was introduced
after reading the first panel and before scoring the second.

| Panel                              | High count difference | Low count difference | Least set overlap | Most set overlap |
| ---------------------------------- | --------------------: | -------------------: | ----------------: | ---------------: |
| [First](blind.tsv)                 |                 21/41 |                29/47 |             30/44 |            20/44 |
| [Second](replicate.tsv)            |                 27/46 |                34/48 |             36/47 |            25/47 |
| [New matched sample](distinct.tsv) |                     — |                    — |             25/44 |            27/42 |

Low set overlap looked promising twice. But the least overlapping half also had
more differences in same-case pairs (18/47 vs 10/46, then 16/46 vs 11/47). For a
stricter check, take the extreme quarters by set overlap among the remaining 772
spellings. Match both article counts as above **and** both set sizes in bands of
five (0–4, 5–9, etc.). Use the first 24 of 25 matches. Here the apparent
advantage disappeared. The new selection also changed the words and panels, so
it cannot identify the cause.

Across all 144 spellings there were 288 mixed and 288 same-case comparisons.
Even counting all unclear cases and disagreements against the initial contrast
leaves 163/288 versus 95/288. In an exploratory check, require two lowercase
alphabetic neighbors on each side and no repetition of either centered excerpt
of up to three tokens per side among the 56 uses of its spelling. This leaves
39/52 versus 28/72 among definite agreements. These selected spellings, limited
contexts and shared reader biases restrict what we can infer about English. The
readings never enter predictions.

## Can the left choose what follows on the right?

Pair each of the four reserved lowercase examples with each of the four
capitalized examples of that spelling. As a control, separately pair examples of
the same case. Skip identical left or identical right neighbors. Hide the case
on both sides and choose between the two orders of right neighbors. A tie earns
half credit. These comparisons reuse occurrences.

- **Joint** adds the number of observations of each proposed three-word fragment
  after folding the center. Prefer the larger total.
- **Case** compares how many times each left neighbor occurred with the
  lowercase form minus how many times it occurred with the capitalized form.
  Prefer lowercase for the larger difference. Repeat on the right. Match the two
  neighbors preferring the same case. Either side can tie.
- **Combined** uses Case to break Joint ties. **Other** uses Case with counts
  pooled over the other 867 spellings alone. **Mixed**, an additional control,
  splits both lists by even and odd observation index, putting half of each
  actual form in each new group. **Unseen** excludes all four possible fragments
  from the 48 observations.

| Comparison                     | Decisions |  Joint |   Case | Combined |  Other |  Mixed |
| ------------------------------ | --------: | -----: | -----: | -------: | -----: | -----: |
| Different cases                |    11,148 | 66.40% | 66.55% |   68.92% | 60.79% | 53.14% |
| High count difference, matched |     2,031 | 77.84% | 79.89% |   80.11% | 69.18% | 56.03% |
| Low count difference, matched  |     1,960 | 61.48% | 58.11% |   64.57% | 56.68% | 53.44% |
| Different cases, unseen        |     4,893 |    50% | 54.87% |   54.87% | 55.94% | 50.02% |
| Both lowercase, unseen         |     2,608 |    50% | 49.88% |   49.88% | 50.50% | 49.85% |
| Both capitalized, unseen       |     1,303 |    50% | 49.00% |   49.00% | 55.18% | 49.73% |
| Publisher test                 |        93 | 68.28% | 57.53% |   68.28% | 59.68% | 58.06% |

On unseen different-case comparisons, Case got 1,068 right, 591 wrong and tied
on 3,234. Across all different-case comparisons, Case resolved 1,834 of the
5,100 Joint ties, 1,198 correctly. Choosing the more likely case on the left
alone earned 78.19% on the 11,148 comparisons. In `and sue for` versus
`liked Sue in`, `and` occurred before `Sue` twice and `sue` zero times. Neither
appeared after `liked`. The resulting mistake on the left exchanged the right
neighbors.

For the publisher test, 118 of the same spellings occurred in both forms. Use
the first article per form after the same within-article selection. Requiring
distinct neighbors leaves 93. Combined resolved eight Joint ties, four
correctly. In an exploratory expansion, use the largest even number of
observation articles available equally for each form, keeping all previous
observations. This gives 24 to 1,604 per form, median 44. Combined reached
71.38% on the original 11,148 decisions and 70.43% on the 93. Case scored 56.02%
on the 3,911 still unseen different-case decisions, versus 54.12% for Other.

## Without supplied answers

For each two-word prefix, predict the next Mass from counts at +1. Give a
correct choice in a tie of size k credit 1/k. **Pooled** uses all observations.
**Inferred** uses the case observed more often after this left neighbor, falling
back to Pooled on a tie. **Given** reveals the true case. **Joint** uses rows
with the same left neighbor, falling back to Pooled when absent. The final
columns break Joint ties by Pooled or Inferred counts. Each trial still comes
from an occurrence with lowercase alphabetic neighbors.

| Evaluation               | Trials | Pooled | Inferred |  Given |  Joint | Joint then Pooled | Joint then Inferred |
| ------------------------ | -----: | -----: | -------: | -----: | -----: | ----------------: | ------------------: |
| Reserved articles        |  6,944 | 27.61% |   28.22% | 29.06% | 28.77% |            29.45% |              29.47% |
| Publisher test           |  3,237 | 22.42% |   22.81% | 23.59% | 23.69% |            24.23% |              24.19% |
| Reserved, expanded       |  6,944 | 28.07% |   29.07% | 30.55% | 30.25% |            31.01% |              30.92% |
| Publisher test, expanded |  3,237 | 21.93% |   23.38% | 24.40% | 24.75% |            25.02% |              25.23% |

Publisher test includes all eligible spelling and article combinations,
including spellings seen there in just one form. Adding inferred case to Joint
had little effect beyond breaking ties with pooled counts. Only 4,184 of the
6,944 reserved answers occurred at +1 in either form's original sample. For the
4,677 new three-word fragments there, Pooled scored 12.18% and Joint 9.32%. A
familiar left neighbor can exclude a new answer.

## Reproduction

Run from the repository root after [preparing WikiText](../corpus/README.md).
The command recreates the reader displays and keys under
`tmp/symbols/case_senses/` and verifies the IDs against the archived judgments.
It prints paired scores as wins, ties, losses and fractional credit. The
expansion changes prediction evidence only. The discovery and reading panels
stay fixed.

```sh
python3 -m unittest ai.training.case_senses.test_run
python3 -m ai.training.case_senses.run
python3 -m ai.training.case_senses.run --trace may
python3 -m ai.training.case_senses.run --expanded
```
