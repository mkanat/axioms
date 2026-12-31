# What if all the extra English consists of copies?

The [position sets](../../../../symbols.md#4-combining-the-matrices) and the
[column counts](../../../../symbols.md#2-similarity-by-set-of-positions) respond
differently to duplication. When a paragraph appears k times, the number of
observations of each of its placements is multiplied by k. The observed
displacements of any two Masses or Collections remain exactly the same,
including the distances from Start and End. Apply this to every training
article. The old and new M are identical. This statement uses **paragraph**
coordinates. A distance measured across paragraph boundaries would be a
different matter.

## Change the number of observations in two ways

Use each [smallest training draw](../plan.md), A and B at 1/4,096 of the
articles. Keep all original positions in their original order, including
paragraph boundaries. Replace each article with eight or 64 copies in
succession. Compare three conditions for each k.

- **same** keeps one article label on all k copies of each original article.
- **new** assigns every copy its own article label. The training text, counts
  and placement lists for the two conditions are the very same files.
- **more** expands the original sample with other articles to the expected size
  of k copies, using [the ordinary writer](../write/plan.md). These are the
  1/512 and 1/64 samples. This condition can acquire new displacements and new
  subjects. Actual token and article counts can differ between repeats and
  genuine additions.

Keep one fixed opening per nonempty evaluation article. Test whole replies,
column replies, +1 including End, exact sixes when six real positions remain,
and complete replies through any earlier End. Use the same supplied history,
same author, same clearance criterion and same opportunities for every
comparison. Publish [all replies](run.py) before [scoring](report.py). These are
paired comparisons. Repeating an article does not supply an extra evaluation
question. Compare **same** to the original and **new** to **same** for each
method, and each to **more** for the methods shared with the ordinary study.
Compare the original to earliest-site writing as well.

## What should stay the same?

Use the identity of the **whole reply** for the following checks, even in a
ballot electing one column at a time. An abstention and immediate End are
different replies.

- **Earliest** takes the first observed continuation at the widest matching
  ending. It uses existence and source order alone. The first occurrence is
  still first after copying, and the widest observed Collection is unchanged.
- **One** uses a winning vote at that same width. Every vote has k times its old
  number of supporters, and the earliest site among tied choices stays earliest.
  For the column ballot, restriction to the winning first Mass keeps all k
  copies of each of its supporters. Repeat this argument at every remaining
  position. It also applies to **Short One**, because each shorter alignment
  count used to decide a tie is multiplied by k. **History** sees the original
  width and original literal answer with the same earlier paragraphs and prefix.
  All these writers must retain their answers.
- **Three** requires three distinct training articles. With **same**, nothing
  changes that condition. With **new**, every site has at least three article
  labels among its copies. The longest eligible width and both answers must then
  equal those of One. The amount of genuine independent support stays fixed.
- **Confirmed** uses the [original return test](../../returns/support/plan.md).
  A training spelling's fraction of all positions is unchanged. Thus the set of
  rare spellings used to find exchanges is unchanged. The same Collections meet
  at a proposed transfer site, and each vote is repeated k times. If a proposal
  needs distinct articles placing different earlier occupants Y at the same two
  locations, the copies supply distinct labels in the **new** condition. They
  cannot supply a different Y. Artificial labels alone can authorize a proposal
  only when at least two different Y were already observed at the right
  positions in a **single** article and boundary evidence did not already
  suffice.

## Where can a change enter Text?

A confirmed return or a change based on the witnesses of One needs access to the
[list of sites](../../files.md), retained at a width of at least three and at
most 256 sites. A list of n sites disappears under copying if $n \le 256 < kn$.
This can remove transfers and article changes even if there are no new spellings
or new articles. A single site repeated many times still supplies just one
wording at that site. When the witness list remains available, uniform
multiplication cannot introduce a variable occupant by itself.

The [joint placement rules](../../joint/) use additional numerical conditions.
For example, a second vote for a unique placement can become available solely
through repetition, and an origin with too many uses may cease to be inspected.
Compare **Joint**, **Text**, **Text without joint placements** and **Text
without confirmed transfers**. For **same**, separate disappearance of a witness
list from changes of a joint answer. With no list loss, Text without joint
placements must be unchanged. With no list loss or changed joint answer, Text
must stay fixed too. For **new** versus **same**, a difference in Text must be
accompanied by a change in Confirmed, and Text without confirmed transfers must
still agree. Require these [invariants](invariants.py) on every opening.

An extra outcome for either writer on real prose would establish sensitivity to
counting or to article identity in this experiment. It would not show all
repeated observations in Wikipedia to be uninformative. Copying every paragraph
uniformly is deliberately artificial. Compare [four constructed cases](demo.py)
to see a changed answer even when no new placement has appeared.
