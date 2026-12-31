# Can two blanks help fill each other?

[Similarity from Symbols](../../symbols.md) uses several known origins to fill
one blank. Suppose two Masses are missing. A provisional answer at either
position can serve as an origin for the other.

For example, suppose the training rows contain `the red fox ran` and
`the blue cat ran`. In `the _ _ ran`, the visible columns admit both `red` and
`blue` on the left and both `fox` and `cat` on the right. Combining the two
lists independently gives four pairs. Requiring the second Mass to have occurred
at +1 from the first leaves two. `blue fox` drops out despite being possible in
other texts.

## The experiment

We use the signed positions and counts in Part III and its same-row alignments.
The ranking, two-blank search and update rules below are experiments. They use
no dictionary or grammatical labels.

Start with each [shared mask](../corpus/prepare.py). Mask the internal
alphabetic word at distance `d` to its right if possible, otherwise to its left.
Skip the case if neither qualifies. Run separately at `d = 1` and `d = 2`. The
two samples overlap. All scores use casefolded training rows and test answers.

- In `L x y R`, both blanks use the visible origins `L` and `R`, at different
  offsets. In `L x C y R`, the first blank uses `L` and `C`, the second `C` and
  `R`. Punctuation can be an origin.
- Admit every alphabetic training Mass observed in both required positions. For
  instance, the adjacent first blank requires +1 from `L` and −2 from `R`. The
  observations can come from different training rows.
- Compare lists of counts by sorting each from least to greatest and taking the
  lexicographically largest list. Thus the weakest count comes first, followed
  by the next weakest, and so on. Retain every tie.

### Independent fills and a direction control

**Columns** compares the two counts for each blank independently. **Signed**
chooses the best pair using all four counts plus the count of `y` at `+d` from
`x`. This fifth count must be positive. Observing `x` at `−d` from `y` is the
very same fact and contributes only once. **Reverse** changes just the fifth
test to `−d` from `x`. If no pair passes, keep Columns.

Pooling only the four visible counts gives exactly the independent winners. To
see why, adding the same counts to both sorted lists preserves which list wins.
The smallest count at which their multiplicities differ stays the same. So the
fifth relation accounts for any change from Columns to Signed.

### Same-row evidence and reciprocal updates

**Rows** prefers each Mass with the most observations satisfying both visible
origins in one row. Break ties with Columns, still independently.

For **Aligned**, require the signed relation and at least one observation of the
two candidate Masses together with one visible origin, all at the specified
offsets. Rank by a list containing the two Rows counts and one count for each
joint observation pattern. For `L x C y R` the list covers `L x C`, `C y R`,
`L x _ y`, `x _ y R` and `x C y`, where an underscore accepts one arbitrary
symbol. Different patterns can have different witnesses. Break ties with Signed.
Search every eligible pair.

**Update** starts at Rows. Hold either proposed Mass fixed at its position and
reconsider the other. Select the best Aligned pairs reachable this way.
**Fixed** repeats until the winning set stops changing. If there is no eligible
move, retain the current proposals. Aligned likewise falls back to Rows when it
finds no eligible pair.

After one successful update the current pairs themselves remain eligible. A
subsequent change either raises the score or adds ties at the same score. The
finite list of candidate pairs therefore guarantees termination. A stronger pair
elsewhere can remain unreachable. No proposal changes the training counts.

### Two worked examples

Consider Brown development sentence 3274 from document `cj71`. No training row
matched `intelligence _ just _ important`, even allowing arbitrary Masses at
both blanks. Independent columns admit 150 combinations, of which 131 have the
signed relation and 17 have a joint witness. Only two patterns in the five-count
list contribute to the following proposals.

| Proposal     | Count of `x just y` | Count of `x _ y important` |
| ------------ | ------------------: | -------------------------: |
| `and`, `the` |                   0 |                          1 |
| `is`, `the`  |                   4 |                          1 |
| `is`, `as`   |                   4 |                          2 |

Holding `the` fixed changes the first proposal from `and` to `is`. Holding `is`
fixed then changes the second from `the` to `as`, recovering
`intelligence is just as important`. Even `just as important` was absent from
training.

