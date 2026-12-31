# Decisions before reading the held-out English comparisons

The question is whether shared positions of _other_ English utterances help
explain a link when every literal word match with the prompt has the same
positions in both alternatives. Use the training text alone for the evidence,
without the link graph, metadata, a dictionary or linguistic labels. The study
uses the [component split and reference links](../corpus/tatoeba.md).

## Primary comparisons

- Use the independent test split, seed 0, after design on development. Draw
  within each panel without reusing any component. Never add the panels, since
  the same component can be eligible for several. Count first choices with equal
  credit among ties.
- Compare `pieces`, an ordered alignment that can recursively divide changed
  Collections, with `both`, which aligns only individual changed words using the
  same two-sided positions. Keep `interval`, aligning only entire changed spans,
  as the other endpoint. Examine cases where at least one side changed multiple
  words separately. All three rules agree when one word changes to one word.
- Report the direct English links and the other pairs sharing a translation in
  at least two languages separately. The two `clean` panels are the main tests
  of meaning beyond obvious spelling cues. Exclude apostrophes from changed
  words and any matching first or last two letters between changed prompt and
  answer words, for both candidates. One side often expands a contraction in the
  unfiltered direct links.
- Compare against ordered letter matches, frequency, unordered row overlap,
  independent left and right positions, reversing the order of the proposed
  pieces, and retaining separate left and right sets while ignoring whether they
  were observed together. Keep spelling containment followed by the pieces
  comparison as a secondary combined procedure.
- If recovering the links is useful, ask separately how often the link preserves
  the assertion. Use two independent blinded readings of the fixed sample in
  [readers.py](readers.py). Both readers must pick the linked utterance alone
  for the strictest comparison. Keep ambiguous and opposite judgments in the
  accounting.

## Sensitivity checks

1. Check the same rule in the two-link reassignment, with ten choices and on the
   contributor-matched controls in [questions.py](questions.py). The contributor
   is the listed owner. Alternative answers also match length, punctuation and
   internal repeat positions after case folding. An early ten-way development
   sampler excluded shared changed words between the target and distractors
   while allowing them between distractors. This leaked the target. The final
   ten-way rule permits overlap among all answers and holds their matches to the
   prompt fixed.
2. Audit ID proximity, frequency bands, repeated substitutions, contribution by
   one prolific owner, no shared words and different owners. Repeat with seeds 1
   through 4 on the same split. These measure sensitivity to construction,
   without adding independent samples.
3. Repeat seed 0 after removing rows close to any of the selected utterances. A
   match outside a single gap of one or two tokens on each side suffices for
   removal.
4. Derive provisional partners from two shared narrow frames and mutual
   preference on a hash half of the training rows. In the other half compare new
   positions alone, pooled with literal positions, and used to break ties.
   Compare with a frequency-banded permutation of the same partners. Exchange
   the halves. This second pass uses changed words, so the relevant reference is
   the word comparison on the same half.

On development the binary clean panels gave 49/53 direct and 225.5/283 indirect
for the procedure that can divide spans, against 45 and 212.5 for individual
words. The direct comparisons were highly concentrated in a single contributor's
rows. Reversing the order of pieces mattered little on those panels. The extra
positions sometimes helped in isolation and showed no consistent advantage when
pooled.

The pre-test source digests are in [freeze.sha256](freeze.sha256). This is a
record of a development decision, without an external time stamp.
