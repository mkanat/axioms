# Decisions carried to the held-out articles

The [transport plan](plan.md), [placement checks](followup.md) and
[additional offset comparison](offsets.md) remain as specified. We keep the
100,000 threshold and the original longer-or-return rule even though the
1,000,000 comparison gained more sixes on development. Both rules use **all**
training paragraphs. We keep the distinction between first and later paragraphs
for reporting. Neither rule receives that distinction as input.

The [editorial audit](reference/placement.md) applies to the same successful
events as the placement score. Only the initial replay of discarded displays
required a [correction](reference/reproduce.md#the-publication-step). The check
stopped when the parser output included a namespace removed in the published
files. The corrected replay verified every published span on the selected
paragraphs. No original decision changed.

We also keep the [within-article comparison](reference/roles.md) unchanged. The
plain-text writer uses the sets of alternative origins only for tied literal
runs. Neither the weak improvement nor the stronger direct controls on
development changes this choice. The linked task tests destination agreement
separately, including a view with both sides visible. This task uses its own
questions, training columns and score.

The [End supplement](endings/plan.md) was prompted by the original development
results. Its primary intervention accepts an opening vote when the two proposed
End positions agree or a return is proposed. We include the asymmetric
comparisons and direct copying checks as specified, including their
disadvantages. Agreement through an earlier End rewards a correct one-position
stop just as much as an exact six. Show premature stops on six-real-token
references as well as the exact-match results.

[The development manifest](freeze.sha256) records the code, plans and
development results that existed before the joint test release. Check it from
the repository root with `sha256sum -c ai/training/prose/opening/freeze.sha256`.
The [separate study of ties](interior/) has its own decisions and manifest.
