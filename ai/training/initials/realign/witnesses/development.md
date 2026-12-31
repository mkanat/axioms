# What the second article can settle

The [main comparison](plan.md) holds the written short form fixed. When two
subsets of words spell those same letters, how can we test where the name
starts? The examples below come from the development articles. They illustrate
both the value and the limits of a second observation. Coordinates identify the
zero-based paragraph and opening parenthesis column in the
[prepared splits](../../../corpus/articles/README.md).

## A change of origin

At development row 19314, column 17, the interval is
`Office of the High Commissioner for Human Rights ( OHCHR )`. Two selections
give the same short spelling.

| Choice            | Bits       | First word | Remaining words contributing letters |
| ----------------- | ---------- | ---------- | ------------------------------------ |
| Nearest           | `1011011`  | of         | High Commissioner Human Rights       |
| Learned positions | `10011011` | Office     | High Commissioner Human Rights       |
| Skip only `of`    | `10011011` | Office     | High Commissioner Human Rights       |

Training row 57274442, column 115, writes the initials first and puts the longer
span including `Office` in parentheses. The visible pair of marks settles the
**written extent** of that occurrence. No choice of a contributing initial in
the second article was needed. Merely finding another copy of the original word
order would also find its shorter suffix starting with `of`.

## Four cautions

- In development row 34078, column 10, the expansion of `IPO` begins with
  lowercase `initial public offering`. Favoring capitalized words selects an
  earlier `In`. Ten different pages give the lowercase span in reverse order.
- Training rows 32767468 and 28693023 support `Officer of the Order of Canada`
  for `OC` at development row 71057, column 123. The sole matching article title
  instead starts at `Order`. Across 649 queries with both a unique Reverse label
  and a unique title, this is the only disagreement. The article title can
  identify the honor without giving the full wording of its rank.
- At development row 1646545, column 9, Reverse marks
  `Transparency and Openness Promotion` for `TOP`. Twenty-two training pages
  start a paragraph with the same longer wording as the query, including
  `The journal has implemented the`. This is the only disagreement among 803
  queries with a unique Reverse and a unique Start. Repeated introductory
  wording can make an incorrect boundary look well supported.
- Training row 54756106, column 20, marks `GNU General Public License` for
  `GPL`. At development row 533191, column 91, choosing the final three words
  also spells the initials. The boundary evidence alone cannot tell which word
  contributed `G`.

## Why add the one-word control?

Of 3,153 queries with a choice of first word, 1,062 had a unique Reverse label
and 1,408 a unique Start label. Reverse supplied 413 additional cases without a
unique title. Distinct sources need not imply distinct authors, independent
wording, or fresh vocabulary.

On Reverse, single matched 1,053 starts against 1,019 for nearest. All 34
changes of start were gains. In 31 of these the short spelling began with `O`,
even though only 53 queries began with that letter. This prompted the
[separate sensitivity check](sensitivity.md). Skipping the literal word `of`
alone recovered 1,050 starts. The learned choice gained four and lost one
against it.

Training on portions 0 and 1 and obtaining witnesses solely from 2 and 3 gave
790 correct out of 798, against 765 for nearest and 787 for the one-word
control. Excluding all examples from the same half of the short-spelling
inventory as the query reduced the score to 784. This further exclusion also
removes many unrelated examples. Outside `O`, it gained three and lost six
against nearest. These small differences motivated separate reporting of
transfer and concentration in the test check.

See [coverage](dev.coverage.tsv), [evidence agreement](dev.sources.tsv),
[paired scores](dev.scores.tsv) and [the one-word control](dev.of.tsv).
