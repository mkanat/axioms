# Can an earlier passage tell us which Mass fits now?

[Similarity from Symbols](../../symbols.md) aligns occurrences by Mass and
combines signed positions relative to several origins. Here we ask whether
Mobility observed earlier in the **same document** can resolve a choice left
open by the other documents. This is a hypothesis about consistency of usage. It
requires no starting Meaning associations.

Earlier positions help most when a three-token sequence repeats. They also
recover words absent from training. Letting guesses stand in for observations
gives mixed results and can propagate an error to the next blank.

The [full-scale comparison](scale/README.md) repeats the article test on all 99
million training tokens and independently checks 2.38 billion book tokens. It
also tests open continuations. [Write from a prefix](scale/steps/README.md) to
inspect the supporting rows, or see how adding one more origin changes
repetition and exact recovery.

## How the evidence is used

Take the visible origins in `A L ___ R B`. Search observed alphabetic fillers
with at least one matching neighbor, `L` or `R`. Keep occurrences matching the
most signed offsets among +2, +1, −1, −2 relative to those four origins. Break
ties by how many of the two adjacent positions match. Count each surviving
occurrence once. The resulting set can contain several Masses with different
counts. A choice within one set takes the highest count, sharing credit equally
across tied winners.

We build these sets separately for training, the visible document so far, and
its most recent passage. A passage spans 16 preceding rows in Brown and Books,
two preceding paragraphs in WikiText. Each offset stays inside one row.
Punctuation occupies positions. In the main experiment we casefold, predict
before adding the current row, and permanently leave **every** previous blank
empty, preserving its position. History resets at each document boundary.

The following rules extend the paper. We compared several ways of handling
disjoint sets, repetitions and ties on development data before fixing these
rules for testing.

- **Agreement** first intersects the training and document sets, then uses the
  training counts among shared Masses. When disjoint, an equally strong or
  stronger document alignment wins, preferring the passage at equal strength.
  Otherwise we restrict the training set to Masses seen anywhere earlier in this
  document, if possible. This last restriction alone is **recurrence**.
- **Independent cells** keeps the recurrent training candidates matching the
  largest number of local `M` cells, allowing different witnesses. **Joint**
  asks for the training/document intersection. Both break ties by training
  counts and fall back to recurrence. Neither can introduce an unseen Mass.
- **Previous**, **passage** and **document** each compare one scope to training
  by alignment strength, preferring the local scope on ties. **Nested** compares
  all three scopes in passage, document, training order for ties. **Pooled**
  counts the training and document witnesses together.
- **Shuffled** runs Agreement after permuting visible alphabetic words within
  each earlier row. **Unrelated** substitutes one successive training row per
  earlier row, hiding one internal word if the original had a blank and the
  substitute allows one. This matches row counts, can cross training document
  boundaries and cannot supply unseen words.

## How much does the document help?

Agreement raises exact recovery from **17.81% to 20.53%** on Brown, **22.90% to
27.05%** on Books and **20.29% to 26.89%** on WikiText. The table gives total
top-choice credit on the shared test blanks. A tie containing the original word
earns 1 divided by the tie size. A miss or abstention earns zero. A different
word may still make good English.

| Evidence or choice                  | Brown (4,908) | Books (3,983) | WikiText (1,952) |
| ----------------------------------- | ------------: | ------------: | ---------------: |
| Most frequent visible document Mass |        280.46 |        168.00 |           145.00 |
| Training only                       |        873.91 |        912.27 |           396.04 |
| Recurrence                          |        927.23 |        921.02 |           416.20 |
| Independent cells                   |        947.05 |      1,004.63 |           433.02 |
| Joint                               |        944.70 |        997.93 |           441.52 |
| Previous row                        |        890.25 |        931.70 |           430.84 |
| Passage                             |        929.36 |        963.50 |           439.31 |
| Document                            |        953.48 |      1,043.06 |           506.29 |
| Nested                              |        950.15 |      1,041.72 |           505.82 |
| Pooled                              |        954.35 |      1,063.95 |           501.08 |
| Agreement                           |      1,007.55 |      1,077.52 |           524.82 |
| Agreement with shuffled words       |        831.09 |        774.70 |           361.39 |
| Agreement with unrelated rows       |        839.05 |        873.93 |           380.15 |

Agreement beats training alone on 44 of 52 Brown documents, both books, and 43
of 59 articles. It gives 958, 1,036 and 510 unique correct answers, with 983,
642 and 341 ties and 9, 0 and 5 abstentions respectively. The document helps
much more than the nearest paragraph in WikiText. Independent cells and joint
witnesses both help relative to recurrence, with no consistent winner.

Agreement differs from Joint only where no candidate is shared and local
alignment is at least as strong as training. Letting a local candidate enter in
these cases adds 62.85, 79.59 and 83.30 credits respectively. This is the step
that admits previously unseen words.

