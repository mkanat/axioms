# A new spelling or only a new combination?

This additional diagnostic follows the development comparisons of
[unmarked omissions](README.md). It does not change any writer or reveal a word
to one. The earlier score for a **new multiset** can include a spelling used in
many other descriptions. At the opposite extreme, a word may be absent from
every teaching row. This distinction was chosen before counting such examples.

The [projected teaching text](../prepare.py) contains the short spellings and
the endpoints where those spellings appeared in the associated paragraph. It has
no prose words that were absent from the same short row. Read every projected
short row, including those outside the writing lengths. A **new spelling** means
the case-folded token occurred nowhere in that teaching text. We make no claim
of novelty in any other corpus or even in the complete training paragraphs used
by other writers.

Use all requests without repeated short spellings, including passes. For the
article's actual omitted word record whether it is new, whether it appears in
the supplied prose and whether it consists entirely of letters. If it is both
new and missing in the prose, every available method must fail. Keep those
cases. Also report the condition where **every** token of the original short
description consists of letters. This Unicode character test does not establish
that the token is English.

Check how much reuse affects the result. Separate the first article for each new
spelling, and the first such omission for each supplied multiset. Earlier
choices and counts stay sealed. Use original article order for these checks.
Compare signed removal and replacement with reflected and unsigned alternatives
on exactly these rows. Report correct omitted spellings, correct complete
descriptions and the number of requests.

The writer can copy the new spelling from the visible paragraph. Success would
show a learned position being used with a new occupant. It would give no
evidence about inventing the spelling itself, knowledge of the named entity or
whether a different description might also fit.
