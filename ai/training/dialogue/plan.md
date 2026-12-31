# Plan fixed on 2021 exchanges

Can an answerer use a question to choose a word that has yet to appear, and can
that choice serve as an origin when writing the intervening words? This extends
the [book dialogue study](../answers/dialogue.md) and
[changes at two positions](../utterances/README.md). Our unit is a pair of whole
turns. We use exact Masses, adjacent Collections, Start and End, signed
positions, counts of observed positions, and intersections of alignments from
[Similarity from Symbols](../../symbols.md). The particular thresholds and
priorities below are our experimental choices.

The design uses no dictionary, grammar, supplied language analysis, speaker
identity as input to word choice or fitted model. The response may itself be a
question. A neighboring utterance need not actually answer anything.

## Sources and what is visible

Use the chronological
[ParlaMint-GB 5.0 preparation](../corpus/speech/README.md). Take every
uninterrupted pair of consecutive turns with different identified speakers in
the same debate section where the first turn ends in `?` and contains 3 to 192
positions. Retain tokenized punctuation, case-fold and preserve order.
Overlapping pairs are allowed. A turn can answer one person and then put a
question to a third.

| Part                 | Years                | Role                  |
| -------------------- | -------------------- | --------------------- |
| Earlier observations | 2015–2020            | All writing evidence  |
| Development          | 2021                 | Choices and debugging |
| Evaluation           | 2022 through July 21 | One final comparison  |

[Preparation](pairs.py) writes 135,973 earlier pairs containing 10,124,360
question positions and 6,131,877 reply positions. Retain the first 48 positions
of each old reply, plus End only if reached. Another 265,922 old turns,
80,335,842 positions, have **no source row** in those pairs. Keep their whole
text as a second collection of position witnesses. The full old speech index
with 108,720,991 positions checks verbatim reuse, including the otherwise unused
ends of responses.

For each new question Q, evaluate every visible length k from 0 through 31 that
the recorded reply reaches. Include k equal to the reply length to test an
actual stop. The [writer](respond.cpp) receives Q and just these k positions of
R. It can see neither the remaining words nor how many remain. A separate field
supplies a different Q only for controls. The writer never retains earlier
predictions, speaker names from metadata, earlier evaluation exchanges or an
inventory extended by earlier prompts. The scorer opens the separate references
after generation.

## Which positions go together?

A known Collection C ends at the last visible position of R. Its next position
is +1. C is the longest suffix of up to six positions with at least two
occurrences followed by a position in old replies. Reply Start counts as one
position. Fall back to the empty Collection if needed. Each occurrence records
every constituent's signed position in this same row. Write D(y) for occurrences
of y after C in earlier replies, E(y) for occurrences after that **same** C
among other turns. For the empty C, use only D. The two counts have separate
maxima. End is a possible continuation.

[Tables](tables.hpp) also align the entire earlier question before reply Start
and the first 48 positions on the other side. For an earlier Q containing x and
an R containing y, count one witness per pair. When x differs from y, require y
to be absent from the earlier Q. Count x and y separately, once per question or
reply respectively. Put a directed proposal x → y in the table when all these
conditions hold.

- Both occur in at least 5 and at most one tenth of the corresponding turns.
- There are at least 5 witnesses spanning at least 4 dates.
- Among questions with x, the fraction followed by y under the witness rule is
  at least ten times the fraction of all replies containing y. Record the
  integer part of this multiple.

Also compare the two sets of ordered neighbors of x and y. One common slot means
that both were observed with the same Mass at −1 and the same Mass at +1
somewhere in earlier Q or R texts. Exclude Start and End. This measure can
describe interchangeable placement or a coincidence. A directed link is a
**candidate** relation of Meaning. Adjacency, common positions or even correctly
anticipating y cannot establish identity of concepts.

Activate a proposal only if the new question includes x, the response so far has
used neither x nor y, and y is absent from the new question unless y equals x.
Apply this to the generated prefix at every step. The local fallback has no
novelty restriction.

## Short completions

