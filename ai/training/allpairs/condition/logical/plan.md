# Rescoring the original Brown completions

We know the [exact-match results](../README.md). This is a retrospective test
with a new criterion, using the predictions and all 4,908 two-sided Brown test
questions from that comparison. Fix this protocol before reading any grades. No
retraining or choice of alternatives after scoring.

**Primary question.** Keeping the same adjacent fallback, does full recursion
gain more logical completions than it loses against one level? Count a gain or
loss only when one sentence passes and the other fails. A positive net is a win
on the observed panel. Report document variation and uncertainty separately.
Also compare adjacent voting, two levels, and the earlier secondary rule that
allows recursion only to revise an existing one-level answer. Separate new
decisions from revisions. This compares procedures for selecting a word, and
does not decide whether a representation retains useful information.

**Judging.** Accept the original case-folded word automatically. For every other
completion get two separate Sol 6.2 high readings using [one rubric](rubric.md).
Restore the surrounding prepared text, mark the tested token and ignore
accidental casing and punctuation spacing. Reuse decisions for an identical
marked sentence. Randomize the order independently in each panel. Keep
alternative answers to one question out of the same reader's packet. Include 245
hidden exact examples for calibration, leaving their automatic passes unchanged.
Expose neither methods nor source answers.

Y passes. G and M fail. When the binary readings disagree or either is U, have
the lead model read the line, blinded to previous votes, method and answer. That
decision settles the case. If the lead cannot judge, count as no demonstrated
success in the primary total and show the sensitivity. Keep a separate count of
grammar and meaning judgments by original reader. Report both panels separately
plus the final comparison and the effect of disputed cases. These are model
judgments, not independent human validation.

Treat the 52 documents as clusters for paired comparisons. Report document signs
and a descriptive 95% interval by resampling documents with replacement and
recomputing the paired rate. Use 10,000 draws, seed 20261231. Preserve the
forecast and ballot digests. Keep sentence text outside Git.
