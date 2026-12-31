# Test plan for speakers

This plan fixes the 2022 evaluation after examining training through 2020 and
development in 2021. The frozen files include the programs, this plan and
development results. The [corpus](../corpus/speech/README.md) gives the source
and year boundaries. None of the readings supply training evidence.

## Units

The two matrices in [Similarity from Symbols](../../symbols.md) here describe
different units. One row puts speaker Masses in turn order. The other puts
words, punctuation and End in order inside a turn. Within a debate section,
clear the speaker history at any note or unidentified speaker. Fold word case.
Resolve equal counts by alphabetical order except where specified as
abstentions.

Use all training years for the address study. In the five-turn study, use
2015–17 to recognize a speaker position from words and 2018–20 to write. Keep
development and test years separate from all counts, including speaker histories
used for alignment across debates. Within a held debate the previous identities
in that debate are visible. Supply the identity of the current speaker. Never
supply a later identity.

## Five speakers in order

The two most frequent patterns in five consecutive training turns were `ABACA`
and `ABCBD`. Letters indicate equality within the five positions. The last
letter is the current turn. We expect the last position before End to contain
`?` more often in the second group. A mark by itself cannot tell us what the
speaker was doing.

- The main contrast uses people seen in **both** positions. Give each person
  equal weight and compare their two rates. Also match person and calendar
  month, person and nonempty debate heading, debate section, and chamber and the
  first five Masses when a sixth is present. Count separately the retrospective
  subset of adjacent examples in opposite positions. Check the supplied chair
  label only after writing.
- Counting earlier appearances alone separates the two main patterns. Compare
  `ABCBD` with `ABACD` for the same current count and same previous four counts
  up to renaming. Include `ABCAD`, where the immediately preceding speaker also
  appeared once earlier, at a different offset.
- For the principal open continuation comparison, give the first **five**
  positions. Also show 3, 12 and 24. Eligible turns include those that end
  immediately after the prompt. Score the exact next Mass including End and
  exact stretches of two and six actual Masses where that many remain. Each
  method advances from its own output. Compare pooled alignment with the known
  speaker pattern and with its opposite.
- Hold the position from Start fixed. Use the longest matching final Collection
  up to width six attested by eight other speakers. Width zero retains the
  position alone. Both sides fall back to the pooled occupant if either has
  fewer than four other speakers. Remove the prompt speaker's evidence
  throughout, except for the explicit personal comparison. Include a check
  requiring both groups to prefer their own choice over the rival in both 2018
  and 2019–20. Repeat the first-position comparisons with all six training years
  and within each chamber.
- Show a new-opening check requiring the first eight positions, or the entire
  shorter prompt, to be absent from all training starts. Compare equal-weight
  groups with both patterns for each speaker, section and chamber plus exact
  prompt. Permute the two pattern assignments within these groups in
  expectation, preserving all counts.
- With the pattern withheld, let the first six positions vote for the side with
  higher observed share at each position, requiring 20 observations across both
  sides for that Mass there. Abstain on ties. Check against the reversed six
  Masses. The main reciprocal comparison uses the guess to choose the next Mass
  after **12** positions, keeping the last six disjoint from the first six. Also
  use the six early origins directly in the writing rows and repeat at 24
  positions.
- Select up to three exact openings per width 3 and 5. Require eight distinct
  speakers per side in each training period. Require the same two different most
  frequent followers and a positive gain over pooling in both periods. Rank by
  the smaller of the two gains in numbers of training hits. Apply the 2018–20
  opening choices also to the first interior occurrence per Collection per turn.
  Separately try the inferred position where the first six Masses precede the
  interior occurrence.

## A relationship between two speakers

Use every uninterrupted switch between identified speakers. Choose the second
Mass of a turn whose second most frequent first Mass occurs most often. Take the
two leading first Masses there. Keep second Masses with the same two leading
choices, at least 1,000 times each. These give `my` and `the` before `hon`,
`right` and `noble`.

