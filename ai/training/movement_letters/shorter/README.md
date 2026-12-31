# When a mover leaves just one letter

```text
shesexplainedtheproblemtohim.
```

Can we use what we learned from [the earlier exchanges](../README.md) to turn
this into a question? No spaces or apostrophes survive in the input or training
letters. The old writer saw `s hes`. We can now get

```text
has she explained the problem to him ?
```

Here is how the program reached a reading of
[CH's statement](https://tatoeba.org/en/sentences/show/8513697). In the training
letters, sundown supplied both
[`hesbeensentoff.`](https://tatoeba.org/en/sentences/show/8888179) and
[`hehasbeensentoff.`](https://tatoeba.org/en/sentences/show/8888180). Hold `he`
and `beensentoff` still. Between them we see `s` in one place and `has` in the
other. By itself this proves very little. In the same search we found **many
more** instances where the alternative to `s` was `is` or even `was`.

## Which readings have different positions?

For each opening A and mover H discovered [in the raw letters](../plan.md), look
for a shorter ending X of H in these alignments.

```text
A X T .     A H T .     H A T ?
```

A contrast is the first form and either of the others with the same remaining
letters T. Try all divisions within [the original limits](plan.md). Require at
least 100 contrasts for X and H pooled across A. Then use X itself to find
additional H. For these, also require H separately as an inferred unit and at
Start before at least two different A in questions. This uncovered `had`, with
120 statement contrasts and six different openings following it in questions. It
had no exact original exchange. For instance, compare
[CH's `idbetteraskher.`](https://tatoeba.org/en/sentences/show/3920261) and
[CM's `ihadbetteraskher.`](https://tatoeba.org/en/sentences/show/836102).

Call the first unit of T in a training contrast U. Keep any leftover letters of
the initial unit cut by the end of AX. For example, if the original division
began with `idlike`, U is `like`. Consider the different U following each
possible H in those contrasts.

| X  | H     | Contrasts | Distinct U | Also seen with the most common H |
| -- | ----- | --------: | ---------: | -------------------------------: |
| s  | is    |     3,814 |        951 |                                — |
| s  | was   |     1,744 |        629 |                              417 |
| s  | has   |       277 |         83 |                               29 |
| re | are   |     1,886 |        639 |                                — |
| re | were  |       623 |        291 |                              218 |
| d  | would |       428 |         36 |                                — |
| d  | had   |       120 |         17 |                                1 |
| m  | am    |     1,985 |        573 |                                — |
| ll | will  |     1,125 |        198 |                                — |
| ve | have  |       704 |        141 |                                — |

Keep the most common H and any alternative with **more than half its distinct
following units outside the common H's set**. In this experiment that retains
`has` and `had` as additional readings. This rule is a hypothesis inspired by
[Similarity by Set of Positions](../../../symbols.md#2-similarity-by-set-of-positions).
There is no general reason an uncommon Meaning must have more distinct positions
of its own than shared ones.

Now use another source of evidence. Across the whole training corpus with
[Nested divisions](../methods.md), ask whether we have seen **A H U at Start**
for any of the known A. Prefer H with such a witness, breaking ties by the
number of contrasts above. We call this procedure Matrix.

- In the opening example there was **no** paired shortening with `explained` as
  U. But at Start we found `explained` four times after an A and `has`, once
  after an A and `was`, never after an A and `is`. One
  [training statement by CK](https://tatoeba.org/en/sentences/show/2956897)
  began `Tom has explained`. Matrix chose `has`, separated `she` and moved `has`
  to the front.
- The same counts, **four, one and zero**, applied to `aflat`. For
  [CM's statement](https://tatoeba.org/en/sentences/show/9009578) we got
  `has that aflat out lie ?`. The reading of the Mass after `thats` matters.
  Mistaking `a flat` for one unit made a very different context look the same.
- For [CK's `I'd heard`](https://tatoeba.org/en/sentences/show/2538956), `heard`
  had ten such positions after `had` and none after `would`. The result was
  `had i heard you were on the waiting list ?`.

## Is this even a shorter form?

We require at least three contrasts for AX. That leaves 44 spellings. In a new
statement accept AX occupying one or two initial inferred units. When AX ends
inside a unit, require the remaining part of that unit to appear as U in a
training contrast for X. In the two-unit interior case, the first division must
fall inside A. These choices came from development errors.

Here is the check on **all 176,899 nonempty period-ending test rows**. The
reference is a single original initial word with letters on both sides of an
apostrophe. This counts a spelling even when it expresses possession or is
otherwise unsuitable for expansion. There were 20,199 such rows, 17,217 with one
of our 44 spellings.

| Where AX can end                   | Recognized | Matched initial word | Correct cuts added / all added | Correct removals / all removed |
| ---------------------------------- | ---------: | -------------------: | -----------------------------: | -----------------------------: |
| Anywhere in the letters            |     33,863 |               17,210 |                 1,252 / 17,326 |                 1,929 / 12,077 |
| First unit                         |     15,248 |               14,996 |                              — |                              — |
| First or second unit boundary      |     16,433 |               15,949 |                              — |                  1,133 / 1,185 |
| Also allow supported interior cuts |     17,418 |               16,883 |                      934 / 985 |                  1,165 / 1,217 |

Treating the last row's AX as a single first unit added 1,002 fully correct rows
and lost 14 relative to the initial divisions. Doing it with raw prefixes alone
gained 1,149 and lost **5,005**. For example, the letters of `I don't` can be
mistaken for `I'd` followed by `ont`.

Even the right spelling can have another use. For
[Ergulis's statement](https://tatoeba.org/en/sentences/show/10683251) the new
reading gave `is tom attitude annoys me ?`. How could we tell the `s` belongs
with `tom`? Try two further observations.

1. `toms` survives intact immediately after a mover with another unit still to
   come 773 times. It participates in 618 short-form contrasts.
2. `attitude` occurs 38 times immediately before a mover and seven times
   immediately after one.

When both comparisons favor retention or tie, keep the earlier writer's
proposal. This **Guard** gave `does toms attitude annoy me ?`. This is a
positional test of an interpretation, with errors in both directions. It does
not assign a formal meaning to the apostrophe.

## Two checks on Meaning

**Independent links.** We found 784 distinct spellings in the Tatoeba test split
where a direct or shared translation link connected an initial joined word to a
two-word version with the rest unchanged. We required the entire **statement**,
allowing any linked expansion, including unfamiliar ones. Matrix got 692 of 784
correct letter strings, 426 with all spaces. Choosing the most frequent H alone
gave 679 and 417. Simply expanding every raw prefix gave 694 and 421. That works
well when the test itself supplies known expansions. The boundary results above
show what that misses.

**Writing questions.** On the previous blind challenge of 227 agreed joined-word
prompts, the [earlier writer](../writing.md) got 28 exact question letter
strings. With the most frequent expansion it got **188**, Matrix **192**, and
Guard **203**. Only **97** of those last answers had all the spaces right. We
also obtained **1,600 new blind readings in duplicate**. After setting aside the
cases Guard retained, where positional evidence switched the most frequent H to
`had` or `has`, the correct questions rose from 10 to 242 of 280. Those cases
were heavily concentrated on `better` and `been`. Most of the 128,453 available
inputs gave this rule no occasion to act.

What if we also reconsider where the next word begins or ends?
[Using positions after H](../compete/README.md) let the writer revise its
reading of `aflat`. Changing H itself this way turned out to be rare.

See [the comparisons, coverage and limits](checks.md),
[the plan before scoring](plan.md), and [the replay commands](replay.md). All
linked Tatoeba examples are from the credited authors under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/). We stripped
capitalization, spaces and internal punctuation and show our own modifications.
