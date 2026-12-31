# Can more distant positions resolve a local ambiguity?

Use the [same six-edition material](../../../../../corpus/editions/README.md)
and BSB to ASV training as in the [earlier experiments](../README.md). We
already know the original repeat outcomes, including the 288 authored prompts
used here as a pilot. The [paper](../../../../../../symbols.md) points out that
a position relative to a single origin need not resolve the distinction between
two possible uses. Test the limits of using several origins.

## Controlled contrasts

Six fresh agents each write [12 pairs](prompts.md) of instructions. Across the
two members of a pair hold the immediately preceding word, the second "you" and
the immediately following word **identical**. In one request the word is a
subject. In the other the author intends the objective form. Include 24 pairs
with "before", 24 with "after" and 24 where the preceding word itself serves two
purposes. Follow the previous rules on lengths, including at least ten
intervening whole words and six following the second "you".

Each member of a pair has two openings. One supplies "Thou", the other "Ye".
That makes four requests per contrast, and we repeat them with either three
target positions supplied (Early) or all positions up to the second "you"
(Near). The proposed writer considers each request independently. It gets the
initial source positions and the visible opening. It has no indication of the
intended role or the matched contrast.

Set the procedures before examining the new sentences. Check separately that two
fresh masked AI readers recognize the intended role in **each** source using
this [rubric](reading.md) and just the modern sentence. Give them different
members of each contrast in separate sessions. Include all contrasts regardless
of judgment. Also report the subset with all four judgments in agreement with
the assigned roles.

## What remains in the matrix?

Use the previous [first draft](../../plan.md),
[reciprocal forms and spelling decisions](../plan.md). Only the choice
**between** the earlier form and its discovered partner changes. In training
observe the same aligned Collection starts. For each candidate form, keep the
rows where X and this form begin paired intervals.

- Keep Base and Memory from the repeat study and Same, Other and Letters from
  the next study. Check the pilot against the sealed versions. With the whole
  preceding text supplied, Letters must give identical pronouns on the two
  matched sources with the same prior form. Its choice depends only on that
  earlier alignment and the two immediate neighbors.
- **Row** now compares six previous positions in the target and six following
  positions in the source. Find the largest number of identical signed positions
  occurring simultaneously with a unique leading form observed at least twice.
  Try smaller positive numbers if needed, then use the earlier spelling if
  undecided.
- **Column** instead counts how many of the requested positions were
  individually observed at least twice, irrespective of whether they occurred
  together. Require a unique leader with at least two such cells.
- **Outside** applies Row to the ten more distant positions only, omitting both
  immediate neighbors. **Left** and **Right** use the five distant positions on
  one side. **Reverse** reverses distance order within each side, preserving
  signs. **Reflect** interchanges sides, preserving distances. **First** and
  **Last** compare initial or final letters in the same ten positions in place
  of full Masses.

### Reuse the discovered Mobility

The recurrence step in BSB to ASV discovered two reciprocal pairs for "you".
Which way should they line up? For each form collect the set of signed
neighboring Masses individually observed at least twice at the two immediate
positions. Try both possible alignments of two pairs. In each, add up the sizes
of the intersections of the two sets of corresponding forms. The aligned
ordering that groups "thou" with "ye" and "thee" with "you" gives 202 shared
cells against 39 for the opposite ordering. That choice is made in the training
table. The writer receives no role labels.

**Joined** then pools the actual rows for the forms occupying corresponding
positions. Use Outside with this alignment. The positions that suggested the
alignment itself stay out of these votes. Reusing the same columns across both
numbers makes decisions for the two numbers strongly dependent. **Mismatch**
aligns the pair the other way around. Also repeat Joined with Row, Left, Right,
Reverse and Reflect as defined above. For each question, still write using the
specific pair compatible with the prior form in that question.

## What to compare

The main comparison for Near is the count of contrasts where **all four
pronouns** are right, against the count where both numbers switch roles exactly
the wrong way. Include the number of contrasts where each number gave different
answers to the two matched requests. Compare Joined with Outside and with its
two order controls, and show Left and Right separately. Because number can be
determined by the supplied prior and the responses can be coupled by shared
evidence, four correct choices need not amount to four independent successes. In
particular a rule guessing one of two roles for each whole situation and
applying it consistently to both numbers has one chance in four of getting both
roles right and the same chance of reversing both.

Check also all four two-position, six-position and entire endings, including the
cases with exact pronouns but a wrong following verb. Separate the three
families of contrasts and count Early together and on cases where all four draft
beginnings already disagree with the references. Record each role alone in
addition to all four jointly. The repeated templates and shared authors make
these descriptive challenges.

On the earlier 288 pilot instructions the two-number pronoun totals out of 144
for subjects and 144 for objects were 125 and 116 for Letters, 86 and 86 for
Row, 58 and 57 for Outside, 92 and 77 for Joined, 88 and 89 for Joined Left and
104 and 111 for Joined Row. This pilot had no requirement to match both
immediate neighbors between subjects and objects.
