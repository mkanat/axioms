# Can an occupied position supply a new description?

The parent [study](../README.md) improved stability but got all four answers for
just two of its 120 subjects. For this follow-up, both that test and the
[earlier names](../../names/questions.tsv) are development. We have four
separately sourced groups of 25 new subjects. We specified wording, time periods
and types of works or places. Other agents chose the subjects and checked the
references independently of the corpus. Save the code and decisions for both
sources before opening their reference files.

## Primary comparison

Use [Structured](../../corpus/README.md) for the primary comparison. Measure
subjects with all four completions right out of 100. Compare **described**
against **direct**, a matched procedure without the new description. Compare
them both with **prior**, the previous joint rule. Also report individual exact
hits, both phrasings, switches and counts by group. Use the earlier snapshot
only to check sensitivity to different text.

Our specific prediction is that positions immediately following `was shot by`
will often supply `cinematographer` and improve the count on the 25 starts
asking for that credit using this particular phrasing. It occurred on
development. Two of the four groups repeat previous wording with new subjects.
The other two introduce different wording and ask about other credits. We do not
know how the change will affect them.

## Process

Both main comparisons keep the same subject selection and the same individual
questions as the earlier method. Consider its candidates plus short headings
named in more of the same article. Also search headings in the reverse direction
by finding mentions of the subject in other introductions. Require these
additional headings to have a relevant description among their first 20
positions.

The new word comes from names appearing just after the ending of the prompt.
Exclude the subject and all possible answer titles from the set of observed
names before choosing a word. Count distinct headings using each possible
description within 20 positions of Start. Choose the spelling maximizing the
square of that count divided by all occurrences, subject to the threshold and
ties in [the program](align.py). If it already matches a prompt origin, keep the
original origins unchanged.

Apply [the same position rule](decide.py) to those origins. Give priority to the
least common original cue and the new word. Reward a cue that precedes a
candidate in the subject article and one that appears early in the candidate
article. Keep the other evidence from the earlier test and include direct and
reverse mentions over a longer interval. Use the learned word both to allow new
names and to decide among them.

We explored dozens of variations in combining positions and controlling which
side and how much evidence counts, plus several choices of repeated descriptors
and acknowledgement of the new heading. We chose a rule giving 16 complete
subjects out of the previous 120 versus 11 for the direct control. It got 197 of
480 individual answers, and 169 of the 320 earlier names. Some choices produced
about 200 correct on the previous test. We preferred retaining the four-answer
successes while keeping the higher hit count on the earlier names.

## Checks

Use the additional word only to find candidates, or only to compare them.
Consider the most repeated word with no division by occurrences and the word
learned from positions on the opposite side. Reverse the directional test in the
subject article. Check earlier inventories, omit parts of the position evidence
and try extra credit for an opening description together with a reverse mention.
These are secondary comparisons.
