# Reading sheet for the invented passages

The question and panel were fixed in the [recurrence plan](plan.md). The source
and supplied beginning are printed once per distinct question. All text is
tokenized, case-folded and fictional. Candidate order and question order differ
between two independent readers. Hide origins and authorship. Ignore spaces
around punctuation. `cut` indicates an ending interrupted by the study or by the
writer's inability to continue. `end` is a deliberate paragraph ending.

Record four independent yes/no judgments as four digits per candidate.

1. Does the reply fit the beginning and continue intelligibly? Ignore an
   interruption at the last word for `cut`. Consider unfinished grammar when the
   writer claims `end`.
2. Are the substantive claims supported by the ordinary source? Mark unsupported
   new details and contradictions as failures. Allow faithful paraphrases. If a
   clean stop closes a complete statement without adding new claims it can still
   pass this question.
3. Does the reply add any supported detail beyond the supplied beginning? The
   reply can have a correct detail even when another claim is wrong.
4. Does the reply needlessly repeat content? A recurring name or phrase used for
   a new point is legitimate. Count loops and needless restatements as
   repetition.

Readers should answer without consultation, lookup, seeing other sheets or
accessing writer code. Store one opaque candidate ID and four binary digits per
line. An empty interrupted reply receives four zeros directly. Retain duplicate
outputs under every rule that wrote them. Count a useful reply when the first
three answers are yes and the fourth is no, reporting both readers independently
and their agreement. Report also the four questions one at a time. These
outcomes are exploratory. The readers are language model agents, the two
versions of a given article are related trials, and agreement with a fictional
account leaves external facts unchecked.
