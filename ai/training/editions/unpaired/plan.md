# From unordered passages to new wording

Can the
[reciprocal process in the paper](../../../symbols.md#a-recursive-process-for-learning)
find useful examples of how to say something? Suppose someone gives us two
collections in English. We know where each passage begins and ends. They left
out the addresses and mixed up the passages independently. We want to use them
to write in the second edition, given the first edition of **another** passage.

Our first question is whether changing the origins for discovering whole pairs
helps the subsequent writer. Our second is how close the writer gets to the
result with the real correspondences. Can we account for a difference by
particular lost or misidentified pairs?

The paper supplies the ideas of signed positions, shifting origins and alignment
on presumed similar Meanings. The two earlier experiments supplied the
particular [discovery](../discover/) and [writing](../write/) procedures. The
discovery stage proposes which whole passages could have the same Meaning. Only
the selected **texts** enter the writer. For example, admitting a correspondence
of two words to find a passage never gives the writer permission to substitute
one word for the other. It has to find its own evidence.

## Scope before opening the fresh editions

We used the existing [six-edition study](../../corpus/editions/) to design the
test. The pilot uses BBE and YLT on the original 22,875 training addresses and
3,327 development addresses. We have seen previous results from these works,
including the test books. The pilot pairing counts and checks informed this
plan. We chose the following directions, controls and main comparisons
**before** scoring the pilot writer.

A separate preparer has two new English editions, called `one` and `two` here.
The preparer can see and verify both, and has communicated format, public domain
status, extraction decisions and counts. We have withheld the source identities
and wording from the experimenters responsible for discovery, writing,
comparison and independent checks until our collective freeze. The fresh test is
of new renderings. These books, and much of what is said in them, are familiar.

Keep the [book partition](../../corpus/editions/lookup.py). Use only the 22,124
training and 4,251 test addresses retained across all eight texts. Restrict even
an older input edition to these shared addresses. We use the new development
collection only in the subsequent overlap screen. The filtering and provision of
roughly corresponding passage boundaries are prior help. This experiment does
not discover either boundary. The main comparison gives every training passage a
counterpart somewhere. The [partial collections study](parts/) relaxes this.

- **Main comparison** uses the two new renderings together. Discover once, `one`
  on the left and `two` on the right. Write in both directions using the same
  unordered pairs.
- **Mixed editions** pair each new edition separately with BBE and with YLT,
  putting the old edition on the left and writing in both directions. BBE and
  YLT gave a particularly difficult pilot. These eight directions are separate
  from the main comparison. Hold all decisions fixed even if the two new texts
  prove to be closely related.
- Run each combination independently. The writer never pools renderings or reads
  a third account of the new passage. The researcher can later compare
  directions on common addresses.

Each side is a multiset of complete, case-folded, space-separated token
sequences. Keep punctuation and repetitions. [Read](cohort.py) one inventory at
a time and sort each by its own full token tuple before projecting it for
alignment. Each discovery input gives just the text. The program can see neither
the index in the original file nor a comparison of original addresses. For
writing, sort the complete selected pairs by source then target token tuples in
that writing direction. This also removes any dependence on the order of
editorial addresses when using known pairs. Preserve multiplicity.

## What gets passed to the writer?

Use the [full search and controls](align/plan.md). The main succession is as
follows.

1. **First** aligns identical alphabetic words in order. Keep only unique
   reciprocal passage choices sharing at least two distinct uncommon origins in
   each direction. This is alignment by Mass.
2. Read the intervals between successive matches. Ask which different spellings
   appear in the same signed positions from either edge. Use repeated
   observations and unique reciprocal preference to propose pairs of word
   Meanings. In **Second**, our focus, add these word links as possible new
   origins and redo the whole passage search. This can change which passages
   qualify and which positions match in them.
3. **Third** admits still more word origins based on the observations in Second.
   It searches again. Compare it with drawing more links from the first set
   alone (`unused`) or after dividing the same pairs anew (`divide`).

Also write from the whole-passage evidence for new links (`topic`), equal
distances from opposite edges (`opposite`), shuffled word correspondences
(`rotate`), literal alignment with unit weights (`order`), literal agreement
without word order (`words`) and spelling links (`letters`). Give the writer
each source's unique best eligible Second choice even without reciprocity
(`forward`). For reverse writing this uses the backward choices. Include `flat`,
`mirror` and `different` in discovery comparisons alone.

### Hold the available wording or amount of evidence fixed

The [anonymous controls](controls.py) use the two independent text inventories
and observed selections. All of them exclude the editorial keys.

- **Shuffle** keeps exactly the same complete source texts and exactly the same
  complete target texts as Second. Sort the pairs by SHA-256 of folded source,
  tab and target, and give each source the next target, wrapping around.
  **Nearby** orders the same pairs by target length then target token tuple.
  Exchange adjacent targets, cycling the last three for odd sizes. This keeps
  target lengths close and often preserves an opening. Both controls change
  every assigned target. We reverse the altered pairings intact for reverse
  writing.
- **Random** offers the entire training inventory on both sides. Sort each
  independently by the same digest with the opposite field empty, then pair
  corresponding ranks. It need not exclude incidental correct matches.
- **Equalfirst** and **Equalsecond** each take the smaller of the First and
  Second counts, using the first pairs by the same digest. A common pair has the
  same key in each sample. This measures the effect of selection at one matched
  count. It does not replicate every possible draw.

### Restore the true addresses for five privileged controls

[Only these controls](references.py) receive editorial correspondences in
training. Prepare them after all anonymous pairs have been exported.

| Training file | Evidence available to the writer                                                   |
| ------------- | ---------------------------------------------------------------------------------- |
| `oracle`      | Every true pair. This comparison has all the evidence and can still make mistakes. |
| `verified`    | Drop every Second pair with mismatched addresses.                                  |
| `source`      | Retain every Second source and supply its actual counterpart.                      |
| `target`      | Retain every Second target and supply its actual counterpart.                      |
| `quota`       | Take a digest-ordered sample of true pairs equal in count to Second.               |

Repairing a source changes the target inventory. Repairing a target instead
changes the source inventory. For each endpoint, compare the result of repair
with Second, then the result of adding the missing true pairs with that repaired
set. The two differences always sum to Oracle minus Second. Also compare the
effect of dropping wrong pairs with the effect of adding all missing ones to
Verified. These are different paths through an interacting procedure. None
identifies a unique additive cause. Quota checks whether the ease of the rows
retained by discovery matters even at equal size.

## Writing

[Supply](prompts.py) the whole new source and a visible opening of the second
rendering of length k, for every k from zero to the last real token inclusive.
Order first by k and then by source and visible token tuples. A repeated prompt
has identical bytes. The writer sees no address, rank, answer choices or
indication of remaining length. Each reading starts from the supplied wording
again. [Write](write/interface.md) up to six more positions or an earlier End,
and through End for k equal to zero or six. An empty opening requires a complete
reply in the other edition. We still provide the whole source. This is a test of
restatement.

Keep the earlier Strong writer, including its two new divisions of the training
passages. Start with literal word agreements and divide the remaining intervals
on inferred correspondences. Count exchange proposals at matching positions in
the original and in the words just written. Compare six controls on each set of
training texts.

- **Seed** uses the initial literal divisions and placement.
- **Limited** stops changing the wording after its first exchange.
- **Copy** uses the actual cut of Strong and copies from there.
- **Align** places the opening by literal agreements and copies.
- **Loose** and **Pivot** get exactly the two inventories from the particular
  training file, with every proposed association withheld. Loose substitutes
  words observed between the same neighbors. Pivot uses prior target positions
  and the next source position. Compare both on Second's selections and also
  when they can read the entire training inventories. Require the unpaired
  controls to give identical outputs under the matching shuffles.

Record all ledgers and their digests before consulting test scores or selecting
examples. Retain unsuccessful replies. Independent [checks](checks/plan.md)
include relabeling, reordering, isolated prompts, and recomputing alignment and
writing decisions.

## Measures

The **primary writing measure** is exact recovery by Strong of the next six real
tokens, including punctuation, after a nonempty opening with that many positions
remaining. An early End is a miss. Pool all eligible openings in the two
new-to-new directions, weighting each opening equally. Report the directions
separately and repeat in the mixed group. Compare **Second with First**,
**Second with Shuffle**, and **Oracle with Second**. An improvement over Shuffle
alone would not establish a benefit from rediscovery. In particular compare
Second with Topic, with the one-way search and with equal numbers of examples. A
stronger result from any alternative counts against the need for the more
elaborate procedure.

Count gains and losses on exactly the same openings. Report directions up and
down and sum gains within each book across directions before counting the books
up and down. The same words recur in nearby openings. Different renderings and
books are related. All counts are descriptive. Supplementary measures include
the following.

- Score first positions including End, real lexical words, new lexical words,
  correct stops, and the decision to continue when words remain. A lexical token
  begins with a letter or number. A new spelling occurs in neither visible part
  of the request.
- Score one six per passage at k equal to zero and at k equal to six, when there
  are six real positions to score. Report complete replies including End at zero
  and complete endings including End at six. At six require at least six more
  real positions. Also report complete replies where the target differs from the
  source, and complete results needing at least two different new lexical
  spellings anywhere in the remaining text.
- A **clear** passage has no run of eight alphabetic words, or whole shorter
  projected passage, in any earlier training or development reading. Remove
  nonalphabetic tokens before testing. A match in any version disqualifies the
  address. A **novel** six contains six real tokens with punctuation, absent as
  a unit from every training reading and either part of the visible input.
  **Hard** requires both and at least two distinct new lexical spellings in the
  six. Search all six old plus both new editions, including even original
  training and development addresses omitted from the fresh collections. In the
  pilot use the old six against training alone. These flags affect scoring
  alone.

For [discovery](recovery.py), count accepted pairs, correct unambiguous
addresses and the number of matching text pairs allowing duplicates up to the
number of actual occurrences. Report wrong assignments and omissions, including
by number of shared uncommon words. Account for each gained or lost pair by its
eligibility and the possible changes to the aligned path. Count new true pairs
where neither endpoint occurred in any earlier pairing, including the subset
with no uncommon spelling in common. Even those rows supplied evidence of which
words occur frequently. [Check proposed word links](transfer.py) on test
passages separately. For each pair of spellings count where each appears only in
its own edition at the same address. Also check links with no occurrence
together in corresponding training addresses. Co-occurrence under a number is
limited evidence of Meaning, even when one spelling replaces the other.

## Follow one change

After scoring, use the [independent vote recount](votes.cpp) on the changed
answers in each main direction. Seek a gain and a loss where a newly discovered
pair supplied a vote for the first difference. Require that some new spelling
link be essential for this pair to pass the two-origin gate, even ignoring
order. [Prefer](probe.py) short votes from distinct passages and links absent
from the entire request and reference. Examine up to eight candidate chains per
sign on the two-edition pilot and on the new-to-new pair. If either sign is
missing in the latter, repeat in the mixed directions in the order `bbe-one`,
`bbe-two`, `ylt-one`, `ylt-two` until both are represented or we have used all
four. Report the search even when it gives no such example.

[Withhold](intervene.py) just the chosen passage pair and retrain the writer.
Then withhold the spelling link everywhere and rerun the complete second search.
Try restoring just that one passage pair, keeping every other new association.
Report a selected trace when each removal reverses correctness and adding the
pair back restores the response. Also withhold a different link necessary for at
least one other association, favoring similar support and exposure. These
deliberately selected examples can show a chain of dependence or a mistake. They
give no estimate of how often a particular link matters.
