# A second test of full article continuations

The [first test](../plan.md) showed a large increase in exact city names when
later paragraphs were available. It also showed frequent failures when the date
was the only nearby evidence. Can we use the Mobility of another name to tell
which new Masses belong in the requested position? Can we construct a complete
two-event continuation using a recurring sentence from the corpus?

## New people and fixed observations

Use the [9,174 people in the independent register](../baseball/README.md),
including all 1,883 with identical city labels. We already know 8,067 names have
a matching heading. Three match two headings after case folding. Use the first
match just as before. Keep them even if they identify a namesake. The answer
digest is `6b8791244ae8686677247dac4e3519a920f992711d18ae4bf0e1e74dc7a10680`.
The agent preparing the answers used no Wikipedia articles or predictions.
Finish and checksum generation before using any of these labels in this test.

Withhold all 8,070 matching pages from discovery, including the extra three.
Subtract their contributions from the earlier observed page counts, before
selecting any origins. The earlier table kept totals of ten or more. Our cutoff
is still 100 and subtraction cannot raise a total. Check that all earlier origin
spellings survive before subtracting counts in the realigned rows. For the new
alignments use the remaining 6,240,667 discovery articles.

## Construction

Start from the [earlier learned positions](../plan.md). Keep the most widely
observed sentence in the following restricted family. In a passage after the
lead, keep a period-delimited ending and the same two earlier decimal spellings
as before. Replace the initial run of capitalized words with a position for the
subject. After each observed event word, keep one capitalized run after the
learned predecessor. Replace that run and its corresponding decimal with two
positions. Require no other numbers or additional capitalized runs. Count each
pattern once per article. Independently do the same with one event at a time,
requiring only that event's decimal position.

The most widely observed two-event form occurred in ten discovery articles. It
gives the following beginning, continuation and stopping point.

> {subject} was born in {name0} in {year0} and died in {name1} in {year1} .

Each of its two clauses is the most frequent single-event form for that
position. The beginning through the first `in` selects the first event. The
other origin learned for the same width selects the second. Verify these are the
same selections as in the explicit city requests. Retrieve the article by the
given subject. Reuse the first test's two dates and direct word and date
witnesses. Stop the continuation at the first unavailable slot. Individual
requests can still be answered separately. These are two views of the same
choices.

## Moving to a new origin

Take the 2,996 distinct capitalized runs seen in the corresponding name
positions of the three most frequent forms, pooling the two events. Denote this
initial set by A. Find instances of `in U k V` in discovery articles, where U
and V are capitalized runs, and k is one symbol other than a stopping mark. The
`in` was learned in the earlier analysis. Of rows where U belongs to A, the most
widely observed k is a comma. Take the V spellings supported after at least two
distinct members of A on at least two pages with this connector. Call these V
spellings B.

For a proposed U in the subject's article, require the original event word or
decimal observation. Prefer a name in A or followed by the comma and a name in
B. Among supported candidates prefer those with the original predecessor. Break
remaining ties with the original rule. If no candidate has this new support,
keep the original decision including any abstention. This is
`clause_next_expand`.

One can now change the origin back to U by adding any U observed with B in this
position on two distinct discovery pages. Test this extension once, twice and
three times. Each half pass only uses results from the previous one. Compare
with rotating the V column by half of all observations, keeping the Masses,
counts and fixed U positions. Also compare with requiring only the capital and
comma pattern after U, accepting only the originally seen names, dropping the
predecessor entirely, or refusing all answers without the new evidence. A second
initial set uses positions after the explicit request's `city of` instead.
Controls include `field of` and `of city`.

## Development and outcome

We made these choices with the first 556 people now used in development. The
original procedure recovered 104 city pairs and 103 complete sets of four facts.
The proposed procedure recovered 117 of each. Adding the returned names
everywhere enlarged the set from 2,996 to 74,411 and reduced the four-fact count
to 107. Two added controls, retaining any next capital run or rotating the next
names, gave 119 and 120. They weaken the case for the identity of the next word
as opposed to its mere presence. Keep the proposed rule, report both controls,
and test that distinction afresh.

The primary comparison counts **all four fields correct** in the complete
continuation on all 9,174 subjects using `clause_next_expand`, the original
`both`, and the proposed method with the opening paragraph alone. Include paired
gains and losses. Count complete continuations and individual slot accuracy too.
As before, compare city pairs separately on distinct city labels. Keep same-city
records in all headline totals. Score the original register city strings after
tokenization and folding. No additional spellings. Check the dates against the
register separately, availability of the reference spellings in each article,
and whether the output was present intact in training. Also inspect actual
supporting passages and failure cases. This test uses a bounded family of
continuations with a supplied subject. Alternative controls on these same
records are diagnostic.
