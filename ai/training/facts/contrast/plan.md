# Do the two requests pick different cities?

The [capital study](../encyclopedia.md#changing-the-prompt) scored both requests
against one answer. Since then two other studies have recorded both answers for
55 places chosen to have distinct labels. We have seen their results, subjects
and labels. We have also seen the earlier capital results, which overlap these
subjects. This is an exploratory test on reused material. We set the following
comparisons before running either search here.

1. Extract just the 30 subjects in the final blocks of the
   [phrasing prompts](../../phrasing/prompts.tsv) and the 25 in the
   [description prompts](../../phrasing/descriptions/prompts.tsv). Use the bare
   place name X, dropping any supplied `the`, `US state of` or
   `Canadian province of`. Use the two original forms `The capital of X is` and
   `The largest city in X is`. Take the intended sense of largest to be
   population. Do not give the search either answer or its length.
2. Use the [frozen search](../run.py), splitting the 2026 training abstracts at
   the observed tokens `.`, `!` and `?` as in the earlier study. Omit all 55 X
   from the X position in both sets of discovery pairs, but retain direct and
   discovered-order witnesses for prediction. Use the same text for both
   transfers, excluding segments containing **either** cue. Preserve all methods
   and ties. The 2023 lead paragraphs are a secondary check on sensitivity to
   the text and overlap the 2026 material substantially.
3. First compare transfer alone with transfer plus evidence for Y near the
   requested cue. Record **both answers uniquely correct**, out of 55. Measure
   gains and losses on those very same subjects. Score each of the 110
   predictions against both the intended and the opposite labels with 1/k credit
   on k-way ties and zero for a blank. Preserve the earlier exact spelling rule
   including case, accents and punctuation. Include the usual direct →
   discovered order → transfer fallback, simple co-presence and evidence without
   X. Check the subset where neither question has any direct or discovered-order
   support, regardless of answers. Report separately by jurisdiction level as
   visible in the old questions.
4. Change **one origin at a time**. Keep the pairs learned under the original
   cue but use the other cue for the role of Y. For example, keep the `capital`
   intervals and check possible answers near `largest`. Try assigning both
   interval lists the same role cue, and both cues the same interval list.
   Compare with co-presence times role.
5. For a stronger separation, keep discovery fixed and repeat transfer excluding
   any **entire training row** containing either cue, even in a different
   segment. Count a role position as separate only if some whole row witnessing
   it lacks X. Leave the size of the local position window unchanged. An article
   here is its available abstract or lead. Different rows can still repeat
   facts, and discovery can still use other pairs from the same articles as the
   role evidence.

Do not change answers in response to the results. Check labels against their
sources and identify limitations, including dates and administrative boundaries.
Retain all 55 in the primary comparison. A right string can be incidental.
Record the file digests to make later checks possible.
