# When the exact words are different, is the description still right?

[Similarity from Symbols](../../../../symbols.md) distinguishes where a symbol
can go from the concept it represents. A word can fit fluently and change a
fact. Conversely, several descriptions can convey a pertinent fact in different
words. Read the outputs of the [whole description study](../../write/plan.md) in
isolation. These readings are an external check. They supply no description to a
writer, resolve no ties and select no generation rules. A separate
[matched exercise](identity/plan.md) asks what distinguishes similarly described
subjects from one another.

The reading plan follows a practice exercise with invented cards, a check of the
data format, and a rehearsal of the drawing process with artificial answers on
the development paragraphs. Freeze it with the roles chosen in development
before opening the reserved pages.

## One candidate, one paragraph

Give a reader the first paragraph of an article and **one** short description.
Use the [rubric](rubric.md) to judge three questions separately.

1. Is this a natural, complete short English description?
2. Does it identify what the subject is or does?
3. Does the paragraph support every claim?

The main outcome requires **two agent readers independently giving full marks on
all three**, and the writer must have reached End with nonempty text. Keep every
sampled page in the denominator for each available writer. A pass, an empty
answer or a cutoff fails. Blank answers have no card. A nonempty cutoff receives
readings for the wording, even though the decision to end is missing. A
sensitivity check accepts one full endorsement instead of two while still
requiring End.

These are qualitative readings by agents with potentially shared biases. Readers
can agree on a mistaken interpretation. They evaluate support from the paragraph
only. A true fact learned elsewhere might be unverifiable here. A vague answer
can be entirely supported while conveying little. A precise answer can make a
material addition without contradicting anything stated.

## Comparisons

`shared` uses the original whole-description vote. `repeated` lets matching
Collections in the two paragraphs exchange places in the short description
before voting. `donor` takes the winner of that same vote and retains its
original wording. This isolates the exchange for that witness. Also include the
development choice `selected` (`linked_positions`) with its unaltered
counterpart `selected_raw`. These [broader votes](../../write/breadth/plan.md)
count agreeing positions, prefer repeated Masses preserved across the two rows
and admit shorter matches. The writer selected this pair on 63,833 development
articles with both rows before any test scoring.

Include two answers from the
[changed-origin study](../../meaning/write/plan.md). `meaning` tries alignments
learned between different Masses. `meaning_raw` provides the untreated answer
from that candidate pool. Keep passes where no applicable correspondence was
found. Use only the unconditioned predictions made with the short description
entirely absent. Never feed any judgments back into a predictor.

For all complete article pairs include the published description. A further
control demands two or more positions. Where possible, change a **single**
alphabetic Mass present somewhere in the paragraph to another alphabetic Mass
absent from it, leaving all other positions and length intact. Require that the
resulting description is itself the complete description of a different,
unsampled page from this split. This gives a separately attested use of both
words in exactly the same slot. The alternative can still convey a true fact
about this page, so measure the loss in acceptance instead of assuming it is
always wrong.

Construct this control **after selection** from pages with both rows. Exclude
already used pages, entities and paragraphs, including donors used for other
control changes. In sample order, choose the eligible donor with the least
`swap` hash for each page. If none exists, omit this control at just this page.
Compare its judgments to those on the publisher's own description on exactly the
same pages. All these controls are for evaluation only.

## Article samples

Process the following groups in order. Require a nonempty first paragraph in
every case. Use only
[clean descriptions](../../../corpus/descriptions/files.md). Eligible paired
pages have a present or cleaned label. Empty or null labels enter only the last
group. Removed and withheld rows enter none. Use a separate SHA-256 order per
group, keyed by page ID. Retain no repeated page, known entity or case-folded
visible paragraph across the samples. If too few remain, stop with those
available. No reallocation or search for favorable answers.

| Group    | Up to | Additional condition                                                                                                                                         |
| -------- | ----: | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Ordinary |   320 | Any pair                                                                                                                                                     |
| Changes  |   192 | Paired, `donor` and `repeated` both finished with nonempty descriptions and the wordings differ                                                              |
| Novel    |   128 | Paired, `repeated` finished with two or more tokens absent together from all training descriptions, all training prose paragraphs and this visible paragraph |
| Meaning  |    96 | Paired, `meaning` and `meaning_raw` both finished with nonempty descriptions and the wordings differ                                                         |
| Missing  |    80 | No publisher description                                                                                                                                     |