| Training exposure                     |     Brown |     Books |  WikiText |
| ------------------------------------- | --------: | --------: | --------: |
| 1–10 occurrences, training only       |  2.08/460 |  1.00/188 |  3.98/189 |
| 1–10 occurrences, Agreement           | 15.50/460 | 31.50/188 | 18.62/189 |
| Unseen, Agreement                     | 11.50/176 |  22.58/94 | 12.00/119 |
| Unseen yet visible earlier, Agreement |  11.50/58 |  22.58/72 |  12.00/65 |

An unseen Mass can enter only through a visible occurrence. WikiText row 405
recovers `temnospondyls` using alignments in rows 402 and 403. Each supplies
three of four required positions. Training alone chooses `they`.

## Does the answer have to repeat?

Two ways of asking this question give different results.

1. **Before seeing the answer**, check whether any visible word in the earlier
   document filled `A L ___`, `L ___ R` or `___ R B`. If none did, Agreement
   still raises credit from 631.82 to 667.19 on 3,288 Brown blanks, 151.69 to
   157.57 on 712 Books blanks and 194.76 to 204.69 on 946 WikiText blanks.
   Simple recurrence alone gives 672.14, 155.23 and 199.72.
2. **After scoring**, check if any such triple occurred with the actual answer.
   Where it did, Agreement gains 136.18 credits on 370 Brown blanks, 225.69 on
   1,470 Books blanks and 136.76 on 403 WikiText blanks. Across the remaining
   4,538, 2,513 and 1,549 blanks it loses about 2.55, 60.45 and 7.99 credits
   respectively. These remaining cases include misleading prior fills with
   _other_ words. This split cannot be used to choose a rule.

Across the three tests, 48 training-unseen targets get at least partial credit.
Of these, 46 repeat a triple. The two exceptions in `--changes` are Brown names.
Row 5136 gets `Langford` after `Miss`. Row 5241 has
`letter from Hanford College ,`. In row 5352, `anything from ___ yet ,`,
`Hanford` still fits +1 relative to `from` and −2 relative to the comma. The
last 16 rows supply no match.

In WikiText row 339, `the National ___ War Naval`, the best training alignments
favor `world` (47 witnesses) over `civil` (20). Seven earlier article alignments
support `civil`, including `the American Civil War`. The positions +2 relative
to `the` and −1 relative to `war` survive the changed intervening word. Neither
of the two preceding paragraphs supplies a match.

In row 140, training correctly selects `Cross` for `American Red ___`. The
article had mentioned sea spray. The strongest local and training sets are
disjoint, and `sea` alone among the training candidates has recurred. Agreement
gives `American Red Sea`. Local usage narrows Mobility, but topic recurrence
alone can point to a different Meaning.

## Should we put our own answers back into the document?

In an exploratory follow-up after the test above, a separate copy of the
document gets each **unique** prediction, right or wrong. This supplies both new
fillers and new origins for later blanks. Ties and abstentions stay empty. The
reference answer never enters either history.

| Test     | Correct / unique proposals | Changed winning sets | Gains / losses | Credit without → with feedback |
| -------- | -------------------------: | -------------------: | -------------: | -----------------------------: |
| Brown    |                955 / 3,917 |                  184 |        17 / 26 |            1,007.55 → 1,005.03 |
| Books    |              1,044 / 3,351 |                  173 |        25 / 21 |            1,077.52 → 1,085.02 |
| WikiText |                508 / 1,605 |                   17 |          2 / 4 |                524.82 → 523.15 |

Most changes leave recovery credit unchanged. The gains and losses count blanks
where credit increases or decreases, including partial credit. Reinserting every
unique guess gives no consistent improvement.

We also ask about the next blank with just the previous guess removed, keeping
the rest of its row and all older guesses fixed. Correctness labels only group
the results for scoring. Among 2,930 Brown cases following a wrong guess, 10
winning sets change, losing credit three times and gaining none. In Books, none
of 2,305 such cases changes despite 173 cumulative changes. In WikiText, one of
1,064 changes without affecting credit.

Brown row 1519 gets `the means of self-destruction` where the author used `for`.
Keeping that guessed `of` changes row 1520 from `the means to destroy itself` to
`the means of destroy itself`. The system has given a guess the same standing as
an observation.

A correct guess can also mislead as an origin. In WikiText row 954, restoring
the correctly predicted `I` in `NCAA Division I All` makes `All` a candidate
after `Division I`. Row 955 then gets `All` in place of the correct
`Heavyweight` before `Champion`.

## Reproduce

From the repository root after [preparing the corpora](../corpus/README.md), run

```bash
python3 -m unittest ai.training.passages.test_run
for corpus in brown books wiki; do
  python3 -m ai.training.passages.run "$corpus" test
  python3 -m ai.training.passages.feedback "$corpus" test
done
```

Use `dev` in place of `test` for development. Add `--changes` to `run` to see
Agreement gains or losses, or to `feedback` to see how the previous guess
changes the next decision. Row indices start at zero. We use all Brown and Books
training rows and the first 304 complete WikiText training articles (1,000,757
tokens), stopping after crossing one million tokens.
