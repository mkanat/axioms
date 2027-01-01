# Experiment 1 · Does deeper recursion produce more logical sentences?

[Research goals](../../../goals.md) · [Original experiment](../README.md) ·
[Rescoring plan](plan.md) · [Judging rubric](rubric.md) ·
[Results for each gap](outcomes.tsv)

**No.** Full recursion produced 2,399 logical completions (48.88%) against 2,655
(54.10%) at one level. The [planned test](plan.md) required more gains than
losses on the same gaps. Full recursion gained 131 and lost 387. The original
exact-match comparison showed only 15 net losses. Accepting coherent
alternatives reveals a much larger difference of **256 net losses**.

| Rule             | Exact | Other logical | Total logical |   Rate | Unresolved |
| ---------------- | ----: | ------------: | ------------: | -----: | ---------: |
| Adjacent matches |   852 |         1,992 |         2,844 | 57.95% |         25 |
| One level        |   815 |         1,840 |         2,655 | 54.10% |         25 |
| Two levels       |   800 |         1,604 |         2,404 | 48.98% |         26 |
| Full recursion   |   800 |         1,599 |         2,399 | 48.88% |         26 |
| Revise only      |   828 |         1,841 |         2,669 | 54.38% |         25 |

For instance, in Brown `cp27` (test row 4,603, counting from one), one level
gave “He **seemed** to have leadership as well as grades.” Full recursion gave
“He **would** to have leadership as well as grades.” In `cd16` (row 851) full
recursion improved “He who has the Son has **of** life” to “He who has the Son
has **his** life.” Both readers agreed on all four judgments. Exact scoring gave
all four zero. These examples were selected after judging, with punctuation
normalized.

## Where the difference came from

The two methods chose different words on 1,015 gaps. Across all 4,908 gaps both
passed on 2,268 and both failed to demonstrate success on 2,122. Full recursion
improved one document and hurt 51. Resampling the 52 documents in pairs gave a
descriptive 95% interval of **−6.06 to −4.40 percentage points** for full minus
one level (10,000 draws with replacement, seed 20261231).

| What changed?                                |  Gaps | Words changed | Gains | Losses |  Net |
| -------------------------------------------- | ----: | ------------: | ----: | -----: | ---: |
| Deeper search first found decisive evidence  | 1,213 |           961 |   108 |    378 | −270 |
| A different branch displaced a decisive word |    54 |            54 |    23 |      9 |  +14 |

When one level had no decisive evidence, the fallback already produced **693**
logical sentences in those 1,213 cases. The newly decisive answers produced
**423**. Agreement among training occurrences selected by a few clues can leave
the proposed word incompatible with the rest of the sentence. A useful next test
is whether the remaining visible relationships reveal those conflicts before
writing.

Revisions helped in this small subset. Across all gaps, allowing only revisions
still lost to adjacent matching by 175 (85 gains, 260 losses). Most of the loss
from unrestricted search appeared by level two. Going beyond two levels changed
only 16 words, gaining one and losing six. This evaluates a rule for choosing
among relationships. A matrix can preserve all observed relationships and still
support a poor choice.

## What counted as logical?

We scored the saved predictions retrospectively. The original word passed
automatically. Two panels of 16 Sol 6.2 high readers each applied the
[rubric](rubric.md) independently to every distinct marked alternative. A
coherent reading sufficed even when it changed the message. We randomized order,
separated alternatives to the same gap across readers within each panel and hid
methods and original answers. Identical marked lines shared judgments across
methods and repeated prompts.

| Panel |   Yes | Broken grammar | Incoherent meaning | Unsure | Original controls accepted |
| ----- | ----: | -------------: | -----------------: | -----: | -------------------------: |
| A     | 2,331 |          2,904 |                341 |     19 |                  244 / 245 |
| B     | 2,322 |          2,932 |                329 |     12 |                  244 / 245 |

Each row covers 5,595 alternatives plus the same 245 hidden originals. The
panels differed on acceptance for 383 alternatives. Including uncertainty sent
400 lines to the lead model, which read them without the ballots, method labels
or answer key. It accepted 142, rejected 229 and left 29 unresolved. The lead
knew the earlier experiment and its published examples. The panels share a model
family and could share biases. The controls check rejection of original text,
leaving the rate of false acceptance unknown.

