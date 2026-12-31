# Answering with the elected spellings

The [initial plan](plan.md) predated the elections. This note follows seeing
training inventories including `did → of`, `what → the`, `begin → began` and
`year → first`. We have yet to run a writer on development or read any blind
judgments. All rules require only the training demonstrations and the words of
one prompt. Keep reader judgments and all withheld references out of the
choices.

## Which positions to supply

Give the [same answer writer](../positions/plan.md) all pairs of matching folded
spellings in the question and supplied passage. This is `literal`. It can still
use the training demonstrations of form, width and where Collections appeared
relative to one another. Keep **all** those observations identical in every
trial. Require the literal result to reproduce the same writer in the separate
position study.

In `second` add to this comparison all positions i in Q and j in P at which x
and y, respectively, are the two Masses of an elected pair x → y. Require x
absent in P and y absent in Q. This gives the extra pair (i,j) exactly the
effect of a shared spelling when consulting the observed answer roles. The
spelling at j is still available for all the other comparisons in the passage.
The answer must be a contiguous Collection in P or the writer abstains. When
multiple pairs are added, they enter simultaneously. Recompute every decision
from the original input. Repeat with `first` and `third`.

The two main contrasts are `second` versus `literal` and `second` versus
`first`. Also examine `first` versus `literal` and `third` versus `second`.
Compare outcomes according to [the shared protocol](../schema.md), including
unanswerable questions. Separate a change in the reference phrase from a change
in the writer's response to the same evidence.

## How the comparisons work

Test the initial lexical election on these modified training observations.

| File                      | Positions that support an election                                                          |
| ------------------------- | ------------------------------------------------------------------------------------------- |
| `left` or `right`         | Keep only one side of the shared origin. Left here means the origin precedes the candidate. |
| `both`                    | Require both immediate neighbors to agree at the same pair of sites.                        |
| `wider`                   | Allow the same signed offsets of one, two or three.                                         |
| `reverse`                 | Change the sign of the passage displacement.                                                |
| `farther`                 | Double the passage displacement.                                                            |
| `topic`                   | Permit any x, y passing the absence checks in the same two rows.                            |
| `count`                   | Keep the first alignments and choose by number of supporting paragraphs alone.              |
| `single`, `three`, `five` | Require at least 1, 3 or 5 different supporting passages in place of 2.                     |

Also try the second election when its initial partners can use the very passages
they align (`reuse`). For `rotated_seed` realign with partners moved by one
question spelling in alphabetical order in each of the original training groups,
discarding any resulting self-links. Keep the alignment in the paper's sense
distinct from the estimated relationship. Several questions about the same
subject can still supply many of the paragraph votes.

Keep the second inventory, then change what it can do.

- `rotated` exchanges the two passage spellings in adjacent pairs of entries
  sorted by B, A, x and y. Leave both unchanged if B differs by a factor of more
  than two or either reassignment would link a word to itself. Also keep a final
  unpaired entry. Every spelling occurs the same number of times. A rotated
  partner can be missing from the supplied passage.
- `near_p` moves j to the neighboring position in the permutation that exchanges
  the first two positions, then the next two and so on, leaving any last
  unpaired position fixed. `near_q` does the same for i. `far_p` rotates passage
  positions by half the length rounded down. These operations preserve the
  **exact number** of contacts at each opening. Since x is absent from the
  passage and y from the question, the moved contacts cannot duplicate a literal
  match.
- `reassign` rotates j over increasing i by one place when there are at least
  two extra contacts and neither i nor j occurs twice. Otherwise preserve all
  contacts. This keeps all participating positions, including those whose words
  would otherwise disappear entirely in `rotated`.
- `shared` keeps the exchanges with a shared contiguous run of at least three
  letters. `strict` requires no such run and both spellings of length four or
  greater. `opening` and `later` split exchanges at the second question token.
  `neighbor` keeps contacts witnessed at an immediately neighboring alphabetic
  or numeric anchor in the new question and passage. `distant` keeps the
  complement. `firm` requires at least one third of the opportunities on the
  rarer side and one twentieth on the other to have supplied the correspondence.
  These are development comparisons motivated by the common function words seen
  in the first training inventory.

## Where did the new partner appear?

For every distinct alphabetic question spelling x having an elected partner y,
where x is absent from its own paragraph, test whether y occurs there. Report
those y already spelled out in the question separately. Compare competing y's at
the **same x**, including the results when neither appears in the question, the
candidate exposures B are within a factor of two and neither shares a
three-letter run with x. A frequent spelling can be present almost everywhere.
The movement of the answer itself is tested separately by the writing rules.

Where the answer is given, also ask whether y occupies one of its immediate
neighboring positions. A hit on the partner without a hit on the answer prevents
a discovery claim from relying only on a familiar discussion. Keep individual
article and spelling counts. A method that uses the topic without recovering the
assertion can still score on a presence comparison.
