# Reading back from the body and writing forward again

This is a follow-up to the [primary experiment](plan.md). We had already seen
the primary test results, including counts of known and unknown preceding lines.
We ran the following comparison first on development. On development the body
helped recover the missing short paragraph and sometimes helped with the _next_
paragraph. The best of the rules tried retained the old decision as a competing
observation. These are [the working files and tables](extra.sha256) before using
the new rules on the same test split. Treat these results as exploratory.

## What the writer receives

Conceal a whole short paragraph H. Keep all the original inputs from just before
H, including the previous short line X or Start. Now also give the writer **the
first six tokens of the long paragraph following H**. Call this opening B. We
ask for both H and the next short paragraph J after B. Inferring H is a task
with text on both sides. Writing J is a continuation task. No part of J is
supplied. Give an answer after every B, even the last one. Score H on every
pair. Score J on every observed continuation after a pair. End remains a
separate question in the primary experiment.

## Which positions count

Keep the earlier vocabulary of short paragraphs, the earlier two-word lead
Collections and the earlier minimum support of 16. A cue in B is any of these
two-word Collections found there. For each such cue, observe what H and J
occupied these places in training. Compare the cue in B alone, the cue together
with X and the cue together with a lead Collection. Use all occurrences for B
alone and B with a lead cue. For B with X use the first occurrence of X on each
page or pool later places when X is unknown. Keep only one observation per pair
of each matching cue. A spelling outside the inventory still counts in the
denominator.

Count the highest share in each column, first for H among all pairs and then for
J among those with another pair. The old comparison for H uses X and the lead.
The old direct comparison for J just uses the lead at later places. To make a
continuation through H, use a proposed H with the original lead as in the
primary experiment.

- The first rule takes the highest share in the paired columns involving B. Fall
  back to B alone, then the old answer to this question.
- The second rule lets the old column compete directly with paired columns. This
  was added after seeing the first rule lose some later cases on development.
  Require 16 eligible observations for this competition. When none qualify, use
  the old answer.
- For each rule rotate B between positions with the same earlier X and depth,
  cyclically in digest order. Keep the original lead and include fixed points.
  Check situations where none of the six tokens occurs in H, ignoring case. Also
  check nonrepetition of the lead and long paragraphs as in the primary
  experiment.

For future J compare direct answers with those through H and the same procedures
without B. Count exact spellings for H, J and both together. Record the
directions of paired changes by page. The two rules are distinct comparisons,
with the second the stronger development result.

## What actual spellings add

Also compare handing back the actual H. The main writer treats support below 32
pages as unknown. In those cases try aligning H with a familiar heading by the
same first or last word, taking the highest share among headings that share the
word. As a separate control use every available exact spelling in training, even
one witness, and count the most common recognizable successor of its first
appearance per page. Keep the ordinary visible-heading writer when no successor
is available. The allowed answers for J stay the same. Report the full totals as
well as those conditional on a known, rare or absent H.
