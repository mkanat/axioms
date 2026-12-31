# Two accounts of the same subject

Consider these invented openings.

> Dama is a town in the lower valley of the Qor.
>
> Dama is a town. It lies in the lower valley of the Qor.

To align `a town` with `in the` we have to allow more positions between them in
the second account. We can ask where such a change is possible, what can go in
the interval and whether the result still makes the same claim. Replacing
`lower` with `upper` would be easy to read and might change the location
entirely.

The [paper](../../symbols.md) calls these different kinds of evidence about
Mass, Mobility and Meaning. The [paired corpus](../corpus/simple/README.md)
gives us **206,026** subjects discussed in both ordinary and Simple English
Wikipedia. The two openings on each subject can differ in wording, order, length
and even the particular facts each author wanted to mention.

| Question                                                                 | What the experiment supplies                                                                                                                     |
| ------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| [Can the paragraphs find one another?](align/README.md)                  | Shuffle the two sets separately. Find correspondences in both directions, then ask whether those matches can teach new ones.                     |
| [Can a correspondence reveal another?](mobility/plan.md)                 | Learn exchanges inside aligned intervals. Use the exchanged words as new origins and predict which positions support the change.                 |
| [What should come next?](write/README.md)                                | Supply an ordinary introduction and a Simple prefix. Continue using the width of the learned intervals and move the origin after each placement. |
| [Can one statement become two and back again?](shapes/plan.md)           | Learn where an interval can contain a new ending and a new beginning. Try both directions on real and independently invented passages.           |
| [Does the proposed wording keep the claim?](reading/README.md)           | Check which of two values belongs at a given position. Have blinded readers separately assess identity, fluency and support.                     |
| [Can later paragraphs settle a continuation?](../corpus/simple/scale.md) | Hold the Simple opening fixed. Supply the rest of its article or later rows from another article and try to continue an ordinary English prefix. |

## Move between the levels

When two openings identify the same subject, the repeated Masses can supply
positions to align. Two intervals between matching origins may contain different
words. Repeated exchanges across many subjects give us candidate
correspondences. We can use these as new origins, go back to the openings and
test whether an _unseen_ pair is easier to recognize. The
[exchange test](align/exchange.md) deliberately starts with matches the program
found itself. [A separate trial](mobility/questions.md) asks whether it matters
_where_ either alternative appeared.

In the [training examples](align/worked.md), an earlier correspondence between
`racing` and `race` supplied a position at which the program could align `motor`
with `auto`. The same procedure used `largest` and `biggest` to align `fourth`
with `third`. Ten of the eleven supporting pairs in that case were about the
right subject. The position of the rank was informative even when the two
writers gave different ranks.

The next step tests an actual change of wording. Replacing `is endemic` with
`lives` can leave `lives to` where the intended place calls for `lives in`. The
[two-interval test](mobility/repair.md) asks whether to change `to` along with
its neighbor. It also checks whether observing the whole longer phrase directly
would already explain the success.

Words which fit the same positions can still say opposite things. The
[role test](reading/positions.md) keeps the same values available, changing only
which positions they occupy. The [reading rubric](reading/grounding.md) asks
whether a continuation is supported by the supplied account. Exact agreement
with another writer, agreement about the subject and preservation of a fact are
three different outcomes.

## Build a sequence absent from training

The [four-row example](reading/demo.md) supplies June 7 and July 9. Ask it to
continue an account of a different event, given an ordinary source with
`7 July 1921`. The procedure knows a four-digit value should occupy the last
position. Use Python 3.12 or later from the repository root. Neither example
here needs a corpus download.

```bash
python3 -m ai.training.simple.reading.complete --toy
python3 -m ai.training.simple.reading.complete --toy --fixed
```

The first command gives `july 7 , 1921` by moving one Mass, retaining another
and supplying a comma. Keeping each familiar three-position Collection intact
leaves a tie in the second. This demonstration gives the procedure a strong
constraint on the output. The [open continuation study](write/procedure.md) does
without that instruction.

## Try a change of origin

Give the reader two known Masses, `town in`. The two rows below supply two
different completions.

```python
from ai.training.corpus.simple.positions import directions

source = (
    tuple(b"dama is a town in the lower valley of the qor .".split()),
    tuple(b"the oldest town in the upper valley of the qor is ul .".split()),
)
tables = directions(source)
for table in tables:
    answer = table.get((b"town", b"in"))
    print(b" ".join(answer).decode() if answer else "undecided")
```

Agreement across the whole article leaves the answer undecided. The matching row
nearest Start supplies `the lower valley of the qor`. The one nearest End
supplies `the upper valley of the qor`. The only change is the choice of origin.
The [directional comparison](../corpus/simple/scale-positions.md) measures how
often either answer is the one used by the other account. Each answer is copied
from its given source.

## Which pages count?

- **Train** contains 154,231 pairs with identical titles and 17,580 with
  different titles. The latter let us check a different spelling of the same
  subject, though the two titles may still overlap. A study can restrict
  learning to the first group. Its protocol gives the exact exposure.
- **Calibrate** and **dev** were available for checking procedures. Neither
  supplies a final estimate after such choices.
- **Test** keeps the original 2,052 evaluation pages. **Reserve** adds 20,314
  pages set aside from the earlier ordinary English training file. A study that
  uses that larger file has already had access to the ordinary side of Reserve.
  Report the two partitions separately. The Simple side was held out in both.

A shared item is evidence of a common editorial subject. The
[title check](../corpus/simple/README.md#how-often-can-the-title-mislead-us)
shows why we require more than a matching title. The source snapshots contain
overlapping language, shared templates and repeated facts. See each study’s copy
checks and denominators before comparing rates across tasks.

## Check the decisions made before evaluation

The [joint record](../corpus/simple/group.sha256) brings together 22 manifests
of the corpus, study procedures and checks before either final partition was
opened. These commands check the record and then its immediate entries. A
[supplement](write/reports.sha256), also fixed before evaluation, adds
arithmetic checks and a comparison of replies with matched lengths. The writer
recorded its file names relative to its own directory. The
[corpus instructions](../corpus/simple/README.md#reproduce-the-pairing) describe
how to regenerate and check the local data separately.

```bash
record=ai/training/corpus/simple/group.sha256
sha256sum --quiet -c "$record"
awk '$2 != "ai/training/simple/write/before.sha256" {print $2}' "$record" | xargs sha256sum --quiet -c
(cd ai/training/simple/write && sha256sum --quiet -c before.sha256 reports.sha256)
```
