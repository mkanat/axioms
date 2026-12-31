# How an observed pair can give a new pair

The [paper](../../../symbols.md) treats a Collection as an origin, allows the
length between its ends to change and asks where each Mass has occurred relative
to other Masses. Here two rows A and B are supplied as corresponding renderings
of the same passage. The first has all its words. The second is complete in
training and is an opening when we write.

## Finding positions in a pair

1. Between Start and the last available position, find the longest identical
   ordered Collection anywhere in the two rows. Prefer the closest agreement of
   its two starting offsets from the current left ends, then earlier starts in A
   and B. Move the origins to this match and apply the same rule inside what
   remains on either side. Matches cannot cross. Within a literal match each
   Mass corresponds to itself.
2. Read the remaining intervals as candidate correspondences of Collections. A
   one-sided interval stays attached to the following occupied pair. Include End
   on both sides of a complete pair. Every usable step advances in both texts.
   We tabulate steps up to six positions per side.
3. Count nonidentical exchanges X and Y, once per distinct training row. Omit
   intervals ending in the same token, including End. Use the whole words, order
   and punctuation on each side, without case. Require two rows and require Y to
   be the sole most frequent such exchange for X and X for Y. This gives
   **tentative** partners. A correspondence can express opposite things, a
   change in clause order, or a spelling difference.
4. Run step 1 again. In every residual interval with no literal match, try the
   tentative partners as additional origins. Require a proper subdivision on at
   least one side. Prefer the greatest combined length, then the number of
   supporting rows, then the positional tie rules of step 1. If both starts are
   the same, a shorter A prefix comes first. Start over inside the two remaining
   intervals. Retabulate the correspondences.
5. Repeat the recount and realignment once. The partner table can lose and gain
   entries. This is a fixed comparison of two rounds, with no convergence
   assumption.

## Where does a partial B end?

Apply the same search to the entire A and just the given B, without an End on B.
Only the rightmost aligned anchor matters for finding the current position.
Start after it or at Start if none. If any visible B words remain, the next
decision must agree with those words as far as the shorter of the proposed
Collection and the visible remainder. Consume fully supplied Collections without
writing anything. If a proposed Collection crosses the cut, complete it. When no
admissible observation exists, pass over one remaining supplied B word and one A
word, staying at End on A if necessary. The writer can go wrong before it writes
its first new word.

## Reading a matrix of observed intervals

Place zero at the next position in the two rows. Read, in this order,

```text
 A    0        +1        +2        +3        +4        +5
 B        −1        −2        −3        −4        −5        −6
```

Every earlier interval of permitted size has such a row of signed columns. Start
and End are distinct. Positions beyond either boundary have the same padding so
the other row can still supply evidence. Require the complete source side of the
candidate exchange to match the corresponding words in A, even when it extends
beyond the matched columns. Also require agreement with the already visible part
of B as above. An unchanged position can vote too. Never look past the supplied
or already written B.

**Strong** takes the longest initial part of this sequence of columns for which
there is a unique most frequent exchange supported by at least two observed
**positions**. Positions can come from the same passage. An exchange specifies
both how many A positions to consume and what to write in B. Drop the last
column and try again when necessary, always keeping A at zero. If nothing
qualifies and the opening is accounted for, keep that one A token.

Write the chosen Collection and shift the origins forward by the observed
lengths on each side. The new B words now take part in the backward columns.
Repeat. Since each exchange consumes at least one source token and writes at
most six target tokens, six times the source length including End is an upper
bound when completing an entire utterance. The same cap stops the target-only
controls. For a short request cut the result at six or an earlier End. Six real
positions never include End.

The [table implementation](vote.hpp) orders the training sites on these columns.
At 48 or more sites it groups identical pairs of exchanges and preserves their
multiplicities and earliest witnesses. With these counts disabled the first
8,363 development requests sampled every tenth passage from American Standard to
Berean Standard gave identical answers for the original thirteen writers,
including all the corresponding first-site metadata. The
[separate verification](checks/) also reconstructs decisions from raw text.

## What changes in the controls?

The result files use short lowercase names.

| Name                                              | Change                                                                                                                                                                                                                                                                                                                                                     |
| ------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `equal`                                           | Copy A at the number of tokens supplied in B.                                                                                                                                                                                                                                                                                                              |
| `align`                                           | Use literal matches alone to place the opening. Advance over unmatched words one for one, then copy.                                                                                                                                                                                                                                                       |
| `target`, `column`                                | In B training alone, match the longest final Collection through 12 positions with at least two observations. Include Start when reached. Vote for a whole six-position continuation or a single next position respectively, repeating from the written text. Stop if the match disappears.                                                                 |
| `pivot`                                           | At the Align position use the target corpus. Require the next A word after this position at +1 and up to 12 matching previous B positions. At the longest match with two witnesses, substitute the unique winner with two votes or keep the A word. Advance one word on each side.                                                                         |
| `loose`                                           | Ignore the pairings entirely. For A and B separately find distinct occupants between each immediate ordered pair of neighbors, including Start and End. Keep frames with 1–16 occupants in each. At the Align position and afterward replace every A word by the unique B word sharing the most frames, at least two. Identity is allowed. Otherwise copy. |
| `copy`                                            | Copy from the beginning of Strong's first source interval touching the output. This can begin before a cut through an exchange.                                                                                                                                                                                                                            |
| `paired`                                          | At that same starting point and afterward exchange one word at a time, using the most frequent one-to-one correspondence in the twice realigned training passages. Require a unique winner with two votes. Otherwise copy.                                                                                                                                 |
| `seed`, `pass`, `strong`                          | Use zero, one or two rounds of the new origins respectively, both in training and in placing the supplied opening.                                                                                                                                                                                                                                         |
| `origin`, `training`                              | Use two rounds only in placing the opening or only in training respectively.                                                                                                                                                                                                                                                                               |
| `static`, `both`                                  | Use the preceding words of A instead of B, or both, when counting exchanges. For both, follow each A forward and B backward pair of columns by A at that same backward position.                                                                                                                                                                           |
| `old`                                             | Use Strong through its first proposal touching the unknown text, then Static. It always agrees with Strong on the first token.                                                                                                                                                                                                                             |
| `initial`, `limited`                              | Keep Strong's first proposal, or all proposals through its first change, then copy from the updated source position. The change concerns the full interval even if some of it is already visible.                                                                                                                                                          |
| `direct`                                          | At the longest matched columns with two eligible positions choose the most frequent complete exchange. Ties go to the earliest training row, then the first site. A single vote can win.                                                                                                                                                                   |
| `single`                                          | Allow even one eligible position.                                                                                                                                                                                                                                                                                                                          |
| `raw`, `one`, `source`, `placed`, `first`, `once` | Repeat Seed, Pass, Static, Copy, Initial and Limited using Direct's vote and placement decisions.                                                                                                                                                                                                                                                          |

For the target-only controls, ties among whole or single continuations also go
to the earliest occurrence. A bare control can be silent, which counts as an
incorrect answer. A writer's new words never update the training rows.

The [plan](plan.md) describes the endpoints and the further controls on shared
visible words. The integer choices, ordering of the evidence, fallback, tie
rules and voting methods here are our proposed tests of the paper.
