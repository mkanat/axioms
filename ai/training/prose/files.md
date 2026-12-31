# Shared writing positions for the 2026 prose test

Only unlabelled prose and paragraph and article boundaries are available when
writing. Each request is an independent opening. The simplest writer can see
only the prefix of the current paragraph. The history experiment also has all
earlier paragraphs in the current article as originally written. No later text,
number of positions left, title, link, heading, article ID, section type or
outcome is a clue. Starting a new paragraph discards the preceding answer. The
writing methods can use their own words.

## Working directory

Use `tmp/symbols/` as the base. For a quick check create a small independent
copy with `python3 -m ai.training.prose.pilot` and substitute
`tmp/symbols/prose/pilot/` as base for **all** paths below. This takes the first
6,000 whole training and 500 development articles. None of these small-sample
numbers enter the reported experiments.

- `links/` contains [the source paragraphs](../corpus/links/README.md).
  `links/index/` uses the [case-folded position index](../completion/index.py)
  with a single training vocabulary, retaining punctuation. The empty line at
  the start of `words` assigns End the number zero. All binary tables here are
  unsigned four-byte integers, little-endian, no headers unless indicated. Text
  positions start at zero.
- `prose/train/pages`, `prose/dev/pages` and `prose/test/pages` give a dense,
  zero-based article ordinal per paragraph in the same order as the respective
  `links/*.txt` file. Empty articles have no observations. Use these numbers
  only to test equality and order within a single partition. The corresponding
  `letters` files contain **one byte** per spelling indicating whether the whole
  case-folded string is alphabetic.
- Training `text` and `starts` live under `links/index/`. Matching files for
  development and test are under `prose/dev/` and `prose/test/`. Each paragraph
  begins at `starts[row]` and its End is at `starts[row+1]-1`. Two zeros precede
  the first paragraph. Only training frequencies count. Each previously unknown
  spelling receives a fresh ID in first-seen order beyond the training
  vocabulary. `new` lists them. An unknown occurrence need not be replaced by
  zero. Case-folding does not make it equal to a familiar but differently
  spelled word.
- Give every position in every nonempty row a turn. Every nonzero token is the
  **last visible token of one request**, including the one immediately before
  End. If `pos` is its absolute position, the zero-based request number is
  `pos - row - 2`. The visible length is `pos - starts[row] + 1`. Requests never
  include End. Replies have up to six positions including any earlier End. An
  empty reply means abstention. It differs from an immediate End and counts as a
  miss.

## Literal decisions

The [literal writer](literal/) produces `prose/literal/<split>.one` and
`prose/literal/<split>.three` using minimum support of one occurrence or three
distinct articles respectively. Each request has eight integers.

| Index | Value                                                              |
| ----: | ------------------------------------------------------------------ |
|     0 | Longest matching suffix width meeting the support condition        |
|     1 | Training occurrences at that width                                 |
|     2 | Distinct training articles                                         |
|     3 | Origin of the whole continuation                                   |
|     4 | Votes for that continuation                                        |
|     5 | Origin of the last surviving continuation after choosing by column |
|     6 | Votes for the first Mass chosen by column                          |
|     7 | Bit 0 whole tie, bit 1 any column tie, bit 2 first column tie      |

An origin is the **absolute position of the last matched training token**. Read
positions +1 through +6 or the first zero, whichever comes first. Resolve ties
by the earliest contributing training position. With no match all eight fields
are zero. A corresponding `.witnesses` file concatenates all the matching
absolute origin positions in increasing order per request when the width is at
least three and there are at most 256 occurrences. For other requests there are
no extra integers in this file. This cap does not affect the literal controls.

## Checks after writing

The [exposure check](overlap/) writes `prose/overlap/<split>.rows`. Two integers
per paragraph give a training **start** at which the complete paragraph is
present, and one for a shared 32-token run. Zero denotes absence. The companion
`.starts` records which position in the new paragraph had this long match. The
`.six` file gives the first training position witnessing the author's next six
real tokens, one integer per request. Zero indicates absence, 4,294,967,295
indicates fewer than six real tokens left. No training match crosses a paragraph
boundary.

For compact exchange of an alternative set of replies on any subset of requests,
use a file of records with **seven integers** in increasing request order. Field
0 is the request number. Fields 1–6 are the chosen token IDs in the writing
partition, with End indicated by zero and zero padding thereafter. Encode an
explicit abstention by six copies of 4,294,967,295. A missing request keeps the
specified literal comparison. An empty file gives no changes. Keep supporting
information separately.
