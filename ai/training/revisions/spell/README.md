# What one letter can tell us about the next word

Take the old phrase `Prime Minister`. Someone supplies `prime`. Can we predict
`minister` before seeing the next letter? If we supply `Go` in place of the
start of `GOVERNMENT`, can the very same observation about two successive words
help complete the inside of a word?

[Similarity from Symbols](../../../symbols.md) proposes that we discover
relationships from the positions of visible Masses. Here we use two versions of
a passage as two observations of a common arrangement. We look for the
characters that can occupy the same place in changing spellings, then use the
discoveries as new evidence of Mobility.

## Try it

From the repository root, with Python 3.12 or newer and no download, run

```sh
python3 -m ai.training.revisions.spell 'Prime Minister resigned in June .' 'prime'
python3 -m ai.training.revisions.spell 'GOVERNMENT approved the request .' '' --typed Go
```

These invented prompts illustrate what the small
[published tables](results/letters/initials.tsv) learned from real changes.

| Supplied text | Evidence used                               | Response                          |
| ------------- | ------------------------------------------- | --------------------------------- |
| prime         | Continue after the corresponding old word   | Minister resigned in June .       |
| prime         | Compare the two initial letters' positions  | minister resigned in June .       |
| Go            | Change just the observed character          | GoVERNMENT approved the request . |
| Go            | Reapply the decision observed within words  | Government approved the request . |
| Go            | Reapply the decision observed between words | Government approved the request . |

The small demonstration uses the learned character links and the decisions for
two consecutive positions. The broader [writer](demo.py) also uses exact
spellings, word pairs, spacing and earlier changes in the supplied paragraph. It
needs the full local tables.

After [preparing those tables](reproduce.md), a second example tests a word
boundary where the choice can reverse the meaning.

```sh
python3 -m ai.training.revisions.spell.demo \
  "The road isn't closed today ." 'The road is'
```

The control continues with `closed today .`. The writer gives
`not closed today .`. The space in the supplied prefix has arrived before the
old word ended. The remaining characters are `n't`. In the training observations
with this remaining suffix, the next word was `not` on 8,942 of 9,175 pages.
Recovering this word preserves a distinction that matters without requiring a
supplied rule for negation. This example alone cannot tell us whether the reader
can recognize a contradiction.

## A letter relationship without a supplied alphabet

We used [two releases of English Wikipedia](../../corpus/revisions/README.md).
The [training records](results/totals.tsv) contain 31,396,804 corresponding
paragraphs, with 2,312,988,899 older and 2,345,474,088 later tokens. Of these
paragraphs, 21,778,454 are identical. Align by the words just before a change.
When the words after it also agree, look inside the expression between them.
Across different words, count which letters exchange places.

Require the most widely attested partner to choose the original letter on the
return trip. Use only single-letter changes at the **start** of words. There are
exactly 26 [mutual pairs](results/orientation.tsv), corresponding to all 26
uppercase and lowercase pairs of ordinary English spelling. The writer sees
Unicode letters and their positions. Case labels enter afterward for checking.
At interior positions there are 17 mutual pairs, only ten of them case partners.
At the last position there are eight pairs and none are case partners.
[Compare the inventories.](results/orient.tsv)

Now compare the share of each letter's occurrences at the start of a token. The
higher share identifies the capital in all 26 pairs. Choosing the rarer letter
gets 25, reversing J and j. The frequency comparison is strong enough that an
application needs to beat it before claiming the direction rule made a practical
difference.

## Crossing the word boundary

Call the member with the higher Start share **+** and its partner **−**. For
example, 87.98% of occurrences of `A` are at Start, compared with 25.03% of
occurrences of `a`. Suppose one character has just changed to its partner. Does
the next character change too? Ask the same question about two consecutive
words, observing only their initial letters.

| Old signs | Second change inside a word | Second change between words |
| --------- | --------------------------: | --------------------------: |
| + +       |              5,821 of 8,384 |           61,778 of 104,934 |
| + −       |               73 of 204,235 |               70 of 139,823 |
| − +       |                   58 of 411 |               123 of 22,925 |
| − −       |            4,496 of 104,607 |            16,472 of 79,508 |

Each cell counts just the first eligible observation per training page. Both
sets of [observations](results/letters/initials.tsv) give a majority for a
second change in exactly one row. This explains why the two ways of completing
`Go` above agree. They can make identical decisions even where the rates differ
substantially.

## When a new link enables another

Hide all direct evidence touching one quarter of the characters. Take examples
with several changes, and explain the corresponding positions with known links.
If only one change remains unexplained, let it vote for a new link. We need
three pages and two old expressions in **each** direction. New pairs become
usable on the next pass.

With 1/32 of the training pages and one fixed mask, we saw the following
[sequence](results/dependencies.tsv).

| New link | Pass | Pages supporting the forward direction before and after the previous pass | Pages supporting the return |
| -------- | ---- | ------------------------------------------------------------------------- | --------------------------- |
| U ↔ u    | 2    | 10 → 44                                                                   | 2 → 10                      |
| Q ↔ q    | 3    | 9 → 11                                                                    | 1 → 3                       |

Removing U ↔ u alone from the second pass prevents the third-pass discovery. At
1/128 an analogous intervention removes C ↔ c and prevents V ↔ v. These are
interventions on the available evidence. They do not establish a causal relation
between the English letters themselves.

## A problem with having just one partner

At 1/128 and 1/32 of training, every one of
[16 additional assignments](results/stability.tsv) gained correct ASCII case
partners on later passes. Across those same assignments at full size, later
passes added zero correct ASCII partners and 20 wrong ones. Some apparent errors
are real relationships of another kind. When we hide a, for instance, A can
become paired with Á. Insisting that each symbol have only one partner then
blocks A ↔ a.

We repeated the same test with [one condition changed](additional.py). Allow an
exchange when **one** endpoint is still unpaired. Preserve every earlier
exchange, and take the first new partner of each hidden glyph as its answer.
Across the 16 full-sized assignments, this repaired all 107 cases where the
expected partner was already occupied. One other correct answer was lost. The
total rose from 725 to 831 correct out of 832 directed ASCII questions. The
[extra links](results/conflicts.tsv) also include many outside that alphabet.
The 16 assignments reuse the same pages.

See the [design](plan.md), [development observations](development.md),
[reading instructions](judge.md) and [reproduction guide](reproduce.md) for the
prompts, controls, measurements and checks.
