# What can the two ends of a phrase tell us about the next word?

Suppose you have read

> Havenhill (called Green Mountain in the old register) is a village near the
> lake.

Someone starts another account of the same subject with `Havenhill`. What comes
next? Copying would put an opening parenthesis there. In this invented example a
writer might also go straight to `is a village near the lake`. The location of
`is` depends on how much the first account has to say in parentheses.

[Similarity from Symbols](../../../symbols.md#alignment-of-collections) observes
that a Collection can have a different width between the same two Masses.
Consider aligned passages in two registers of English. The widths even include
zero in one register. Can we learn when to omit an interval by observing the
positions at its **two ends**? We can know both ends in one register even when
everything on the right in the other register is hidden. We can then use the
words we placed as new origins and ask the question again.

This study uses
[ordinary and Simple English Wikipedia](../../corpus/simple/plan.md)
introductions on the same subject. They sometimes describe different facts. An
agreement across the pair about the subject supplies a possible relationship of
Meaning. It does not assert agreement everywhere or tell us which particular
Masses go together. No category of phrase or intended simplification is given.
Parentheses have no special status in any writer. Even if the example is
appropriate, whole groups of a different character could dominate the counts.

## Before looking at these passages

We make this design before opening any of the new pairs. Develop variants on
`calibrate` and `dev`. Freeze the choices, baselines and implementation before
opening `reserve` or `test`. Keep those two sets separate. In addition to the
primary equal-title pairs, report the separate cohort with different titles but
the same item. Train only on the primary `train` pairs, unlabelled text in
article pairs. The writers see no article names as fields, linked data, external
lexicons, grammatical labels, target lengths, or word lists. A word appearing in
the body is of course visible there.

Take each nonempty pair in order. Case-fold the spellings, retaining
punctuation. Make every nonempty prefix of the Simple paragraph a separate
question. Supply the ordinary paragraph in full and just that visible Simple
prefix. Also ask at the empty opening. Give no information about whether any
text remains. End is a choice in its own right. An unanswered question is a
miss. Every opening within an article gets its own turn with the actual
preceding text, irrespective of earlier answers. When writing more than one
position in a single reply, only the writer's **own** words can extend that
opening.

Measure exact next position, six real positions, and six or through an earlier
End. Give selected openings a longer free run of 36 positions. These limits
apply to the replies. None is a hint about the original length.

## The experiment about width

Take a position just regained in the ordinary paragraph, by aligning a
continuous ending of the visible Simple prompt with it. Let `u` be the following
source position. We could copy at `u`, or resume at a later source position `d`.
In the question above `u` is the opening parenthesis and the word before `d` is
the closing parenthesis. In training we can look at what actually came next.
Record whether both following positions agreed with the source starting at `d`,
with a first word different from the one at `u`. Count also the occasions when
these same two ends of an interval occurred but a writer did **something else**.

The proposed transferable evidence is two Masses at the ends of the omitted
Collection, several articles and actual variation in its width. Compare keeping
their source width fixed, using their proposal as a literal continuation, using
just one edge or a nearby position and requiring only observations of the switch
without the other opportunities. Check both edges **without using the word after
the second edge** to make the choice. Compare extending the observation by the
immediately neighboring positions. The right end marks the new origin in every
case.

The first comparison we want to retain concerns the exact same handovers. Given
evidence for a skip, how much of its value comes from placing the new origin by
the observed width of this particular Collection? Move by the fixed width seen
most often in those same supporting observations instead. Compare recoveries and
mistakes of the next two positions. Also count cases with no change in the
location or where two locations give the same words. Identify dependence on
repeated forms, template families, punctuation and subjects.

## Writing freely

An interval can also appear in the Simple text, stand in for another interval or
be followed by a different ending. Look for other pairs that agree jointly on
the next source positions and on the preceding Simple positions. Keep both kinds
of advice, to use a Mass from the Simple training example or to use a particular
source position. Try again after writing that Mass and changing the origin.
Compare with a writer using evidence from the source and target **without**
knowing that training texts were paired. Additional checks can use the
[exchanges learned by realignment](../mobility/) on the same training pages.

Keep comparisons to copying directly from the source and writing using only the
Simple openings. The longer trial begins at Start, at four and at eight visible
positions wherever those are available. Keep repeated text, premature and
missing End, and counts of exact replies absent both from training and the
supplied text. Ask [independent readers](../reading/) what changed in frozen
samples. A well-placed name can still be part of an invented statement. Another
wording of a fact can be appropriate even when it differs from that chosen by
the Simple author.

The alignment, signed positions, counts and changes of origin are from the
paper. How far to look, how to settle conflicting observations, when to make an
exchange, where to stop and which sources to compare are experimental choices.
