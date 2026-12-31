# What happens after the first wrong word?

When we let the writer of [an opening](../combined/plan.md) continue for more
than six positions, the opening at its next decision is partly its own work. We
can keep comparing it with the original. We can also check whether it finds an
ending, gets stuck, repeats itself, or carries one passage into another. These
questions follow from [aligning on successive Collections](../../../symbols.md).
We give no other mechanism for producing words or checking their grammar. The
[reader](../live/) can be used at an entirely new opening.

This plan follows pilot setup and answer verification. The pilot was used to
make the comparisons run. No pilot measurement will select the main rule. The
[individual ballots](../files.md) have already been tried on development.
Reserve the author's later text for scoring and blind readings after issuing the
replies.

## Pick openings once

Assign each article to one group or none by the first draw in
[sample.py](sample.py). Use the complete development or test ordinal including
empty articles. The second draw chooses one request within the article. A
request consists of the earlier paragraphs in the same article plus the visible
part of the current paragraph. The first paragraph has no preceding paragraph.
No attempt is made to ensure that there is more text to write.

1. **Random** takes four of 32 hash values. Draw uniformly among all visible
   positions in the article. This is the primary sample. Each article that
   contains text has the same opportunity to contribute an opening.
2. **Move** takes four other values. Choose among positions where the
   [whole confirmed return](../returns/support/plan.md) determines the combined
   writer's choice and changes the strong literal continuation.
3. **Dispute** takes two further values. Choose among positions where the
   combined whole writer and the strong whole literal writer differ, regardless
   of reason.

Do not pool these groups. Only the pilot reuses articles across them. The actual
readers never learn the group, the number of unseen positions, the originating
article's identity or how the cut was chosen.

## Decide, then align again

Take up to **36 positions** from each trial. Stop on a proposed End, an
abstention or the cap. End consumes one position and remains distinct from
silence. Keep every repetition visible. No limit on the number of words from one
passage is imposed. Treat the prefix plus everything written so far as one
Collection at the next decision. Give it the original earlier paragraphs in
order, except in the explicit control without them.

The label of a trial names the writer and how many positions to commit before
reopening. The two main comparisons are combined6 vs literal6, and combined1 vs
literal1. Keep comparisons to history6 and history1 to distinguish the value of
the new uses of positions from the value of simply having the earlier
paragraphs.

| Trials                  | Decision                                                                                                                      |
| ----------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| literal1 and literal6   | Strongest of the literal controls on the first or six-real question on development. Pilot uses Short One by column and whole. |
| one1 and one6           | Longest ending used in training, by column and whole respectively.                                                            |
| history1 and history6   | Direct article choice with the corresponding One fallback.                                                                    |
| combined1 and combined6 | First applicable change among [seven sources](../combined/plan.md) on the next or whole question respectively.                |
| whole1 and column6      | Same combined choices, varying the commitment alone. Whole rule one position at a time, column rule committing up to six.     |
| alone6                  | Whole combined rule without any preceding paragraphs. Every supplied opening is treated as a first paragraph.                 |

## Outcomes

Count all trials, positions actually written, the first error (including an
early or missed End), exact prefixes of 1, 6, 12, 24 and 36 real positions, and
complete agreement through a shorter End. For End, keep the number of correctly
predicted stopping positions even after a writing error and separate them from
exactly written passages. Count abstentions and reaching the limit. Track how
often a generated block is a repeat of earlier output or supplied text, and how
often an identifiable cycle of repeated text is still present at the cap.
Compare the same diagnostic on the actual continuation. These are measurements
of repetition. A legitimate passage need not avoid it.

For each comparison keep the paired directions. Distinguish matches with and
without long training overlap, newly used spellings, first paragraphs and later
ones. Compare the first and later decisions and count what happens when the
first six agree. The [all-opening experiment](../combined/chains/) covers exact
survival with much greater power. Exact words are only one possible good
outcome. [Blind assessment](reading/) uses independent readers including the
original references and control answers. [Source checks](sources/) ask how much
was supplied or copied.

[Issuance](run.py) includes single-writer replays. Check original ballots at the
first decision, and again at the latest possible aligned decision when the text
so far matches the author. Confirm that changing the hidden text, unrelated
trials or spelling IDs does not change the visible choice. No generated answer
becomes a training observation for the next trial.
