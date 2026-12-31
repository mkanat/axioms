# Does reusing the first result help?

The first blind sample had a small difference between `joint` and `again`. The
latter gained nine exact questions and lost seven. We therefore kept the
original rules and took a second blind sample where they disagree. This
selection estimates what happens when the new evidence changes an output. It
cannot estimate total accuracy.

Before any additional judgments, [challenge.py](challenge.py) takes the next 320
statements and 160 questions in the original test ranking where those rules
disagree. The first panel's components are excluded. This leaves 130,591
statements and 15,117 questions, including 6,671 and 171 disagreements. Two
writers see each request alone, without the proposed changes, using the same
instructions as before. The primary measure is exact agreement on the rows where
both writers produced the same valid reference. We separate the changes from
reconsidering joined words (`attached`) from the remaining changes in
independent words.

Some extra pairs conflict with spelling. For example the second pass paired
`hired` with `hurt`, despite also finding the letter change that yields `hire`.
It paired `still` with `really`. In a supplemental test (`checked`), keep a new
pair only if the first letter agrees and an existing rule to shorten the
spelling, if applicable, gives the same change. Preserve all directly learned
pairs. Run this comparison on the same disagreement sample.