On ordinary pages the primary comparison is `repeated` against `shared`,
counting the pages where only one received both full endorsements through End.
On changes the primary comparison uses the same criterion for `repeated` against
`donor`. The remaining comparisons are descriptive. Conditioning on a change
makes this a different population. Further compare those cases where neither
wording matches the supplied description. In this group also distinguish a
single from several exchanges, equal from changed widths, a single from several
votes, and successes and failures of the writer's reverse substitution check.
Show each denominator. For the changed-origin study, show the ordinary subgroup
where both answers are complete. On its additional disagreements, show where
neither matches the published wording as well. Do not pool panels or add
overlapping subgroup counts.

Novelty concerns a whole contiguous sequence of case-folded positions in one
row. The [shared check](../plan.md) searches even inside a longer label, across
the entire 3.39 billion training prose positions, and anywhere in the supplied
paragraph. The novel panel comes after the earlier draws. A novel string can be
a common description with one word changed.

Repeat the principal comparisons and novel panel on the subset with no training
match of the **entire first paragraph** and no contiguous match of 32 positions
in it. Use the [common overlap records](../ledger.py) after drawing the sample.
A smaller shared Collection or closely related subject can still supply
evidence.

A post-selection sensitivity check uses the same whole-text novelty rule for
`selected` on **ordinary pages already drawn**. We added this check after seeing
the development totals for that method. It changes no panel, control or
assignment. The novel panel remains conditioned on `repeated` alone.

## Assignments

Fold the descriptions uniformly and retain token spacing. Keep the whole visible
paragraph including case. Assign every distinct, nonempty candidate per article
to two different fresh readers. When two methods give the same text reuse both
readings and retain each method's status separately. Each reader sees each
paragraph at most once and receives at most 56 cards. Agents receive only this
task's rubric, their own packet and an output path, with no shared conversation.
Each card has a different anonymous ticket. Readers see no ordinal, method,
vote, group, End status, control or other reader's decision.

The [assignment code](packets.py) orders articles, candidates, reader ties and
final packet display by separate SHA-256 keys. It balances lengths after
balancing card counts. Before dispatch, verify every sampled source, two tickets
per distinct display and one display at most per reader per article. Keep
digests of sent files and the private key. Recover the exact assignments and
check ticket identity, order, value ranges and completeness before scoring. Ask
the same reader to resolve formatting or omission errors before looking at any
results. If a reader cannot finish, replace that whole packet with an
independent reading before opening scores. Do not discard unfavorable readings
or adjudicate disagreements.

[Check the actual training rows](trace.py) for the eligible widest witnesses in
the saved evidence of every sampled article. Reconstruct each moved description
from its right edge to its left. Verify intervals, flank agreements, both full
ballots and which unchanged description the moving winner came from. The reverse
flag itself comes from the writer. This check uses the saved candidate set. It
does not independently discover all sites. A mismatch requires investigation,
never a replacement sample.

Report agreement by field and full agreement per distinct displayed suggestion.
Report individual reader counts. For paired differences repeat excluding all
articles seen by each reader in turn, leaving both judgments intact on every
remaining proposal. Reader variation, coverage of these panels and support in
one paragraph all limit generalization.

## Rubric rehearsal

Two separate pilot readers judged [24 invented cases](examples.tsv) in different
orders. The table preserves both judgments and the author's expectations, in
form, subject, evidence order. They agreed on all three fields on 23 cards. Both
accepted “relay team” for an opening that placed a team at a race while the
author had taken the race as the topic. Both took a bare country name as giving
a location. We made those two conventions explicit in the rubric before the main
exercise. The author had also taken “monthly” as too vague, while both readers
accepted it as a kind of magazine. The one disagreement concerned whether a
college could also be the farmers' cooperative that founded it. No pilot reader
or invented card enters the main results. The
[paired rehearsal](identity/plan.md#rehearsal) led to further clarification of
the same conventions in both rubrics.