In sentence 4089 from `ck28`, `put _ _ beside` begins with `the`, `down`. The
first update gets the original `it`, `down`. The next changes this to `it`,
`out`. The training text contains `put it down` twice, `put it out` three times
and `it out beside` once. It never has `it down beside`. Better support can move
away from the author's answer.

## Held-out results

We chose these rules on Brown development data and trained each corpus's matrix
separately. Only the visible origins enter the completion routine. The original
words serve for scoring and checking training overlap. The number after a corpus
is `d`. In each cell the first number counts **exact pair credit**. The
percentage in parentheses counts **individual words recovered** out of twice the
number of cases. A tie among `k` winning pairs earns `1/k` exact credit if the
original is among them. Word credit likewise averages over ties. If either
candidate set is empty, all methods abstain on both blanks and earn zero. The
denominators include those cases and unseen answers.

| Rule    | Brown 1 (4,723) | Brown 2 (4,664) | Books 1 (3,843) | Books 2 (3,717) |
| ------- | --------------: | --------------: | --------------: | --------------: |
| Columns |  62.83 (10.75%) |     92 (14.09%) |     74 (12.47%) |    117 (16.80%) |
| Reverse |   24.33 (8.22%) |     86 (13.05%) |      39 (8.77%) |     85 (14.29%) |
| Signed  |      80 (9.13%) |     95 (13.54%) |     93 (10.58%) |    113 (15.42%) |
| Rows    |  97.83 (11.19%) |    125 (15.82%) |    130 (14.55%) |    163 (19.89%) |
| Update  |    127 (10.51%) |    151 (15.66%) |    172 (13.27%) |    230 (19.94%) |
| Fixed   |    127 (10.45%) |    151 (15.43%) |    169 (13.14%) |    230 (19.81%) |
| Aligned |    135 (10.41%) |    153 (14.95%) |    190 (13.21%) |    236 (19.64%) |

Signed beat Reverse in all four comparisons. The signed relation alone improved
on Columns most for adjacent blanks. Across a visible middle symbol, it gained
three pairs on Brown and lost four on Books.

Aligned recovered both original Masses more often than Rows on every set. It
also recovered fewer individual words on every set. For example, on Brown 1 the
pair recovery rate went from 2.07% to 2.86%, but cases with exactly one correct
word fell from 861.67 to 713.25 in expectation over ties. This is a tradeoff
between two completion goals.

As a post hoc check, we summed exact credit within each document. Relative to
Rows, Aligned gained on 25 of 52 Brown documents and lost on one at distance 1.
At distance 2 it gained on 29 and lost on 10. It gained at both distances on
each of the two held-out books.

Most of the benefit of reciprocal inference appeared in the first update. In
table order, 119, 274, 135 and 288 cases changed again after that. No search
needed more than five changes. The extra passes helped on individual examples
but never increased overall exact credit here.

### Where do original answers disappear?

Answered counts cases with candidates at both blanks. The next four columns
track the original pair across all cases through successively stronger
requirements, before fallbacks. Known means both Masses occur in training.
Admitted means both fit their visible origins. Signed also requires their
relative placement. Witnessed further requires a row with both Masses and a
visible origin. The last column gives the median candidate pair counts at the
latter three stages on the same answered cases, including later zeros.

| Set     | Answered | Known | Admitted | Signed | Witnessed |            Median pairs |
| ------- | -------: | ----: | -------: | -----: | --------: | ----------------------: |
| Brown 1 |    4,080 | 4,427 |    1,092 |    925 |       793 |       1,800 → 610 → 111 |
| Brown 2 |    3,776 | 4,358 |    1,052 |    827 |       682 |        926.5 → 402 → 92 |
| Books 1 |    3,596 | 3,663 |    1,588 |  1,461 |     1,305 | 9,882.5 → 2,570 → 415.5 |
| Books 2 |    3,368 | 3,558 |    1,609 |  1,354 |     1,188 |     3,710 → 1,378 → 326 |

The biggest loss occurs when requiring both placements for each Mass. An
observed position is positive evidence. An absent position may simply be missing
from the sample.

### New combinations

A new window is an entire four- or five-token local answer absent from training.
A new pair means the two original Masses never occurred in the required order at
distance `d`, even with other surrounding symbols. The table gives exact pair
credit on each subset.

