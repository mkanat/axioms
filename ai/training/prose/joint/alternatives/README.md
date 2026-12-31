# Did another author use the proposed answer?

A missed prediction can still be a placement another writer actually used. This
[check](plan.md) took only **changes** from the selected literal choice to the
[selected joint choice](../selection.md). It looked in a different article of
the **same held-out partition**, after all the proposals were recorded. Two
articles here represent two observations. They can share contributors, claims
and templates.

Two openings can share their final five Masses and differ farther back. A second
check requires both openings to start at the same distance from the cut and to
match at **every** visible position. The entire opening determines both writing
decisions in this experiment. The checker verifies that identical complete
openings have the same proposals and that every eligible appearance of such a
changed opening also entered the comparison.

A witness must be outside the request article. At one position it may supply
End. At six it must supply all six ordinary Masses. On the clear screen both the
request and witness paragraphs have to pass the
[overlap checks](../../overlap/plan.md). Repeated occurrences on a single
article supply only one article of support per answer.

## Reading the tables

Within each group `before` counts exact agreements for the selected literal
answer and `after` for the selected joint answer, except for the explicitly
paired displacement checks below. `gain` and `loss` count openings with just one
of those successes. `up` and `down` count request articles ahead or behind on
balance.

| Comparison             | What must agree                                                                                         |
| ---------------------- | ------------------------------------------------------------------------------------------------------- |
| author                 | The original author                                                                                     |
| other                  | At least one other article                                                                              |
| two_others             | At least two other articles                                                                             |
| either                 | The author or at least one other article                                                                |
| author_or_two          | The author or at least two other articles                                                               |
| earliest               | The first other article occurrence in source order                                                      |
| matched                | The same first occurrence where a displaced control is available                                        |
| displaced              | The same final Mass in a different five in that same paragraph                                          |
| *_exact_over_displaced | For that one answer, compare its agreement at the displaced position with agreement at the matched five |

For the last row, `old` means the literal answer, `new` the joint answer and
`author` the local author's answer. The two five-position contexts and their
replies are disjoint. The nearest control is chosen at a distance of 11 to 32
positions, breaking ties toward the earlier one. There is no such control on the
entire-opening view.

The `miss` groups require both outputs to miss the local author. A `repeated`
opening occurs on another article. An `alternative` requires a different actual
reply there. A `new` context is wider than the longest training match at the
cut. Lack of a training match is checked for the visible context alone. An
author match anywhere gives an observation of that position. The statement may
still be inappropriate for the original article.

## Reproduction

After the [original issuance and follow-up](../reproduce.md), run
`python3 -m ai.training.prose.joint.alternatives.run dev` and the same command
with `test`. The independent small rehearsal uses `dev --pilot`. Output lives
under `tmp/symbols/prose/joint/alternatives/`. Each view has an
[article witness table](table.hpp) of 21 unsigned four-byte fields per change,
little-endian, with a zero denoting a missing witness and positive addresses
equal to a request number plus one. All context lookups compare the actual words
before counting. A collision in the indexing calculation cannot create a match.

See the [independent verification](check/) for the separate raw-text tests and
analysis of repeated contexts.
