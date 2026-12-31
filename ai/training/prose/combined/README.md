# Which position should guide the next words?

[Writer](../README.md) · [Original comparison](plan.md) ·
[Repeated decisions](chains/test.md) · [Free continuation](../free/README.md)

At every nonempty opening of every reserved paragraph, supply the correct text
so far. The writer can consult earlier paragraphs of that article and the
training passages. It can align on Mass, look at the other positions occupied by
a Collection and check whether a change of occupant elsewhere suggests a change
here. An earlier output never becomes a training observation.

The [forecast files](tables/test.sha256) were fixed before scoring. The 71,432
reserved articles contain 491,081 paragraphs and 34,462,828 such openings on
71,415 articles with text. Other studies use this partition for other tasks.
Development guided the choices in this comparison.

## Two primary questions

| What must match?                                               | Opportunities | Strong literal | Direct article |   Combined | Combined vs literal |
| -------------------------------------------------------------- | ------------: | -------------: | -------------: | ---------: | ------------------: |
| [One next position including End](tables/test.next.panels.tsv) |    34,462,828 |     11,507,514 |     11,249,452 | 11,813,268 |            +305,754 |
| [Six positions together](tables/test.six.panels.tsv)           |    31,567,164 |      1,952,222 |      2,003,956 |  2,072,900 |            +120,678 |
| Six after removing long training matches                       |    29,257,430 |        647,893 |        702,709 |    755,459 |            +107,566 |

**The first two rows are different decisions.** To get the next position the
writer lets the occupants of that column vote. To write six it keeps a
Collection together. Each has its own literal control chosen on development. The
direct article writer also has the supplied text to draw on. On the first
question combined gained 684,951 and lost 379,197 relative to strong literal. On
the second it gained 166,106 and lost 45,428. Relative to direct article those
six-position changes were 112,589 and 43,645.

The third row excludes paragraphs found whole in training or sharing any run of
32 positions there. A repeated phrase shorter than that is still possible. All
sixes require that many real positions left. We never tell the writer this.
Counting correct shorter stops too, the whole writer got 2,900,262 of 34,462,828
openings against 2,789,245 for strong literal. Of 491,081 actual paragraph ends,
it stopped immediately at 378,809, but it proposed immediate End 1,159,479
times. It frequently stopped too soon.

The `combined / literal / all` rows give the primary contrasts. The
[broad next](tables/test.next.broad.tsv) and
[broad six](tables/test.six.broad.tsv) files instead use the simpler One rule as
the comparison. The first broad file also shows what would happen if we kept the
whole reply picked for its first position. That gives 1,962,933 sixes, well
below the 2,072,900 obtained by asking for six together.

## What did the positions contribute?

On the six-position ballot, omitting direct article evidence cost 61,742 correct
answers. Omitting the joint comparison cost 43,754 and removing confirmed
returns cost 3,280. Those are separate comparisons against the same complete
writer. [The rules take turns](plan.md#which-proposals-get-a-turn), so removing
one can give another the decision. Adding their effects would double count
openings.

Of the 2,072,900 exact answers, 2,017,239 were present as a unit in training and
48,465 more in the visible article. Just **7,196** were absent from both. A
matching passage can be present even when the writer took another route to it.
The [independent audit](checks/README.md) checks the placements, possible
exchanges and alternative explanations.

## What if a second source agrees with the default?

The primary rule lets some sources speak only when they would change the simple
literal answer. A [follow-up](agreement/plan.md) also admits agreement with that
answer, changes when the article breaks a tie, and allows an extra
[shorter return](../returns/shorter/results.md) on the six-position question.
The [separate forecasts](agreement/tables/test.sha256) fix these changes
together.

| Against primary                        |    Correct |  Gained |   Lost |     Net | Net without ten most helpful articles |
| -------------------------------------- | ---------: | ------: | -----: | ------: | ------------------------------------: |
| [Next](agreement/tables/test.next.tsv) | 11,864,159 | 147,953 | 97,062 | +50,891 |                               +50,212 |
| [Six](agreement/tables/test.six.tsv)   |  2,073,630 |  11,776 | 11,046 |    +730 |                                  +500 |

Suppressing agreement with One for both the direct and joint sources cost 21,918
next positions and 589 sixes in this follow-up. But suppressing the extra
shorter returns gained 504 sixes here. They helped in the
[separate return study](../returns/shorter/results.md) with a different
fallback. When several decisions compete, a useful rule can displace an even
better one.

## How far can we take this?

The [twelve-position comparison](chains/test.md) shows cases where a second
different placement was necessary. The [free drafts](../free/README.md) show why
this does not yet give reliable long prose. A good answer could diverge from the
author too, so we separately tested
[unfamiliar prompts with blinded readers](../prompts/README.md).

The primary figures can be checked from the repository root without the corpus
with `python3 -m ai.training.prose.verify_tables test`. For the underlying steps
see [shared files and units](../files.md) and
[reproduction](checks/reproduce.md).