The [writer](methods.hpp) appends its choice to the current reply and repeats
until End or six positions. Every method starts with exactly the same visible
reply. Resolve ties among response words by first occurrence in training
replies, which stays unchanged under question permutation. For the links, visit
x in vocabulary order, then y in witness encounter order, retaining the first
exact tie.

| Method       | Rule                                                                                                                                                                                                                                                                        |
| ------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Local        | Highest D, breaking ties with E.                                                                                                                                                                                                                                            |
| Other        | Highest E, then first encounter. Fall back to Local without E evidence.                                                                                                                                                                                                     |
| Copy         | Continue the longest visible suffix repeated within Q if it has at least two positions and a follower. Prefer the last occurrence on ties. Otherwise use Local.                                                                                                             |
| Front        | At k below six align reply Start and all k visible words with the start of Q. Use the longest question beginning up to four tokens, leaving the final question mark out, that has at least ten matching old pairs. Take the most common next position. Otherwise use Local. |
| Echo         | For y equal to x, require positive E at least a quarter of the maximum E. Prefer E, then D, then the observed multiple and witness count. Otherwise use Local.                                                                                                              |
| Add          | For different x and y with positive D, take the most frequent by D, then E, observed multiple, witness count and common slot count. Use it only if D and E are both positive and each at least a quarter of its respective maximum. Otherwise use Local.                    |
| Both         | First available of Front, Echo and Local.                                                                                                                                                                                                                                   |
| Full         | First available of Front, Echo, Add and Local.                                                                                                                                                                                                                              |
| Corroborated | First use Front if possible. Otherwise combine identical and different x,y in one comparison. Require both quarter checks before ranking as in Add. Fall back to Local.                                                                                                     |

Three additional probes write one position only. **Raw** omits the quarter
checks from Add. **Switch** requires a common slot, D(x) positive, D(y) zero and
E(y) positive and at least a quarter of the maximum E. **Untested** also
requires the common slot, D(y) zero and D(x) positive but requires E(y) zero and
D(x) at least a quarter of the maximum D. For these last two, prefer E(y), D(x),
the observed multiple, witness count and common slot count, in order. They
directly test whether the shared placements and the change of form warrant
placing y after C. Use Local if no candidate qualifies.

## Controls and repeat checks

1. **Wrong** uses a different question with the same actual reply prefix. Within
   each chamber, sort by debate, respondent, then a fixed hash of the question
   turn ID. Give each prompt its predecessor's question cyclically. Swap
   assignments if a donor question is actually this very reply turn. Keep the
   question multiset, including natural repetitions. Report separately the cases
   matched on both debate and respondent.
2. **Shifted** disrupts the earlier question–reply pairs by that same operation
   before counting. Keep old replies in place, along with dates used for the
   four-day rule. Require the Local predictions to be identical. **Reverse**
   reverses just the new question before its last question mark. This disrupts
   Front while exactly preserving the words available to the directed links.
   **Transpose** reverses the earlier directed links and their retained
   evidence, then applies Add.
3. **Omit** designates an opaque speaker ID if the first byte of SHA-256 of
   `dialogue-v1/` followed by the ID is below 64. Exclude every earlier pair
   with either person designated, and every other earlier turn by a designated
   speaker. **Matched** instead keeps exactly the same numbers of pairs and
   other turns in turn-ID hash order, restoring chronology. Both use 78,216
   pairs and 197,653 other turns. Score the same prompts with a designated
   respondent. Speaker IDs have no place in selecting a Mass.
4. **Formula** means k below six on a reply whose opening three positions recur
   at the beginning of at least one per cent of earlier replies. This
   reference-defined check and the k ≥ 6 and k ≥ 16 cuts separate early
   conventional gains. A **new pair** has no identical ordered speaker pair in
   the earlier selected exchanges. A **new respondent** never appeared in any
   earlier training turn.
5. **Clean** in the short score tables means k ≥ 6, first occurrence of this
   folded question in the evaluation part, neither turn a chair turn, neither
   turn repeated whole or with a 32-token run from any training turn, and next
   target outside the surname check. These are retrospective slices. Clean in
   the target-selection table uses only the question uniqueness, chair and
   repeat conditions. The surname check uses all alphabetic-bearing components
   of surname fields in the release-wide list of people, including ordinary
   words that coincide with names. It misses names absent from the list. It
   never enters generation.