| Set     | New windows |  Rows | Update | Fixed | Aligned | New pairs | Rows / Aligned |
| ------- | ----------: | ----: | -----: | ----: | ------: | --------: | -------------: |
| Brown 1 |       4,465 | 39.83 |     47 |    47 |      48 |     1,831 |          0 / 0 |
| Brown 2 |       4,618 |   104 |    124 |   124 |     126 |     2,236 |          2 / 0 |
| Books 1 |       3,308 |    21 |     35 |    34 |      44 |       968 |          0 / 0 |
| Books 2 |       3,593 |   130 |    171 |   168 |     170 |     1,328 |          2 / 0 |

Aligned still improved over Rows on new windows in all four sets. Yet on Brown
1, 87 of its 135 exact hits came from just 258 repeated windows. Every
successful update uses an observed pair at the required distance, so iteration
alone cannot propose a new pair. Only a fallback can supply one.

### How much of a new window had appeared before?

We [checked the saved test predictions](overlap.py) after seeing the results.
Drop either outer token from the original window. For example, training could
contain both `the red fox` and `red fox ran` in separate rows without ever
containing `the red fox ran`. Each shorter span includes **both** answers. At
distance 2 the spans are `L x C y` and `x C y R`.

Each cell gives the number of new windows and, in parentheses, exact pair credit
for Rows → Aligned. The three groups partition the new windows above.

| Set     | Neither span seen |    One span seen | Both spans seen |
| ------- | ----------------: | ---------------: | --------------: |
| Brown 1 |     3,103 (1 → 0) | 1,144 (6.33 → 7) | 218 (32.5 → 41) |
| Brown 2 |   4,306 (51 → 53) |    289 (44 → 59) |     23 (9 → 14) |
| Books 1 |     1,824 (1 → 0) |    1,126 (6 → 5) |   358 (14 → 39) |
| Books 2 |   3,032 (51 → 51) |    503 (60 → 86) |    58 (19 → 33) |

For adjacent blanks, the net gain was concentrated where both spans had
occurred. Aligned requires at least one such span, except when it falls back to
Rows. Across a middle Mass, Aligned can also use witnesses such as `L x _ y`
with a different middle. Yet when **`x C y` itself was new**, Rows → Aligned
fell from 18.5 to 4 on 3,695 Brown cases and from 15 to 7 on 2,381 Books cases.
Even among the cases where the original pair still met the Witnessed
requirements, credit fell from 11.5 to 3 on 126 Brown cases and from 11 to 7 on
187 Books cases. Ranking alone can lose an answer that remains eligible.

These overlap checks use the hidden answers for analysis. We also checked a
condition observable from the prompt alone. Had any training row contained the
visible origins in place with **any** two alphabetic fillers? Where none had,
Rows → Aligned still rose from 38.83 to 45 on 2,079 Brown 1 cases, 88 to 116 on
3,943 Brown 2 cases, 20 to 43 on 1,095 Books 1 cases and 120 to 158 on 2,715
Books 2 cases. Thus the method can complete an unfamiliar frame by reusing
familiar fragments. Exact recovery leaves open which other completions have
suitable Meaning.

## Reproduction

Run these from the repository root after preparing the shared corpora.

```sh
python3 -m unittest ai.training.joint.test_run
python3 -m ai.training.joint.run brown dev
python3 -m ai.training.joint.run brown test
python3 -m ai.training.joint.run books test
python3 -m ai.training.joint.overlap
```

Each prediction run writes one JSON line per trial in
`tmp/symbols/joint/{corpus}-{split}-{distance}.jsonl`, including every tied
choice, the zero-based sentence and first blank indices, and whether the answer
pair and full four- or five-token window occurred in training. The final command
checks the saved test trials against the shared masks and prints the overlap
breakdown for Rows, Update, Fixed and Aligned.

To try a case, pass the nearest visible Masses in casefolded form. Use an empty
middle string for adjacent blanks.

```python
from ai.training.joint.run import Matrix

with open("tmp/symbols/brown/train.txt", encoding="utf-8") as train:
    matrix = Matrix(train)
frame = ("intelligence", "just", "important")
print(matrix.fill(*frame).choices)
print(matrix.witnesses(frame, "is", "as"))  # [0, 2, 4] for L x _ y, x _ y R, x C y
print(matrix.fill("put", "", "beside").choices)
```
