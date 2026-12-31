# Controlled rewrites, before scoring test

Prior [utterance studies](../../utterances/) used these Tatoeba splits. We used
training and development for this design. The source is given by an examiner
with access to the target. The writer only sees the selected training words and
replacement first word. This measures conditional reconstruction with a strong
hint.

- Take one simple 7–10 word target per component. For each of 0, 1, 2 and 3
  other differences, select one simple training row matching length and
  punctuation with a different first word. Rank by total winning votes for
  actual changes under the first substitution, requiring positive support. Then
  take the earliest row. Do not reveal the number or location of differences.
- Primary comparisons are all cases with two or three hidden changes, reported
  separately. Keep zero and one as checks. Also break out target endings (all
  words after the first, excluding the mark) absent anywhere in training.
- Use the earlier forward two-slot majority observations. Enumerate all paths
  including copies and score exact reach separately from first choices. Limit to
  one hidden edit, use only the first origin, use all earlier substitutions, or
  veto conflicting decisions. Compare the recursive set and choice to giving the
  same edited sites and proposal counts to direct-then-common replacements.
  Count minimum depth three. Compare earliest and latest priority.
- Add simultaneous origins from three-slot training alignments with the same
  group limit and majority rule. Require a direct mapping between first and
  second changes. Compare with pooling these identical observations over the
  second change and with replacing changed outputs at the same sites using the
  pooled common change. On development, the joint choice recovered 1,088 of
  20,076 two-edit cases against 797 direct and 1,072 pooled.
- Report paired wins and losses, proposal counts and concentration by test owner
  and opening exchange. As a scoring diagnostic correct the first recursive
  error once, including when it was a missed edit. Count subsequent repairs and
  damage separately. No feedback to the main choices. No claim about grammar,
  intention, or independent trials.
