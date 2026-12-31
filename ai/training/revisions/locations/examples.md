# When one position makes another available

These are [development cases](README.md) selected to show successful and
unsuccessful paths. They do not supply estimates of frequency. All positions
start at zero. The marker spelling appears below to make the check intelligible.
The writer saw an opaque value there, on **both** sides. It saw no candidate
list. The isolated words and punctuation are from English Wikipedia
contributors. The linked pages identify the later revisions. See
[source details and attribution](../../corpus/revisions/README.md) for the two
tokenized releases and the missing earlier revision identifiers.

## A period helps locate a word two places away

In the
[2022 European Figure Skating Championships](https://en.wikipedia.org/w/index.php?oldid=1328079298)
passage the earlier paragraph has 19 tokens and the later one 76. The question
concerns position 11, `city`, which occurs at 67 in the new paragraph. Start
would give 11 and End 68. The nearest unique triple, and matching by order when
counts are equal, also give 68.

| Stage   | Newly useful observation        | Nearest origin for the question | Answer |
| ------- | ------------------------------- | ------------------------------- | -----: |
| Initial | `previously` went from 12 to 69 | `12 → 69`                       |     68 |
| First   | A period went from 9 to 65      | `12 → 69`                       |     68 |
| Second  | `The` went from 10 to 66        | `10 → 66`                       |     67 |

The period beside `The` makes its proposal from both sides possible. After that,
the two origins adjacent to the question predict **different** answers. The tie
rule picks the earlier one. Removing the correspondence `9 → 65` alone from
every round leaves the eventual answer at 68. Removing `10 → 66` alone has the
same effect. Either one-way expansion on its own also solved this example. The
correspondence matters to this path through the algorithm. The evidence does not
single out the return check as necessary.

## The third round disambiguates a repeated occurrence

In [Stratum](https://en.wikipedia.org/w/index.php?oldid=1326481004) the queried
`being` is at 67, flanked in the earlier paragraph by two occurrences of
`either`. The later paragraph keeps the second of these in the local sequence.
Initially, `defined` at `62 → 64` gives 69. In the first round `as` at `65 → 67`
still gives 69. On the other side of the query the matched `a` at `71 → 72`
makes `equivalent` at `69 → 70` available on the second round. The two
equidistant origins then still favor 69. The third round admits `either` at
`68 → 69`. That origin gives 68, the observed position. Prohibiting the earlier
`71 → 72` assignment alone leaves the final answer at 69.

Here the paragraphs have 128 and 129 tokens, respectively. End alone also
gives 68. A dependence on several rounds is compatible with a much simpler
solution in this example.

## The same tie rule loses a correct answer

In [The Bear (album)](https://en.wikipedia.org/w/index.php?oldid=1293249780),
the question concerns `Texas` at 20. The adjacent `Cries` at `21 → 23` puts it
at 22, exactly right. The first round matches `2005` at `18 → 16`. On the second
round `through` at `19 → 17` ties `Cries` for proximity. Choosing the earlier
neighbor now gives **18**. Material appears between `through` and the name in
the later text. Both origins are genuine literal matches and neither returned
the wrong spelling during expansion. The error comes from carrying an observed
displacement across a changed interval.

Vetoing either `18 → 16` or `19 → 17` alone restores 22. Matching by ordinal,
the nearest triple and both one-way expansions all give 18. Agreement of both
nearest sides would decline to answer.

## Replay

[Trace](trace.py) reads the exact masked request, then reveals words at the new
origins within ten earlier positions. It checks any individual removal using the
same independent Python implementation used across the corpus.

```bash
m=ai.training.revisions.locations.trace
python3 -m "$m" dev 1304688 11
python3 -m "$m" dev 1456379 67
python3 -m "$m" dev 147433 20
```

The corresponding later rows are 202053, 61814 and 28802. The
[interventions](interventions.md) compare all first-round individual removals on
every gain and every loss against the first-round result.
