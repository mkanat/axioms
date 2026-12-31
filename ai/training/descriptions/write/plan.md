# Can a paragraph teach a shorter way to say it?

[Similarity from Symbols](../../../symbols.md) discusses relating the positions
of two Masses, aligning Collections by their ends and changing the origin.
Suppose each article supplies two rows, the first prose paragraph and a short
description. The same Mass or Collection may occur in both. Can we use its
Mobility to write a complete description of a new article?

This plan comes after seeing a handful of descriptions from one training file.
Rules for the main experiment will be frozen after development and before the
held-out pages are opened. Any later questions will be identified separately.

## A change of places

Consider two invented examples.

| Role              | Earlier row                               | New row                                        |
| ----------------- | ----------------------------------------- | ---------------------------------------------- |
| First paragraph   | Calet is a village on the coast of Sora . | Turan is a village on the coast of West Isla . |
| Short description | Village in Sora                           | ?                                              |

We can align on `is a village on the coast of`. In the earlier article, the
Collection between `of` and `.` was also the final Collection of the short
description. A candidate answer is `village in west isla`. The visible change
between the paragraphs suggests changing a corresponding position in another
row. Keep the words `village in`, although the second word never occurs in
either paragraph. One example gives a position. Seeing the same two positions
occupied by different Collections in several pairs gives evidence of Mobility.

This is an extension of [the return test](../../prose/returns/plan.md) to
another pair of rows. Beyond identical phrases, the evidence for a connection in
Meaning comes from repeatedly being used to describe the same kind of passage.
Such pairs can connect related but unequal concepts. Test that distinction
separately by blinded readings.

## Information available to the writer

Take [the paired source](../../corpus/descriptions/) with the existing 2026 page
split. Preserve case-folded token spelling, punctuation, order, Start and End.
Train on all available nonempty pairs. Training supplies which two rows belong
together and which is the description. It does not supply grammar, names,
relations, facts, semantic categories or a dictionary. Training order settles
residual ties. No page title, link, subject ID, headings or later paragraphs
enter the writer.

1. For **whole descriptions**, give only a new first paragraph. Start with
   nothing written. Supply no choices or length, and ask for a complete row
   through End. Issue a reply at every request. A pass or reaching a limit
   misses. The main question is exact whole recovery on all paired pages.
2. For **continuation**, also supply a nonempty prefix of the actual
   description. Try every cut, including the last word, where immediate End is
   correct. Score the next Mass and the whole remaining description through End.
   Treat every request independently even on repeated paragraphs. A description
   can end at any cut. Make a decision before reading the next request. Verify
   that changing the order of requests leaves the answers fixed.

The prefix trial follows sealing whole replies on the test pages. The
[separate checks](../checks/) will measure observed and unseen answers and
examine alternative reasonable wordings. A missing description has no exact
answer for scoring. Never silently drop a nonempty answer, an unfamiliar
spelling, a miss or a difficult case. A 75,000-training-page, 1,000-development-
page rehearsal is for checking the machinery only.

## Comparisons

Find training paragraphs containing the longest contiguous Collection in the
visible paragraph. Keep the locations in both paragraphs. Compare using a single
best witness, voting among whole descriptions, and choosing one column at a time
and restricting the surviving votes, with End a candidate. Include simple
controls using only description counts, only complete descriptions visible
within the paragraph, and only the supplied description prefix. Include a
comparison that starts from a short description and looks for the Masses that
should be present in the paragraph.

For a possible change to a training description, look for a Collection Y shared
by the training paragraph and that description. Find X in the new paragraph such
that both flanks of X match the flanks of Y in the training paragraph. Measure
how far the agreement goes on each side. An exchange of unequal widths changes
later positions. Keep the source fixed for a direct comparison between the
original description and the one after transfer. Compare several levels of
evidence.

- A repeated position, using the strongest local matches and allowing several
  disjoint changes.
- A change that works both ways. Starting at the proposed answer and using the
  same rule in reverse must recover the original.
- Agreement across distinct training articles on a new answer, including when
  the earlier Collections occupying the positions differ.
- Where the training pairs support it, prefer descriptions whose words normally
  reappear in the long row and do so here too. Change the origin and compare
  counting the same observations from the other direction.

Try reusing positions just written to locate further continuations. Record
whether any novel writing is produced, including mistakes, and how it ends. Make
the simplest viable reproduction commands and an interface for new English input
available. The choices of widths, ties, counts, computational search bounds and
selection after development are experiments built on the paper.

## What would be useful evidence?

Count exact recoveries gained and lost in the same cases. Keep known short
answers separate from descriptions absent from all short training rows. Inspect
those absent even as a substring of the visible paragraph and training prose.
Intervene on a Mass in an otherwise identical paragraph. Does the proposed
change follow the right position? Does the rest of the description stay fixed?
Do multiple exchanges work? Do several donors agree?

One answer may be common across many pages. Identify concentrations of results
by shared wordings and long shared runs. Novel combinations may be template
fills or names copied from elsewhere. Agreement with a single withheld text can
miss good alternatives, and writing a fluent description can still introduce a
false assertion. No claim of shared Meaning follows from a hit alone.
