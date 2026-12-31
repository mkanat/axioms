# What did a second alignment buy?

Two selected development passages show both directions of the change. We used
the [paired English corpus](../../../corpus/editions/README.md), a whole ASV
source row and a visible opening from BSB. The **writer** produced the
continuations below. The edition keys name the source and reference texts. Case
is folded. Punctuation occupies positions.

The paper suggests
[alternating Mobility and Meaning](../../../../symbols.md#a-recursive-process-for-learning).
Here the initial Meaning association is supplied by pairing two renderings of a
passage. Shared Masses locate intervals between matches. An exchange within
those intervals can supply a new origin if each partner is the other's sole most
frequent alternative across at least two training rows. Align again and count
the smaller intervals that have become visible. Calling these associations
evidence of Meaning leaves their interpretation open.

We selected the passages after comparing development forecasts. To find out
which observations affected the answer, [replay the cases](routes.py) with one
inferred association withheld for one pass everywhere, or with one or more whole
training rows removed. Each run redoes all later divisions and counts. Each
reference ending stays outside the writer.

## A word uncovered by new boundaries

In Galatians 6:7 the two sides reach `whatsoever a man` and `whatever a man`.
Both point to source position 13 after 15 visible target positions. The source
continues `soweth , that shall he also reap .`.

| Training divisions | Six new positions           |
| ------------------ | --------------------------- |
| Shared Masses only | `soweth , who will he also` |
| After one pass     | `soweth , who will he also` |
| After two passes   | `sows , who will he also`   |
| Reference          | `sows , he will reap in`    |

1. On 150 training rows `the` and `a` occupy corresponding intervals. Aligning
   on that association separates `sower` from the preceding words in Matthew
   13:3, Mark 4:3 and Luke 8:5. All three then pair `sower` with `farmer`. These
   are related tellings of one parable.
2. The new association divides `sower soweth` against `farmer sows` in Mark
   4:14. A second boundary, `that` against `who`, had already exposed `soweth`
   against `sows` in Matthew 13:37.
3. At the new position only the source word itself has enough matching
   observations to decide. These are **all** the eligible offers after the
   second pass. Offsets and retained site numbers start at zero.

| Training row      | Source and target offsets |   Site | One source word would yield     |
| ----------------- | ------------------------- | -----: | ------------------------------- |
| Matthew 13:37     | 8, 7                      | 416527 | `sows`                          |
| Mark 4:14         | 2, 2                      | 431412 | `sows`                          |
| 2 Corinthians 9:6 | 7, 4                      | 497166 | `sows sparingly will also reap` |

The writer requires a unique winning **whole** proposal with at least two votes.
After one pass it had the first and last offers only. Both started with `sows`,
but neither whole proposal repeated. The new boundary supplied the second vote
for the short offer. This rule needed the extra alignment. A reader counting the
first words alone could already have seen agreement. The rest of the
continuation remains poor.

| Single intervention before writing                   | First word |
| ---------------------------------------------------- | ---------- |
| Withhold `the` ↔ `a` on pass one                     | `soweth`   |
| Withhold `the` ↔ `a` on pass two                     | `sows`     |
| Withhold `sower` ↔ `farmer` on pass two              | `soweth`   |
| Withhold `that` ↔ `who` on pass one                  | `sows`     |
| Withhold `that` ↔ `who` on pass two                  | `soweth`   |
| Remove any one of the three parable rows from step 1 | `sows`     |
| Remove any two of those three rows                   | `soweth`   |
| Remove Matthew 13:37 or Mark 4:14 individually       | `soweth`   |
| Remove 2 Corinthians 9:6                             | `sows`     |

Withholding an association on the first pass still allows its rediscovery on the
second. For example, `the` ↔ `a` returns with 190 supporting rows. By then it is
too late to use the newly separated `sower` and `farmer` to divide Mark 4:14 in
these two passes.

## A good correspondence in the wrong place

Ezra 1:3 contains `his people , his god be with him , and let him go up` in the
source. The reference puts **may** in two places. One occurs after
`his people ,`, the other after `and`. Supplying text just through the first or
the second `may` yields very different requests.

| Opening length | After one pass             | After two passes          | Reference                     |
| -------------: | -------------------------- | ------------------------- | ----------------------------- |
|              9 | `his god be with him ,`    | `he go up to jerusalem ,` | `his god be with him ,`       |
|             17 | `him go up to jerusalem ,` | `he go up to jerusalem ,` | `he go to jerusalem in judah` |

Before the first pass `shall` occurs opposite `may` on 41 rows and `let` on 39.
After that pass the counts are 47 and 48. The new mutual favorite `let` ↔ `may`
moves **both** requests to source position 18, just beyond `let`. Six of seven
matching sites have `him` opposite `he` immediately after target `may`. The
other has `they`. The result loses an entire correct six-position continuation
at the earlier opening and improves one word at the later opening.

Withhold `let` ↔ `may` on pass two and the earlier origin stays at source 10,
target 8. The last visible token is already inside a proposed change from `his`
to `may his`, so only `his` still needs writing. Both requests recover their
one-pass outputs. Withholding `thy` ↔ `your` on pass one also restores those
outputs. It drops support for `let` against `may` to 43 while `shall` remains
at 47. Withholding `thy` ↔ `your` on pass two leaves both original two-pass
outputs intact.

One of the six votes for `he` comes from a close retelling in 2 Chronicles
36:23. Remove that entire row and both openings still go to position 18. The
vote is now five of six for `he`, and the writer continues with
`will depart up to jerusalem`. Agreement on the next word can coexist with an
incorrect source position and a different subsequent construction.

The [full trace](trace.txt) gives the supporting counts, training sites,
first-step records and individual removals. The unaltered outputs and their full
decision histories were checked against the development ledger. These examples
explain behavior under the chosen rule. They do not estimate how often it helps
or identify unambiguous senses of the words.