Counting unresolved as unsuccessful gives the table above. Accepting all of them
gives 2,425 for full and 2,680 for one level. Using panel A alone gave 258 net
losses and B alone gave 254. Even assigning every reviewed line whichever way
most favors full recursion, consistently across repeated uses, leaves **204 net
losses**. The opposite extreme gives 309 losses net. The resampling interval
describes document variation given these judgments. It does not measure grading
error, factual truth or preservation of Meaning.

## What we asked the writer to do

We reused the saved predictions for **all 4,908 Brown test gaps in 52
documents**. The writer saw both sides of one missing word. It had 396 separate
training documents. This tests local sentence construction. It gives no direct
estimate of how often a writer given only a prefix could continue it coherently.

The adjacent rule looks for the longest combined uninterrupted match on either
side and takes the most frequent answer among ties. The matrix asks which
training occurrences have particular words at specified distances from the gap.
A set of clues is decisive if every matching occurrence supplies the same word
and at least two documents support it. Prefer more documents, then fewer clues,
then the earliest witness. Fall back to the adjacent rule if necessary.

One level can combine up to two clues. Two levels can combine four. Full
recursion explores every useful combination. The [revision rule](../revision.md)
uses full recursion only where one level already had a decisive answer. All
rules use the same supplied tokens.

## How to check the results

[Per-question outcomes](outcomes.tsv) follow the original test order. E means
exact, Y an accepted alternative, N a rejection and U unresolved. Count E and Y
as successes. To check a gain, find a row where the new column succeeds and the
old column fails. Reverse the columns for a loss. The change column describes
the matrix decision before fallback. A newly decisive answer can repeat the
fallback.

For a full replay, follow the [original instructions](../README.md) to recreate
the prepared data and sealed test forecasts. Run from the repository root.

```sh
(cd ai/training/allpairs/condition/logical && sha256sum -c before.sha256 && sha256sum -c after.sha256)
python3 -m unittest ai.training.allpairs.condition.logical.test_logical
python3 -m ai.training.allpairs.condition.logical.prepare
python3 -m ai.training.allpairs.condition.logical.score
```

[prepare.py](prepare.py) verifies the original forecasts, recreates the
anonymous displays locally and checks the [packet hashes](packets.tsv).
[score.py](score.py) reads [the ballots](ratings.tsv) in packet order and
[the adjudications](lead.tsv) by sentence ID, then verifies the paired results.
The replay uses saved decisions. New model readings could differ. The original
collection used `--collect` to assemble the ballots and create a shuffled review
file, then `--settle` to import the lead decisions. The text stays in local
scratch storage.

## Follow-up on grammar

[What went wrong in the ungrammatical sentences?](errors/README.md)

Counting logical sentences and grammatical sentences with incoherent meaning
together gives the following results out of 4,908 per rule. The lead model
reread the 85 distinct alternatives where one reader marked G and the other M,
with methods and vote order hidden. Three were unclear. These judgments only
divide previously rejected lines by reason. They leave logical scores unchanged.
Exact matches retain their automatic pass. Unclear cases stay in the
denominator.

| Rule             | Logical | Grammatical only | Grammatical total |   Rate | Broken grammar | Unclear |
| ---------------- | ------: | ---------------: | ----------------: | -----: | -------------: | ------: |
| Adjacent matches |   2,844 |              339 |             3,183 | 64.85% |          1,697 |      28 |
| One level        |   2,655 |              316 |             2,971 | 60.53% |          1,909 |      28 |
| Two levels       |   2,404 |              245 |             2,649 | 53.97% |          2,230 |      29 |
| Full recursion   |   2,399 |              244 |             2,643 | 53.85% |          2,236 |      29 |
| Revise only      |   2,669 |              316 |             2,985 | 60.82% |          1,895 |      28 |

[Follow-up judgments and calculation](grammar.py) can be replayed with
`python3 -m ai.training.allpairs.condition.logical.grammar` after preparation.
