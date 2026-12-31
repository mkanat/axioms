# Reading the count tables

All counts are integers. A blank answer gets no card. All writers remain in the
question count even if they abstain. A published answer and a replacement
control appear only where available. A full endorsement means one reader gave 1
for form, 2 for subject and 2 for evidence under the [rubric](rubric.md). A
completed answer has nonempty text and an explicit End. The publisher and the
replacement control supply complete answers.

## One paragraph

- `pools.tsv` gives the eligible pages before removing those represented in
  earlier panels, the available pool after that exclusion and actual enrollment
  without reusing a known subject or paragraph, even within a panel.
- `methods.tsv` counts articles for each panel and method. `pages` is the
  denominator. `complete`, `pass`, `limit` and `empty_end` partition that count.
  `shown` includes every nonempty answer, even if cut off.
- `strict` requires completion and full endorsement by **both** readers.
  `one_yes` requires completion and full endorsement by exactly one. Their sum
  is the more permissive count. `exact` requires completion and equality with
  the case-folded publisher text. `exact_strict` requires both exact and strict.
  A missing publisher text offers no chance to match.
- `form`, `subject` and `evidence` require both readers to give full marks on
  that particular field of the displayed answer. `weak` and `other` indicate at
  least one subject score of 1 or 0, respectively. `unsupported` and `conflict`
  similarly record at least one evidence score of 1 or 0. `both_conflict`
  requires two explicit conflicts. The flags can overlap.
- `pairs.tsv` compares methods by strict endorsement on the **same pages**.
  `left_only` and `right_only` give the cases where one method succeeded and the
  other failed. `same_text` includes blanks. `left_lenient` and `right_lenient`
  require one or more full endorsements of a complete answer.
- `agreement.tsv` counts distinct nonempty answers per article. Field columns
  require identical ratings, including identical negative ratings. `all`
  requires agreement on all three fields. `both_positive`, `one_positive` and
  `both_negative` partition all displayed answers by full endorsement of the
  text, before checking End. `opposite_evidence` counts one 0 and one 2.

`changes_one` and `changes_several` divide the changed answers by number of
exchanges contributed by the winning source. `changes_unequal` requires at least
one change of width. `changes_supported` requires more than one witness for the
resulting answer, even if the individual changes differ. The reverse check
concerns the writer's literal recovery test. `changes_neither_exact` and
`meaning_neither_exact` exclude a publisher match by either method in that
panel's defining comparison. `ordinary_meaning_both` keeps the cases where both
changed-origin methods finished. `ordinary_selected_novel` is a post-selection
sensitivity check on ordinary pages where the development winner issued an
unseen answer. `_clear` groups exclude repeated first paragraphs and 32-position
matches in training. Each subgroup keeps its original panel membership. Do not
add the overlapping rows.

## Two paragraphs

The [identification panel](identity/plan.md) uses separate counts in
`identity/results/`. Its `pools.tsv` gives pairs enrolled and the number of
matching positions on both sides of the paragraph contrast, including shared
boundaries. `min_span`, `max_span` and `span_sum` are the minimum, maximum and
sum across pairs.

- `directions.tsv` counts the two articles separately. `own` requires completion
  and two full endorsements on the intended paragraph. `own_only` further
  requires no full endorsement on the other paragraph. `own_other_one` and
  `own_other_both` cover the remaining cases in `own`. `own_one` is a completed
  answer with one full endorsement on its own paragraph. `opposite_only` is
  complete with zero full endorsements on its own and two on the other. `blank`
  and `cut` may overlap.
- `pairs.tsv` counts **pairs**. `both_own` requires `own` on both subjects. The
  main count `both_own_only` requires `own_only` twice. `same_text` counts two
  identical completed answers. `both_exact` requires both completed answers to
  match the respective publisher descriptions. `neither_text` requires both
  completed answers to differ from **both** published texts.
  `exact_and_own_only` and `neither_and_own_only` intersect these with the main
  count.
- A lexical success requires a completed description sharing more distinct
  tokens with its own paragraph than with the other. `lexical` applies this once
  per article in `directions.tsv` and in both directions in `pairs.tsv`.
  `readers_only` and `lexical_only` give success by only one of the two criteria
  at pair level. Among completed pairs, `zero_positive`, `one_positive` and
  `lexical` count zero, one and two lexical successes. `both_tied` requires a
  tie in both directions. `tied_neither` also requires `neither_text`. Columns
  ending in `_success` further require `both_own_only`.
- `comparisons.tsv` compares methods on the same pairs by `both_own_only`.
  `frames.tsv` compares **visible** on the left to **absent** on the right on
  the same description frames with different subjects. Here `pairs` counts
  matched frames. `same_labels` and `same_widths` restrict to identical
  publisher labels and identical left and right widths, respectively. `both` in
  the subset column means both restrictions.
- `agreement.tsv` counts unique texts per pair. The two judgments have been
  returned to the same paragraph order. `both_acceptance` requires agreement on
  acceptance independently for each of the two paragraphs. `agree_distinguish`
  counts two readers accepting the same paragraph exclusively, `opposite` two
  readers accepting opposite paragraphs exclusively. `all` requires the same
  ratings on all five fields.

## Both exercises

For each comparison `net` is left-only minus right-only. The two omission
columns give the smallest and largest net after removing all cases seen by one
reader at a time. These are checks on dependence on individual readers.
Denominators can also change. Treat the readings as a description of these
samples with these agents.

`readers.tsv` counts judgments per packet, before checking completion. For
paired readings the order is the one the agent saw. `ratings.tsv` preserves all
anonymous ratings in packet order with a reader number and ticket. It carries no
role, article text or correct answer. The [replay instructions](run.md) explain
how to recover the correspondence from the source data.
