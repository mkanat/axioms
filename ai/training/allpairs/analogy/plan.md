# Plan before scoring

This extends [the age experiment](../../scale_meaning/age.md). Its family
choices, full-data rankings and immediate left-origin success rates on PG-19 and
WikiText are already public here. No new blind test set. Use only the casefolded
training indexes. No changes to questions or tuning on outcomes.

- For each of eight folds omit one line of age.txt and its plural counterpart
  completely from demonstrations, leaving 28 directed pairs. For every immediate
  neighbor on either side and separately every simultaneous left and right
  frame, count demonstrations where the second endpoint has a strictly greater
  proportion of uses with that origin. Keep all leaders, vote by majority of
  signed decisions on the four held-out pairs. A missing endpoint gives a tie.
  Compare rarity alone. Record ambiguity from just one example.
- Repeat single-origin induction on uses from paragraphs containing only one
  distinct spelling among the 62, removing direct co-use among prompts from that
  evidence. Also reverse all demonstrations, and flip whole lines together with
  their plurals in all 256 possible ways as a control. Compare the maximum
  strict agreement on the full bank to that control distribution. Check the
  previous left-origin counts. Transfer PG-19 leaders unchanged to WikiText as
  well as independently discovering leaders there.
- Test pairing separately. Compare the sum for the two supplied links to the sum
  if their second slots trade places in each of 16 lines. Use the raw signed
  proportion difference, its sign, direct co-use (within eight positions divided
  by the geometric mean of frequencies), and shared immediate joint frames
  (Jaccard over types from the isolated paragraphs). Also count the two
  individual preferences per line. Check by construction whether the raw
  differences can even identify a pairing.
- Open retrieval starts with every observed Mass except the base. Order by the
  co-use measure, then try requiring a strictly positive transferred
  single-origin vote, or rarity instead. Ineligible or zero co-use counts as
  missing. Count top 1, 10 and 100 using worst tied rank, sizes of positive
  candidate pools and paired gains and losses. Inspect leading alternatives.
  Include punctuation, other spellings and demonstration words. This is
  retrieval of one specified spelling. Other alternatives go ungraded.
- Use synthetic checks for boundaries, direction, fold separation, simultaneous
  frames, swaps and ties. These families are few, deliberately chosen and
  related. Raw corpus counts can include repeats, different senses and different
  opportunity for rare forms. A transferred direction need not be the relation a
  reader intended.

Additional check specified while the first run was underway, before reading
scores. Count the equally sized pool obtained by retaining the rarest Masses
(tie by index) and estimate chance top-ten hits if instead selecting a uniform
subset of that size, preserving co-use order. Compare the latter both
unconditionally and when the designated answer is always included if eligible.

Exploratory after reading initial scores. Repeat induction with all
demonstration partners exchanged within each line, keeping the test pairs
intact, to check how much the discovered direction depends on the intended
pairings. Recompute the co-use ranks using squared scores compared by exact
fractions to audit ties. Also count leaders after the first two and first three
singular examples.
