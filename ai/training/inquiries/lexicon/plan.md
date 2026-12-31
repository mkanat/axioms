# When different words occupy corresponding positions

[Similarity from Symbols](../../../symbols.md#a-recursive-process-for-learning)
proposes using Mass to discover Mobility, Mobility to propose relations of
Meaning, and these in turn to discover further alignments. What would count as
evidence that the second step is useful?

Consider these invented rows in which we compare the two surrounding Masses.

| Question                 | Passage                  |
| ------------------------ | ------------------------ |
| Who founded the club?    | Lee started the club.    |
| Who founded this school? | Adi started this school. |
| Who founded new teams?   | Bex started fresh teams. |

An immediate right neighbor agrees in the first two rows for `founded` and
`started`. The third row presents a choice. `new` and `fresh` have a common
neighbor to their right already. Accepting `founded` as a partner of `started`
adds evidence to their left. If these two pairs recur in different situations,
we can test whether the new placements survive. Deciding that `new` and `fresh`
meant the same thing in that last row is a separate question.

## What enters an observation

Use [this study's training prompts](../schema.md) only. They are drawn from
examples where an answer was supplied. Discard that extra row for discovering
correspondences. Keep every question and its own paragraph together. No answer
offset, question order, question type label, dictionary or other corpus enters
discovery. Case-fold each token separately. All tokens contribute to distance,
including punctuation. Count at most once per _distinct folded paragraph_, even
when different questions or multiple occurrences make the same suggestion.

Within each pair of rows, consider alphabetic Mass x in the question but absent
from the paragraph, and alphabetic Mass y in the paragraph but absent from the
question. We can propose x → y when, for some common alphanumeric origin, x and
y occupy the same signed neighboring position. Ask this separately at −1 and +1,
accepting either. This uses the paper's
[comparison of columns](../../../symbols.md#1-similarity-by-column). The
restriction to different spellings and to the nearest two positions makes this a
deliberately narrow implementation.

- A counts paragraphs offering x in at least one question and omitting x in the
  paragraph. B counts paragraphs offering y and omitting y in at least one
  question. A and B are per spelling, without requiring any alignment.
- N counts paragraphs supporting x → y at aligned positions. Require at least
  **two**. Compare N divided by A+B−N, an experimental way of giving less credit
  for fractionally few of many opportunities. It is a count comparison, with no
  estimate of how probable an interpretation is.
- Elect a pair only when **each** spelling uniquely prefers this other spelling.
  Compare the ratios exactly and leave ties undecided. This rule can reject
  plausible alternatives. Count the unresolved opportunities too.

## Elect again

Divide distinct folded training paragraphs into three groups with a fixed digest
of the whole paragraph. For each group learn an initial election from the other
two. Reopen every comparison in the group. At the origin allow either a literal
match or one of those elected pairs. Require the question and passage words at a
new origin to differ from the respective words being proposed. This excludes
treating the same neighboring pair as evidence of itself. Record new support
without counting any paragraph twice. Apply exactly the same election to the
pooled observations. Recounting may remove earlier links. Keep the first and
second inventories apart.

For a third pass in group A, construct its new origins from groups B and C.
Reopen B with the first election from C alone, and C with the first election
from B alone. Pool those observations and elect. This prevents A from entering
the ancestry of any origin used for A. Repeat for the other groups. The price is
that the innermost election uses less evidence. Compare with the case allowing
direct reuse and with an alternative that merely retains the first round.

The elections operate on **observations of placements**. No column in the
question is assumed to be a disguised missing word. An agreement in region,
genre, common grammar or spelling could explain the observations even when two
words have quite different Meanings.

## Primary writing test

Take the [literal placement writer](../positions/) on supplied passages and
questions. Also admit, as additional observed correspondences, every proposed x
→ y actually present with the same absence restrictions as in training. Give the
writer no other hint about whether an answer exists or where to look. Retain the
original occurrences and spellings of the answer. The proposed partner aligns
rows. It need not be in the answer. This asks whether these exchanges help
construct an answer from the supplied words.

Compare the **second election** to literal only, and separately to the first
election. Main outcome is exact complete answer on answerable questions. Count
both directions of change, answers wrong either way, abstentions, unsupported
requests and the effect of requiring the first position instead of the full
Collection through End. Retain all requests in their respective totals, even
when the method makes no change. Look separately at the affected requests.
Report sensitivity to articles, repeated words, name-like Masses and positions
of digits. Never interpret the outcomes on development as a sealed comparison.

## Checks and other questions

1. Erase the position requirement, reverse one row's sign, displace a proposed
   origin, and use matched alternatives in training. Re-run with more or fewer
   required observations. Give all spellings and attempts, including rare new
   ones, the same chance to be tested.
2. When a question contains x with a trained partner, ask how often y actually
   occurs in the paragraph. Check the _same question words_ with competing
   partners. Count proposals that are already in the question separately. Do not
   award credit simply because an unrelated word occurs frequently.
3. Exchange the learned partners while holding their number and marginal
   occurrence counts as close as possible. Compare the same active opportunities
   by shifting which position of the paragraph is given to the writer. Compare
   with leaving the partner in place and shifting the question instead. Mark
   collisions and cases that cannot change.
4. Separate letters in common from other links, spelling variants, opposed
   meanings, topical associations and interchangeable wording. Seek blind
   readings of matched alternatives with explicit ambiguity and disagreement. No
   readings are available to the writer. Check examples where agreement helps
   and where it does harm.

These comparisons estimate the value of the added observations for this writer
and this kind of English. Even unanimous agreements between several readers on
what sounds natural do not establish the truth of an answer. This plan precedes
examining any of our own English inventories or answer ledgers. The shared
cohort holds its reserve and final material separately.
