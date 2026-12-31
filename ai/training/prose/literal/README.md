# What follows the same written positions?

[Similarity from Symbols](../../../symbols.md#using-sentence-matrixes-to-construct-sentences)
asks which symbols can satisfy several positional relationships at once. Here we
know the positions on the left. We can ask for just the next Mass, or for the
next six positions as one Collection. Which parts of the answer can we recover
from rows where those same written positions occurred together?

## Two examples you can run

Try the [twelve invented paragraphs](examples.txt) with the
[English reader](../live/__main__.py). This example needs no Wikipedia files.

```sh
python3 -m ai.training.prose.live --training ai/training/prose/literal/examples.txt --rule one --rule one_col --rule short_one "The morning train" "Behind the old house"
```

**The morning train** occurs five times. Three rows continue with **left**. Each
then says something different. Two rows supply the same six positions **arrived
after the heavy snow .** The decision depends on the question.

- **Whole** takes the most frequent complete continuation. It writes **arrived
  after the heavy snow .**
- **Column** takes the most frequent Mass in the first open position. It keeps
  the three rows with **left**, compares their next column, and continues the
  same way. When tied it takes the earliest surviving row. It writes **left the
  station at dawn .**

**Behind the old house** occurs twice. The first row continues **stood a tall
red oak tree**, the second **sat a small green wooden shed**. Each has one vote.
We can keep those two candidates fixed and ask where else each occurs after part
of the opening.

| Ending required      | Stood a tall red oak tree | Sat a small green wooden shed |
| -------------------- | ------------------------: | ----------------------------: |
| behind the old house |                         1 |                             1 |
| the old house        |                         2 |                             2 |
| old house            |                         2 |                             3 |
| house                |                         4 |                             3 |

Ordinary Whole chooses **stood** by the order of the rows. **Short Whole**
checks the next shorter ending, then the next, and stops at the first
difference. It chooses **sat**. Looking only at the last visible Mass would
reverse this result. The original alignment still supplies the entire
continuation in either case. The [tie investigation](changes.md) asks which kind
of evidence wins in actual prose.

## The larger comparison

The [corpus](../../corpus/links/README.md) supplies 3,391,170,214 training
positions across 48,642,388 English Wikipedia paragraphs. We use case-folded
spellings and include punctuation. A row can continue through a full stop. An
explicit **End** closes the paragraph.

For each nonempty prefix, place the last visible Mass at zero. Keep every
training origin with the required spellings in the same consecutive positions to
its left and at zero. Use the longest ending satisfying the chosen support
condition.

| Condition | Minimum evidence for that ending           |
| --------- | ------------------------------------------ |
| One       | One occurrence                             |
| Two       | Two articles                               |
| Three     | Three articles                             |
| Sites     | Three occurrences, possibly in one article |

For example, for a three-position match, the first proposed Mass lies at **+1**,
**+2** and **+3** from the last, second-last and third-last Masses of the
prompt. Those are entries of
[the paper’s matrix](../../../symbols.md#4-combining-the-matrices). Here one
observed row must witness all three relations at once. In a table of sets of
positions, each relation could come from a different row.

Each occurrence then votes once, even if another occurrence on the same page
voted too. A reply takes six positions or stops when it reaches End. One and
Three with Whole and Column are the [primary controls](plan.md). The
[additional comparisons](controls.md) include Two, Sites, several ways of
deciding ties and choices between longer matches and more articles.

Each cut is a fresh question. The author’s words preceding the cut are
available, including those that came after an earlier cut. The future length,
page title, links and later positions stay hidden. We score the next position
including End. We also score exact runs of two, three or six real tokens where
they exist. **Full** gives credit for all six positions or the complete reply
through an earlier End. Silence always misses. In the **clear** panel we remove
every paragraph that occurs whole in training or shares a run of at least 32
real tokens with training. This [screen](../files.md#checks-after-writing) is
applied only after writing.

Every proposed continuation here has occurred as a unit after the selected
ending. A six-token continuation absent from the training paragraphs is
therefore out of reach in one turn. The counts tell us what can be recovered
from observed positions of matching Masses. They cannot tell us whether the
writer has identified the Meaning of a word, or whether a different continuation
would also have made sense.

## Two choices from development

The [development decisions and examples](development.md) show why the choice
depends on the number of positions requested. Among the 26,478,879 turns with
several sites at One's longest alignment, the first position tied on 21.60% and
the whole continuation tied on 50.62%.

- For **next**, use Short Column. Defer to Three when it gives up exactly one
  visible position and One's leading first Mass has only one vote. This control
  got 11,477,984 of 34,488,176 next positions right on development (33.28%).
- For **six**, use Short Whole at One's longest alignment. This control got
  1,908,914 of 31,573,483 six-token sequences exactly right (6.05%).

These were the two [choices](selected.hpp) with the most development hits among
the [declared alternatives](controls.md#decision-and-scoring-schedule).

[Reproduce the counts](reproduce.md) · [Ask about a new opening](live.md)
