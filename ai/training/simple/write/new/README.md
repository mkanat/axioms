# When the subject is invented

Give the writer an ordinary introduction written specifically for this exercise.
Give independent authors the same introduction, ask them to write opening
paragraphs for readers of Simple English, and keep both accounts. Can we
continue either account? Can we move the right number into place when the
author's order of facts changes?

The [plan](plan.md) predates choosing the writer. One agent supplied
[sixteen fictional introductions](original.tsv). Two others received only the
introductions and their respective instructions to write [brief](compact.tsv) or
[more detailed](complete.tsv) accounts. These are their first drafts. They
intentionally have different priorities. Neither author saw a writer output.
These agents and the people represented in the text are separate from the
real-article study.

## From Start and after eight words

Here is the number of openings for which the first **six more** positions
agreed. Each column has sixteen attempts. Case is folded and punctuation is
retained.

| Writer      | Brief, Start | Detailed, Start | Brief, eight | Detailed, eight |
| ----------- | -----------: | --------------: | -----------: | --------------: |
| Copy        |           10 |               9 |            5 |               4 |
| Simple only |            0 |               0 |            0 |               0 |
| Independent |           10 |               9 |            3 |               4 |
| Paired      |           10 |               9 |            2 |               3 |

None matched a whole comparable reply through End or 36 positions. From Start
the paired writer gave the copy answer on 15 of the 16 subjects. On subject 3,
Lake Merrow, the writer began with the correct description and then repeatedly
described the same lake. After eight visible positions of the brief railway
introduction on subject 1, it put the opening in 1863. The source gave 1926. The
supplied information did not prevent the writer from going on about an unrelated
railway.

## Which number?

Stop the detailed introduction just before its first number and give the writer
that prefix. Supply the ordinary introduction twice, exchanging the two numbers
in the second trial. A success requires that the next answer be correct **both**
times. The ordinary source had the intended number first on eleven originals and
second on five.

Copy, independent and paired each succeeded on six of the eleven and two of the
five. Simple only succeeded on none. In subject 5, the detailed account went to
the length of the stems before the leaves, and the paired writer followed the
stem value. On subject 3 it used the height of the eastern hill when the prompt
described the western one. Some exchanges make a statement impossible. For
example, exchanging the numbers in subject 14 makes a subgroup larger than the
group. This intervention checks where an answer came from.

The [question-level results](observations.tsv) and [summary](summary.tsv)
identify these outcomes. The [recurrence follow-up](../recurrence/) also uses
all 32 eight-word prompts in a blinded reading of different continuations.
Results on the invented questions illustrate both abilities and limitations.
They have no role in training or selecting the writer.

## Run one of the examples

First build the training observations as in the [run instructions](../run.md).
Then, from the repository root, run

```bash
python3 -m ai.training.simple.write.new.invented --page 3
```

This reproduces all trials before displaying the specified example. The complete
replies are in `tmp/symbols/simple/write/new/free.tsv`. In the two numeric
tasks, `positions` and `match` count the first decision only. The `both` fields
appear with `value`, which uses the original ordinary text. `swap` reports the
changed input alone. The published `observations.tsv` quotes all fields so empty
final cells survive whitespace cleanup. The frozen writer uses minimal quoting.
Reading both with Python's `csv.reader` and a tab delimiter gives the same 384
records and header.
