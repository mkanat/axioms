# Keep the initial word fixed

A shortcut nearly matched the [previous intervention](conditions.md). It looked
only at the initial question word. That word differed by design. Here are two
stronger checks. We recorded this plan after inspecting previous answers,
training counts and several of the new **inputs**. None of the new opposite-form
references were available.

## Replace one internal word

Use the pairs H and H′ discovered by extending movers into statement anchors.
Compare `A H′ T .` and `A H X T .` for A of one to four words and a nonempty T.
Prefer the X seen with the largest number of distinct H, then most examples,
then alphabetical order. This gives `not`. For the same initial H, compare
`H A T ?` and `H A Y T ?`, requiring A in the 42 earlier shared openings. The
same criterion gives `really`. These are **also** the two leaders by number of
examples in their respective searches.

Take original Tatoeba `any` questions from the family and replication panels.
Restrict to the initial movers above, to rows with room for another word and to
rows containing neither X nor Y. Take the longest such opening A before the
family word. Insert X in one new question after A and Y in the other. Exclude
pairs with either normalized row anywhere in the original Tatoeba data. Their
unmodified sources have appeared in earlier tests. Treat this as a paired
intervention, with fresh answers only to the new arrangements.

Rank by the ID hash with prefix `internal/` on the first new ID. Take 160 pairs
with H a plain mover and 160 with H previously associated with simple addition
or a spelling change. Each pair now has identical length and differs by **one
internal word**.

Test the earlier combined writer and family procedure unchanged, denoted
`frozen`. It might remove an H even when a separate X needs it. Also test an
explicit further hypothesis from the alignments above. When X occurs exactly
after a witnessed A for these initial movers, reconstruct the statement
`A H X T .` and use the previous rule on the family word. This is `realigned` in
the new scores. Controls force this reconstruction for Y too, or hold the new
reconstruction fixed and vary the family decision.

## Move one word and preserve all the Masses

Four new AI authors each wrote twenty pairs of ordinary direct yes/no questions.
Use only words and a terminal question mark, 6–18 words, one standalone `any`, a
shared start of at least two words and exactly the same words in order after
removing `any`. The two positions cross an assigned word. The first three
assigned words were the three learned statement anchors with the highest minimum
number of preceding and following rows with the `any` family across both marks.
These were `didn't`, `not` and `don't`. Add `without` as a contrasting form
suggested by prior errors. Avoid other contractions or negation and avoid other
family words. For instance one pair concerns operating drills without
supervision. Authors were given topics for variety. They supplied neither
statements nor ratings.

These are deliberate probes with different things being asked about. There is no
presumption that shifting a word around preserves Meaning. The
[authored inputs](location.tsv) and [checks](separate.py) keep the constraints
on the task out of the writer.

## Outcomes

Use opaque IDs. Assign the two sides to different blocks by a hashed bit and
reorder within blocks. Use a distinct AI writer for each batch of 80 per
reference. No writer may see both sides. Use two references per request and the
existing [instructions](guidelines.txt). Require exact agreement on a nonempty
answer before scoring. Give the denominator including exclusions and count pairs
where **both** outputs are exact. Separate the earlier formation from the choice
of family word, including how many responses were reachable either way.

The first-word shortcut now sees the same initial Mass in each pair. Also
compare checking for the required anchors anywhere in the statement against
checking for them before the family word. In the authored pairs even the
multisets of words are identical. The new arrangement can still affect how the
writer handles other positions. These are targeted contrasts, with no claim
about their prevalence in English.
