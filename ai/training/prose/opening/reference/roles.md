# Which earlier use of X goes with this one?

The [placement audit](placement.md) asks which labels, if any, document a
predicted return. Here is a different test of the
[paper's proposal](../../../../symbols.md) to use Mobility evidence to infer
Meaning, then to change which origins one aligns when writing.

In advance of this comparison we checked the availability of repeated spellings
and multiple destinations in development. A rougher selection with two distinct
prior labels and **any** subsequent matching label on a later paragraph gave
about 4,000 questions. We have experience from the earlier experiments on
[readings](../../../readings/) and [repetition](../../history/plan.md). The
present inquiry uses a within-article choice and calculates the evidence for
**other possible occupants of the origin**, withholding X from those sets.

## Three uses in one article

Let X be one case-folded alphabetic Mass occurring fewer than 100,000 times in
training. Zero counts qualify. Read paragraphs in order. Use the first X from
each of the first three different paragraphs in which it occurs, calling these
uses A, B and C. Each article and spelling contribute at most one question.
Earlier observations come from the same article. All other training observations
come from [the common corpus](../../files.md).

Ask two questions separately.

- The **plain text** question is asked at C. Which earlier use should we choose
  as the origin for writing positions +1 through +6 after C? Enumerate all X in
  ordinary prose. There is no requirement on whether any occurrence has a link,
  whether X represents more than one thing, how many positions follow C or how
  often X recurs after this cut.
- For an **editorial check**, draw a different set of questions. Count as a use
  the occurrence of X anywhere in a link with one verified page destination.
  Take the first such occurrence in each of the first three paragraphs with
  verified occurrences. Require different destinations at A and B and the
  destination of either one at C. Can we infer which one? The only input to the
  decision is the three addresses and the case-folded text. No display length,
  spelling distinction lost by case-folding, title, destination or section is
  disclosed. This controlled choice supplies the three uses. The answer cannot
  predict whether two arbitrary occurrences share a Meaning. Use this set also
  for a descriptive comparison of writing under different role choices,
  including the prior use chosen by consulting the hidden label as a check.

## Which other Masses have the required positions?

Use [the paper's matrix](../../../../symbols.md#4-combining-the-matrices). Align
each occurrence on X at zero. Take six positions to the left for the writing
question. For the editorial comparison run this view and a separate one with six
on **each** side. In either view give all three occurrences the same permitted
columns, stopping at paragraph boundaries. A cue is an alphabetic neighbor U
other than X with at least one and fewer than 100,000 training occurrences. Keep
its signed position h. Repetitions at different positions give distinct
constraints.

For each possible alternative Z to X, ask whether **−h belongs to M(Z, U)**. Use
alphabetic Z occurring fewer than 100,000 times in training and always exclude
X. In the primary comparison require that the position was observed in at least
three different training articles. Each cue has one vote. Witnesses for
different positions can be on different pages. Retain every Z satisfying the
greatest number of constraints, provided at least one was satisfied. Absence
supplies no evidence. It cannot rule out the placement in English.

Compare the resulting sets for C and A, then for C and B. Prefer the larger
fraction of the union that was supported by both. Give an empty union zero and
report ties. Use this rule unchanged across the two questions. Also look at

- reversing every sign to ask about the same Masses in other positions,
- requiring only one training article,
- withholding the nearest positions, and
- direct comparisons by immediate agreement, contiguous equal Masses adjacent to
  the origin, equal Masses at the same signed positions and overlapping cue
  spellings anywhere. Literal positions include punctuation.

## Checks that can distinguish these accounts

Report editorial agreement, treating an undecided choice as half a correct
answer. Give the actual frequency favoring A and B and the result within each
true class. Also count the effect of taking A on ties so that an unconditional
preference for either use is visible. Report both the whole question set and
subsets where a complete display does not repeat, where immediate agreement
cannot help, and where C has no cue in common with either earlier use.

For writing after C, put every proposed continuation in reading order from its
chosen earlier occurrence. Take up to six positions or the first End, whichever
comes first. Resolve indecision in favor of A. The primary comparison uses the
**longer literal left agreement**, up to six positions, and breaks its ties by
the sets of alternatives. Compare with breaking those same ties in favor of A.
Also compare using B, using the sets alone, signed literal positions, cue
overlap and the all-training [One writer](../../literal/plan.md). Every prefix
comparison uses only the left view, including at A and B. Only after a choice
can its earlier continuation supply tokens. The editorial check using both sides
cannot count as a prefix result.

Primary writing endpoint is the next position including End on the plain text
questions. Count six real positions when available, directional changes and
effects on distinct pages, including the first question per page. Check the
subset where the nearest left position is present and different from both
previous neighbors, then where visible cues are disjoint. A further check
removes every paragraph in which a 32-position run or the entire row is shared
with training. Keep every role decision separate from scoring the subsequent
positions and compare performance conditional on genuinely different earlier
choices.

These distances, counts and decision rules are our operational choices. The
[paper](../../../../symbols.md) describes how to align on observed positions,
how to compare different origins and how inferred Meaning might guide later
alignments. It does not specify these choices or guarantee that Wikipedia links
identify identical Meanings.
