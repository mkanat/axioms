# Changing the End mark

We explored alignments on training text and 80 development statements plus 80
development questions. The development references suggested guarding a long
prefix with an actual witnessed movement, accepting weak movers when another
mover shares the same Collection, and revisiting the original rows for more
evidence of changes to letters. These choices are fixed before inspecting the
test references or the [controlled prompts](changes.tsv).

Use 240 statements and 240 questions from Tatoeba test, sampled before looking
at these changes. A reference writer may exclude a request. The primary
denominator is the rows where two writers agree on a particular nonempty answer.
Score exact words and terminal mark after case folding. Also report coverage on
all selected rows, the scores under each writer's reference and proposals made
when both writers exclude the request. The main rule is `again`. Compare with
`joint` before the second pass, direct prefix reuse and simpler changes, plus
the controls in [study.py](study.py). Evaluate each direction separately. Check
repetition, overdependence on a single contributor and the effect of shuffling
End. A control that can use the same spellings without checking their Mobility
examines whether the extra links actually require that evidence.

Two additional writers supplied 48 statements apiece in contrasting pairs and
the corresponding direct questions. We check the same rules in both directions,
counting agreement on both members as a separate outcome. The categories were
requested in advance, including difficult embedded subjects and unfamiliar
names.