1. Each speaker pair with one of those starts contributes one relationship. Pool
   both orders, keep the more frequent first Mass and abstain on ties. Count
   training triangles by aligning two speakers with the same third person. Each
   configuration needs at least 100 examples and a three-to-one preference for a
   word to vote. Give every shared third person one vote.
2. Select complete prompts of one through six Masses where the same two
   alternatives are the two most common followers, each at least 100 times and
   together at least 80% of observations. This gives 25 prompts in training.
   Keep every eligible held turn, including all followers outside the two. Use
   the most frequent follower without a decisive vote.
3. The primary comparison is the next Mass with and without the third person for
   speaker pairs **never adjacent at a training switch in either order**. Also
   score exact spans of two, four and six Masses with no End inside. Advance in
   the rows witnessing the whole opening so far. These are attested wordings
   being applied to a new speaker pair.
4. Compare conditioning on the current speaker, previous speaker, directed pair
   and recent speaker pattern. Check directional evidence, the opposite choice,
   and anchors after any of the first six positions. Measure the effect of
   assigning one speaker's relationship words to different common people,
   preserving all counts exactly. Include the subset where the final choice can
   change. Within a prompt also compare shuffled assignments by speaker,
   previous speaker and section.
5. When a new pair has no decisive vote, try inferring a missing relationship
   using the same table once. Require four distinct participants and neither
   shorter route through usable initial relationships. Report this separately
   for cases with no shared third person and where the outer permutation can
   change the answer. Reverse the two endpoints as a check. Also exclude either
   shorter route through any training switch, even without a usable opening.
6. Development showed losses where no anchor actually followed the unknown word.
   That split uses hidden information and is a diagnostic only. For a
   prospective check, expect the anchor if it followed in a majority of training
   turns matching the prompt and speaker pattern. With fewer than 20 such turns,
   use the prompt alone. Use pooled writing where no anchor is expected. Also
   report the retrospective subset where the complete opening plus up to six
   following positions never occurred at an earlier training switch.

For an illustration, show the first changed next-position win and loss for the
most frequent training prompt, separately for the direct and recursive decisions
on previously unseen speaker pairs.

All comparisons are descriptive. Report paired changes and sensitivity to
deleting a speaker or a debate for the main writing comparisons. Overlapping
turns and recurring participants make independent-trial errors inappropriate.

## Masked reading

Use two passes of independent agent judgments, four fresh readers per pass per
task. Different readers see the alternatives for a case within each pass.
[The assignment program](read.py) fixes the sample and shuffled packet order by
SHA-256. Preserve ambiguous cases, disagreements and all prompts. Report both
passes separately and their agreement.

**Turn function.** Choose 96 speakers by hash with both patterns in the same
chamber. Select their nearest pair by date, resolving ties by hash. Remove final
question marks, exclamation marks and periods. Convert remaining question and
exclamation marks to periods. Keep the first and last 90 positions for long
turns. Give each reader a numbered packet of separate turns without speaker IDs,
neighboring turns, dates, patterns or forecasts.

Judge the main visible function of each item. Use one letter.

- A asks another participant for information, an explanation, a commitment or a
  specific action.
- R answers, acknowledges, corrects or develops a point clearly made by another
  participant.
- P manages proceedings, requests the floor or handles session logistics.
- D makes a statement, argument or report without clear evidence for a preceding
  category. Include purely rhetorical questions here.
- U is too incomplete or ambiguous to classify.

Prefer P for primarily procedural business. Prefer A for a substantive request
with a long setup. Use R only with visible evidence of a response.

**Continuation.** Take 48 distinct prompts at each of 5 and 12 positions, by
hash among turns where pooled and pattern-based writing differ somewhere. Keep
different turns across the two cuts. Include both outputs and the authentic
continuation as a check, all with case folded. This is a conditional comparison
on disagreements.

Judge whether the continuation after the vertical bar reads naturally with the
visible opening in parliamentary English. Use Y if the syntax and local sense
fit, N for a visible break in grammar or sense, U for a genuinely uncertain
case. The excerpt may stop mid-sentence. Only `<End>` signals an actual stop.
Allow ordinary parliamentary conventions and tokenization spaces. Judge fluency
and local meaning without checking facts or guessing the original.