## Choosing a future origin

[Construction](construct.hpp) runs also at k = 0 and 8. The system chooses a
later word Y and an arrival distance d from 2 through 12 before writing up to 16
new positions. Neither Y nor d comes from a reference.

1. Strengthen the different-word links to at least 8 witnesses and a 20-fold
   multiple. Among the available x for Y, take the one with the largest fraction
   of earlier x questions receiving Y, in whole basis points. Require at least
   five per cent and either another such 8-witness, 20-fold cue in the question,
   or at least two old link witnesses where x has a matching immediate neighbor
   on the same side in the new Q. The matching neighbor can vary between
   witnesses. Keep the first tie.
2. Use only the first occurrence of Y in each old opening of 32 positions.
   Consider each d for which at least two of these old rows have Y at that
   distance after the visible suffix. At k = 0 the left origin is Start. At k =
   8 require at least two matching suffix positions and consider up to six.
   Prefer longer matching suffix, higher fraction in step 1, more distinct cues
   for Y, more matching placements, larger observed multiple and earlier d, in
   that order. Break ties by Y's order of encounter. Separately count whether
   the chosen x → Y link and placement ever had the **same old row** among these
   first occurrences.
3. **Narrow** uses Y as a second origin. With j positions left before Y, take
   old replies with the last visible word and a candidate in the consecutive
   columns −j−1 and −j relative to Y. Start can serve as the first of these.
   Prefer the candidate with the longest independently repeated left context in
   old replies up to width six, then its D at that width, the number of matching
   placements relative to Y, and E at that width. The next step treats this
   choice as its left origin. **Wide** requires the last two positions instead
   of one, except at Start. Both end the interval on Y and then use Full. This
   test permits a new intersection of independently witnessed positions. It can
   also reproduce a whole old phrase.
4. **Forced** keeps the same Y and d and uses Full before and after Y without
   the intervening alignment. It respects an earlier End. **Old** uses the first
   matching old placement, copying from that point all the way through the
   requested length or stop. **Ordinary** uses Full throughout. **Literal** runs
   Wide with the identical-word links instead, retaining the same evidence and
   neighbor checks. **Displaced** runs Wide using the wrong question for its own
   choice of Y and d. With no eligible goal, use Full on the corresponding
   question.
5. **Splice** keeps Y and d. Align two old replies on Y. The first must support
   the chosen placement. The second can place Y at another distance from Start.
   Find a shared uninterrupted Collection **before Y** and different observed
   words immediately outside it on both sides. Use the left row up to and
   including this shared interval, then the right row through Y and the
   remaining positions. Require the changed left position within the new
   material. Prefer longer shared interval, then a right donor witnessing the
   chosen x → Y, then more initial positions agreeing with Ordinary before the
   join, then a later join. Resolve ties by earlier donor rows. This necessarily
   changes both donors' contributions through Y. A third row might already have
   the entire result.
6. **Checked** requires the right donor to witness x → Y and an additional check
   on both sides of the join. With C consisting of the left donor's changed word
   followed by the shared interval, require C at most six positions and used at
   least twice as a left context in old replies. Its next word from the right
   donor must have D + E ≥ 2 and meet the quarter rule in at least one of the
   two texts. Both splice procedures fall back to Wide if they cannot join the
   two intervals. Score the existence of a join separately and reconstruct every
   declared join from its two old rows.

## Measurements fixed before evaluation

- Count exact true next positions and exact runs of 2, 3 and 6. At each horizon
  h require the human transcript to reach position h, including End once. A
  premature stop misses later observed targets. Also score position h regardless
  of preceding mistakes. Report paired wins and losses, dates with positive and
  negative change, and the largest gain attributable to one date or one
  respondent. Repeated positions and speakers are dependent. There are no
  independent-trial significance claims.
