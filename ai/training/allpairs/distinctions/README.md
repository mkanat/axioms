# What can one occurrence tell us that separate columns cannot?

**Separate columns can say yes to every clue even when those clues have never
appeared together.** In the letters `atari|state`, the question is whether the
`i` and `s` belong to the same token. In the reference text we saw both answers
with the four letters on the left, and both with the four on the right. Even
omitting just **one** of the eight clues, whichever we choose, leaves both
answers. All eight together give 64 boundaries and zero cases inside a token.
The [held-out passage](https://en.wikipedia.org/w/index.php?oldid=1337599442)
contains “Owatari stated”.

[Try removing any letters](letters.html) · [Which positions matter?](joint.md) ·
[What if a whole paragraph still leaves a conflict?](scope/README.md) ·
[Plan](plan.md) · [Reproduce](reproduce.md)

## Three questions about the same text

We used the signed positions and alignments of
[Similarity from Symbols](../../../symbols.md) to make three matrices. Each
works on a particular aspect of the question. We compare alternatives **within**
a row of this table.

| Aspect   | What the matrix is given                                                                         | What the examiner checks                                            |
| -------- | ------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------- |
| Mass     | Two neighboring letters after removing spaces, punctuation and all but case-folded ASCII letters | Same token or a boundary between them in the original tokenization? |
| Mobility | Two Masses in order, hiding their separation                                                     | Were they one or two token positions apart?                         |
| Meaning  | One spelling at an occurrence selected by an editor's link                                       | Which destination key did the editor choose?                        |

The Mass question tests extent, given letters. The Mobility question tests two
actual placements. Either may be possible elsewhere. Link targets are
[external annotations](../../corpus/links/README.md) that distinguish some uses
of a Mass. Several keys can refer to the same thing. No target identity enters
the visible clues. The examiner reads outcomes on matching reference occurrences
to measure separation, then checks the set against the held-out outcome. There
is no rule here for discovering the names of concepts from unlabeled text.

Each question adds up to four known positions on the left of the first Mass and
four on the right of the last. The two anchors in the Mobility question keep the
true gap hidden. Use a common value for a position beyond a paragraph edge. For
each outcome, ask which of three requirements holds.

1. **Pooled.** Each individual column has a matching occurrence. They can all be
   different.
2. **Sides.** One occurrence supplies all the left clues. Another may supply all
   the right clues.
3. **Joint.** One occurrence supplies all the clues together.

## What changes on new text?

In the [planned comparison](measurements.tsv), the reference has 340,011,225
tokens in 702,577 articles. Take one eligible test per article and question.
Exclude test paragraphs found in the 2026 training snapshot. Use cases where the
center alone has at least two recorded outcomes. We compare the same cases at
four positions on each side. “Sole correct” means the set contains exactly the
test answer. With multiple answers or an empty set we make no choice.

| Question         | View   |  Cases | Sole correct | Sole wrong | Multiple |  Empty |
| ---------------- | ------ | -----: | -----------: | ---------: | -------: | -----: |
| Letter boundary  | Pooled | 71,387 |            5 |          0 |   71,382 |      0 |
|                  | Sides  | 71,387 |       40,541 |        167 |   29,486 |  1,193 |
|                  | Joint  | 71,387 |       58,371 |         36 |    1,586 | 11,394 |
| Distance         | Pooled | 57,328 |       14,058 |        527 |    3,539 | 39,204 |
|                  | Sides  | 57,328 |        7,385 |         81 |      495 | 49,367 |
|                  | Joint  | 57,328 |        5,662 |         30 |      294 | 51,342 |
| Link destination | Pooled | 47,860 |        8,356 |        307 |    1,592 | 37,605 |
|                  | Sides  | 47,860 |        6,397 |        183 |    1,084 | 40,196 |
|                  | Joint  | 47,860 |        5,315 |        110 |      767 | 41,668 |

Requiring the same occurrence sharply improves discrimination among letters.
With words it often **removes the actual answer**. For example, in 11,641 of the
distance cases, separate columns supported the true placement but no occurrence
showed all eight clues together with that placement. The effect depends on how
much we demand. With just **one** clue on each side Joint isolated 19,419
correct distances against 18,450 for Pooled.

### What does a larger corpus change?

The [full reference](scales.tsv) contains **3,391,170,214 tokens** in 7,023,299
nonempty training articles, 13,937,293,810 letter gaps, 6,636,829,855 placements
of pairs at the two distances and 40,832,822 one-token links. These observations
are nested. The comparison below keeps the ambiguous cases from the smallest
collection fixed throughout, including the held-out answers. Each cell counts
sole correct answers.

| Same test cases  |  Cases | View   | About 1% | About 10% |    All |
| ---------------- | -----: | ------ | -------: | --------: | -----: |
| Letter boundary  | 71,387 | Pooled |      370 |         5 |      0 |
|                  |        | Joint  |   49,105 |    58,371 | 61,681 |
| Distance         | 49,113 | Pooled |    7,068 |    12,877 | 17,032 |
|                  |        | Joint  |    2,586 |     4,872 |  7,965 |
| Link destination | 36,938 | Pooled |    3,864 |     7,408 | 11,596 |
|                  |        | Joint  |    2,591 |     4,710 |  7,052 |

Adding observations can only **add** possibilities to each set. That may reveal
an answer where we had none, or destroy an apparent distinction. For letters,
Pooled now gives both answers on **every test**. Joint gives 61,681 sole
correct, 29 sole wrong, 4,573 multiple and 5,104 empty. More letters examined
together can be necessary as the corpus grows. See [all 256 subsets](joint.md)
and the [additional full runs](additional.tsv).

## When is it safe to separate the columns?

Fix the center, an outcome $y$ and the signed positions being inspected. Write
$R_y$ for the observed tuples of clues with that outcome. Let $L,R$ index the
two sides and $\pi_i$ project onto column $i$. On the space of formal
combinations of the column values, the sets of queries accepting $y$ are

$$
R_y \ \subseteq\ \pi_L R_y \times \pi_R R_y
\ \subseteq\ \prod_i \pi_i R_y .
$$

These are Joint, Sides and Pooled. Thus splitting the sides preserves **every**
answer exactly when every observed left side occurs with every observed right
side for that center and outcome. Since the sets are finite, it suffices to test
$|R_y|=|\pi_L R_y|\,|\pi_R R_y|$. The corresponding product over all columns
tests Pooled. This concerns possibility sets. Even equality does not tell us the
counts in the joint table. On a restricted set of queries, such as attested test
text, the methods can agree more often.

In a [separate census](factor.tsv) require at least 20 different articles for
the center and outcome together, with variation on **both** sides. Take four
positions on each side and count groups satisfying the exact equality.

| Center and outcome       | Training tokens |  Groups | Sides equals Joint | Pooled equals Joint |
| ------------------------ | --------------: | ------: | -----------------: | ------------------: |
| Letters and boundary     |      34,483,949 |   1,342 |                  0 |                   0 |
| Word pair and distance   |      34,483,949 | 279,244 |                  0 |                   0 |
| Spelling and destination |      34,483,949 |   1,885 |                  0 |                   0 |
| Spelling and destination |   3,391,170,214 | 197,409 |                  3 |                   0 |

Some formal combinations at the edge would contain a missing position followed
by a present position farther out. Repeating the census with **all eight
positions present** gave the same equality counts, including 3 of 178,440 in the
last row. Missing combinations can also be perfectly ordinary English. The
equalities tell us precisely which information a projection discards in this
collection.

At fixed depth, a Joint answer always survives Pooled. At **different** depths
this implication can fail in both directions. With the full reference, in 227 of
53,335 ambiguous link cases and 32 of 63,034 ambiguous distance cases, Pooled at
four and Joint at three **each** contained an outcome excluded by the other.
Looking farther away and requiring clues to hold together ask different
questions.

The [matrix comparison](../README.md) explains how an occurrence index can
supply any of these views on request. [Whole-bag recovery](../recover/README.md)
asks what can be inferred indirectly from **all counts**. Here we are testing
what the indicated cells alone show.
