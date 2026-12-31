# What happens when a writer resumes from its own opening?

A writer has already produced six positions of a passage. Suppose it gets that
same text afresh, with the complete original source. Will it finish the same
way? The [plan](plan.md) separates two things that can be lost at a pause. The
last issued position may be partway through a longer Collection. Even at a
boundary, matching the new opening can change the source position.

## A one-word intervention

Give two observations.

| Source                    | Target                            |
| ------------------------- | --------------------------------- |
| we hurried home soon .    | we hurried to our house soon .    |
| we walked home together . | we walked to our house together . |

The writer can now exchange `home` for `to our house`. On the next source it
proposes an entire new rendering.

> we will walk slowly back home and talk to max before noon .

> we will walk slowly back to our house and talk to max before noon .

Stop after `we will walk slowly back to`. The first part of `to our house` is
already visible. With the original source position preserved the writer finishes
it and continues normally. But if the opening is supplied as a fresh request,
its `to` matches the later `to` of `talk to max`. This is the resulting passage.

> we will walk slowly back to max before noon .

The result is grammatical enough to pass casual inspection. The destination has
changed and the conversation is gone. Changing just `talk to max` to
`talk with max` in the source removes the distracting occurrence and restores
the full continuation, including the house and the conversation.

To put the second `to` outside the original six forward source columns, insert
`read the long letter from the school board before we` immediately before
`talk`. The same failure persists. Now keep **every original word** available
for writing. Hide only the distant `to` when aligning the opening, then put it
back before voting. The whole continuation returns. Hiding `max` during
alignment instead leaves the omission.

The [small test](test_resume.py) crosses short and long distance with a one-word
change and two opening types. Removing `slowly back` puts the pause after the
complete proposal `to our house`. Here too the later `to` changes the ending.
All four cases with `talk to` lose the intended continuation on a fresh
alignment. All four with `talk with` retain it. The interventions recover both
long-distance losses by hiding `to` and neither by hiding its neighbor. These
are deliberately constructed examples using supplied associations. They are
separate from the corpus counts.

## A different destination at the same origin

A fresh vote can even change the result when both coordinates are remembered.
The second small test supplies seven cases of `back home` with these changes.

| Rendering of home | Followed by and | Followed by other words |
| ----------------- | --------------: | ----------------------: |
| to the station    |               2 |                       0 |
| inside            |               2 |                       0 |
| to our house      |               0 |                       3 |

For `we will walk slowly back home and talk with max before noon .`, the closer
match on `and` gives a tie. Dropping that column brings in three votes for
`to our house`. Now pause after the first word of that proposal. When `to`
becomes part of the supplied opening, `inside` is no longer admissible. The two
station votes suffice at the more specific positions. The writer says
`we will walk slowly back to the station and talk with max before noon .`
despite resuming at exactly the same source and target coordinates.

Finishing the original proposal before realigning retains `our house`. Changing
only the source's `and` to `then` also keeps the destination stable. The example
isolates what changes when a partially written Collection is treated as a new
constraint.

## Earlier editions as a pilot

The [pilot counts](pilot/replay.tsv) combine both directions between Basic
English and Young's Literal for the development books. All 6,361 passages with
twelve or more reference positions elicited at least six positions from each of
the three writers. These passages have appeared in related work. They test the
implementation and illustrate the comparison.

| Pairing            | Different endings on reset | Of these, shorter | Different after six correct positions |
| ------------------ | -------------------------: | ----------------: | ------------------------------------: |
| Second discovery   |                        318 |               315 |                              17 / 342 |
| Editorial pairs    |                        321 |               319 |                              16 / 336 |
| Shuffled discovery |                         44 |                44 |                               0 / 165 |

With second, resetting changed 105 of 302 endings when the cut split a proposal,
and 213 of 6,059 after finishing one. At those boundaries 212 changes moved to a
later source position and one moved back. All 1,647 openings copied directly
from the source resumed unchanged. These groups differ in difficulty. A writer
that changes few words has fewer occasions to find a new alignment.

Continuing uninterrupted produced the next six exactly 117 times. Resetting
gained one and lost eight. Giving the actual opening achieved 205. The
uninterrupted writer matched just eight complete suffixes and three complete
passages in this group. Preserving the coordinates restored **every** original
ending here. The tie example above establishes a possibility that did not occur
in these development results.

The [distant control](pilot/distant.tsv) found 159 matches beyond the first six
forward columns in the prespecified subset. All 159 resets shortened the
passage. Hiding that one Mass during alignment restored 89 uninterrupted
endings. Hiding its immediate neighbor restored none. Of the 13 with correct
first six positions, hiding the distant occurrence restored eight.

### Changing who was angry with whom

One clear pilot passage was Revelation 12.17 from Young's Literal to Basic
English. The source begins as follows.

> and the dragon was angry against the woman , and went away to make war with
> the rest of her seed

The writer reached the correct first six positions and continued.

> and the dragon was angry with the woman and went away to make war with the
> rest of her seed

Reopening after the first `with` moved the next source position from 6 to 16.
The writer had aligned its newly produced `with` to the one after `war`. This
gave a fluent but different claim.

> and the dragon was angry with the rest of her seed

Hiding that later `with` restored the original continuation. Hiding the
following `the` did not. Even the restored text still differed from the target's
`make war on`. Elsewhere, hiding one occurrence could leave major omissions in
place. In Nahum 3.7 the visible `to` of `and it hath come to pass` found a much
later `to`. After it was hidden, the writer still skipped the destruction of
Nineveh and continued with part of the closing question.

## Reading the tables

The [writer](program.cpp) starts with an empty opening, reaches End, then issues
alternatives using its own first six positions, even when incorrect.
[The scoring program](score.py) compares these to the uninterrupted
continuation, the response to six actual reference positions and the reference
ending itself. The [checks](read.py) require identical writing from identical
origins and verify the overlaps with independently issued main forecasts.

- `kept` continues uninterrupted. `reset` realigns on its own opening, `pinned`
  preserves the source and target coordinates, `literal` uses only literal
  matches to realign, and `delay` finishes a split proposal before realigning.
  `given` starts from the reference opening.
- `n` counts eligible attempts. `ready` counts those with six actual positions
  issued. `same`, `shorter` and `longer` compare against the uninterrupted
  ending. `restored` and `disrupted` describe changes in sameness relative to an
  ordinary reset.
- `six` scores positions seven through twelve. `end` scores the whole remaining
  suffix including End. `whole` additionally requires the first six. Gains and
  losses in these columns compare that method to the uninterrupted writer.
  Giving the reference opening already supplies its first six words.
- `far` and `far_changed` cover eligible distant anchors and the subset where
  resetting actually changed the ending. In the paired distant table,
  `ordinary`, `hide` and `neighbor` count matches to the original ending.
  `hide_only` and `neighbor_only` count restorations seen in one of the two
  interventions when restricting to `far_changed`.

[Reproduction steps](../) generate the per-book files and the pooled summary.
The [blind protocol](plan.md#blind-comparison-of-source-fidelity) uses an
additional sample from changed lexical continuations.