- A **fresh** target is alphabetic and absent from Q and every earlier position
  of the recorded reply. A **rare** target is fresh and occurs in fewer than one
  per cent of old 48-position replies. This mask is fixed using the original
  prompt and recorded history for all methods. Primary contrasts for uncommon
  content are Add against Local and Wrong Add on rare positions, including later
  clean positions and the same-debate, same-respondent control. Compare Full and
  Corroborated to Local over all prefixes and in those slices. Also count exact
  six-position runs without an End that were absent both from every old training
  turn and from the visible question and prefix.
- For a change from Local, examine whether x → y and C followed by y ever shared
  an old link witness. Check exact old use of the last six visible reply
  positions plus y and of all six generated positions. Flag a close spelling if
  x and y share the first four characters or have unit edit distance at most
  two. Report both directions of change. These activation checks condition on a
  method's decision.
- For a chosen Y, count exact arrival at d and occurrence anywhere within the
  next 16 and 48 recorded positions, including cases where both the genuine and
  displaced prompts have an eligible choice. Hold Y fixed and compare the hit
  count at d with the mean over the ten other possible distances 2 through 12.
  Score exact positions before Y, the text through d and the whole new span
  separately. Search the full speech training index for exact contiguous reuse.
  For comparison methods lacking this Y, use the same length d. A natural new
  combination can still be made of copied pieces. For an actual splice, count
  positions through Y differing from the nearer donor when aligned on Y. Missing
  positions are differences. Search separately for any run of eight consecutive
  positions in old training turns.
- Read [anonymous displays](blind.py) with [this rubric](rubric.md). Take the
  first occurrence of each folded Q, excluding Qs with an exact or 32-token
  training repeat. Require an eligible different-word goal. Take up to 96
  distinct debates at k = 8, then 96 others at k = 0, in ascending SHA-256 order
  on `dialogue-v1/main/{k}/{question turn ID}`. In a separate challenge draw up
  to 64 more at each cut in the same order using `challenge` in place of `main`.
  Require an actual Checked splice, lead through Y absent from training, distant
  x and Y spelling, and neither cue nor choice a listed surname component. The
  challenge deliberately selects Checked's new constructions and cannot estimate
  ordinary coverage or novelty.
- Deduplicate identical displays within each context. Give each two readings
  from separate agent sessions. A reader sees at most one version of any
  question. Show no method, source labels or later words. Include the actual
  continuation in the same presentation. Require both to give at least a given
  level. Report agreement, generic fit, question-specific material, new relevant
  details, direct answers and the overlap with verbatim reuse. These are
  judgments of textual fit by a shared underlying model. They cannot validate
  factual assertions.

## Development decisions

On 575,170 development prompts, the question opening proved substantially more
useful than the question ending. Copying from a single shared token often
continued the wrong phrase. We tried vertical counts in replies alone, then
required independent support from other turns. We examined count ratios in
powers of two, cue repetition, common slots and different rank orders. Quarter
support retained useful cases. Forcing an uncorroborated position was
particularly poor. We retained it as a diagnostic. Front and Echo gained many
ordinary positions. Echo also displaced correct fresh words, motivating
Corroborated.

For future origins, ranking by the observed multiple alone often chose isolated
procedural terms. We compared raw counts, concentration, number of cues,
agreement with adjacent positions and the fraction of questions followed by a
particular reply word. The stricter evidence conditions reduced proposals and
retained more actual later occurrences. Wider alignment frequently copied whole
stretches through Y. This motivated the two-donor test and a stricter check on
both changed positions. All alternatives are experimental constructions. The
paper does not prescribe these thresholds or a particular way to resolve
ambiguity.

Two readers tried one development packet of 64 anonymous displays. Their grades
coincided on 56 displays. They agreed on fit at level 2 or above on 59 and on
added detail at level 4 or above on 62. These practice readings are excluded
from the evaluation. A separate synthetic audit caught an ordering issue in
which vocabulary IDs from old questions could break ties in Local. Reply words
now receive IDs before any questions, and Local must be identical under training
displacement. Both changed outside positions of a splice must be actual words or
punctuation, excluding a missing position at a boundary.
