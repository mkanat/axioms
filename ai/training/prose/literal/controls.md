# Literal controls before scoring the full prose development set

The [primary comparison](plan.md) fixes the width and the ballot independently.
This follow-up asks when requiring more observations helps and what to do if the
strongest observations disagree. The new choices below draw on the
[paper's columns and sets of positions](../../../symbols.md#1-similarity-by-column).
Every complete proposal must still occur after the selected visible ending in a
training paragraph.

## Why try these alternatives?

On the
[earlier encyclopedia development openings](../../recurrence/suffix/README.md),
taking One's first column gained 117,519 and lost 85,312 next positions against
Three. Yet where One added exactly **one** visible position, the gains were
45,668 and losses 54,865. Where it added two, gains were 20,831 and losses
16,311. At six positions, even the one-position extension won more often than it
lost, 6,530 to 4,211. These are paired counts across that historical development
set. Its test outcomes for the original votes were also already known. They
informed the questions and are separate from the large prose test. The small
[pilot](../files.md) served to debug the implementation.

## Which observations count?

**One**, **Two** and **Three** use the longest nonempty suffix found on at least
one, two or three different training pages. **Sites** requires three
occurrences, even if they all appear on one page. These limits apply only when
finding the suffix. At the selected width every occurrence still votes. This
lets Sites and Three isolate one consequence of requiring observations on
different pages. If no eligible suffix exists the choice is silence.

One and Three are the original two ledgers. A second [reader](confirm.cpp)
checks them against the training index. For each claim it finds every training
position matching the claimed suffix and checks one extra preceding position
when visible. If a position cannot be added, no longer suffix can qualify.
Distinct, matching entries in an occurrence list together with an independently
verified total establish completeness.

For each last triple the reader orders matching training sites by earlier
Masses, then uses exact ranges. It [counts tuples](recount.hpp) of six or
through earlier End directly, inspecting the entire tuple even if two different
replies have the same table address. It also counts each successive column on
the surviving rows. It checks every article lookup against the physical
paragraph boundaries and verifies the two orders' counts, first sites and ties.
Its vote counts use the shared training index and a new grouping of the
observations. A separate [small-corpus check](audit.py) scans the raw text
without those postings.

If One extends Three, consider **all** sites supporting at least one additional
visible position. They occur on at most two pages. Within these sites, take the
shorter of the two page maxima for Two, or the third largest individual match
for Sites. If either condition fails, that choice stays at Three. When Three is
silent, start with the sites of the last visible Mass. When One and Three have
the same width, all four requirements give that same choice.

## How to decide ties

An example with two complete continuations is enough to illustrate the question.
Both can have one vote after the last four positions. Releasing the oldest of
those four might leave one vote for each. Releasing one more can admit a second
occurrence of one continuation. It can break the tie while the longer alignment
still supplies the actual reply.

| Name         | Order among candidates                                                                                                                                                 |
| ------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Whole        | Most frequent complete reply.                                                                                                                                          |
| Column       | Most frequent next Mass. Keep only the rows supplying it and repeat.                                                                                                   |
| Tie          | Most frequent complete reply, then greatest support for its first Mass.                                                                                                |
| First        | Greatest first-Mass support, then the largest complete count among those candidates. Even a unique first winner can have several endings.                              |
| Short Whole  | Most frequent complete reply, then its counts at widths one shorter, two shorter and so on through width one.                                                          |
| Short Column | Most frequent first Mass, resolving only a tie **at that first position** by the same shorter-width comparison. Resume ordinary Column on the surviving original rows. |
| Priority     | Most frequent complete reply, then greatest first-Mass support, then the complete reply's shorter-width counts.                                                        |

Every remaining tie goes to the earliest original training site. The
[shorter counts](ties.cpp) always concern the very same reply, including any
End. They compare the nearest shorter ending first. They cannot introduce a new
reply that was absent from the original alignment. The same occurrence can
appear at several widths. There is no addition across those widths.

## When to use the shorter alignment instead

If One and Three disagree in width, call its positive difference the **gap**.
Use support and tie status of the first column for Column, and of the entire
reply for Whole. A strict majority means more than half of all occurrences at
the given width. The following cases define a finite set of switches.

- **Fallback** uses Three when available, otherwise One.
- **Extra** uses One if the gap is at least two, One has at least two supporting
  votes or Three is silent. Otherwise use Three.
- **Majority** defers to Three only where Extra would and Three has a strict
  majority.
- **Leader** uses Three when it has a strict majority, One has only one
  supporting vote, and the gap is at most two or One is tied.
- **Distinct** also accepts a unique winner at Three when One has only one
  supporting vote and the gap is one or One is tied.

Leader and Distinct require both observations to exist and have different
widths. Otherwise retain One. A mass or whole reply can have just one vote
because there was only one occurrence or because all the candidates tied.

## Decision and scoring schedule

The 32 controls in [fixed order](choose.hpp) consist of these families.

| Family                                                              | Number |
| ------------------------------------------------------------------- | -----: |
| Four minimum-support conditions with Whole and Column               |      8 |
| One and Three with Tie and First                                    |      4 |
| Fallback, Extra and Majority with Whole and Column                  |      6 |
| One and Three with Short Whole, Short Column and Priority           |      6 |
| Extra, Majority, Leader and Distinct with Priority and Short Column |      8 |

Both writers and the [switches](choose.hpp) use only training positions and
visible-prefix evidence. Before the new test, take the control with the largest
count of exact next positions on **all** development turns. Independently take
the largest number of exact runs of six real tokens. Break any equal totals by
the order in the table of names in the code. Freeze those two selections in
`selected.hpp`. These are development choices. Keep the primary One versus Three
comparison regardless of which controls are selected. Report the corresponding
held-out results even if a different control scores higher there.

The [scorer](compare.cpp) uses every prefix, treating silence as incorrect. The
score through earlier End is distinct from the exact six-real-token score. Its
overlap screen is applied only after writing. It excludes any whole paragraph
found in training or sharing a run of at least 32 real tokens with training. For
a visible-only diagnostic, record whether an alignment of at least 32 has
already occurred at or before this cut in the same paragraph. A later match
cannot affect that diagnostic.

For each contrast, give paired gains and losses, numbers of pages ahead and
behind, and the first change per page. The first changed proposal is fixed
before checking whether the author's six real positions exist. If the first
change is too near the end, its page supplies no first-change six observation
for that contrast. In a subgroup the first change is scoped to that subgroup.
Overlapping cuts on one page can move together. Treat these counts as
measurements of this corpus.
