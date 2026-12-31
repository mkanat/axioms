# Additional checks on the conditional writer

The [main comparison](plan.md) was specified before indexing the complete
training set. These checks develop the [design](design.md) further. The
rehearsal used development alone. We added the comparisons below during full
indexing and the development run, before issuing any test replies. They do not
select or change the main rule.

## At what point can the writer recover?

After a first visible difference, let length zero mean the cut immediately after
that first differing Mass. Check the next cut, then the second, then groups 3–5,
6–11 and the rest. These groups still use everything the author has written up
to the current cut. No claim that a writer can recover from its _own_ errors
follows from this comparison.

At the still-unchanged opening just before the first differing Mass or earlier
End, separately measure what happens when the author next skipped ahead. For
scoring only, find all exact occurrences in the older paragraph of the six real
positions that actually followed. Require one occurrence for a definite
location. Also use this classification on all eligible placements. With `a` and
`g` as in the design, let `d` be the number of old positions between `a` and the
start of that occurrence.

| Group in [score.cpp](score.cpp) | Observable fact after writing                    |
| ------------------------------- | ------------------------------------------------ |
| `answer_absent`                 | No such occurrence                               |
| `answer_ambiguous`              | Two or more                                      |
| `answer_backward`               | A unique occurrence starts before the old origin |
| `answer_hold`                   | Starts exactly at the old origin                 |
| `answer_equal`                  | Starts `g` positions after it                    |
| `answer_expansion`              | `0 < d < g`                                      |
| `answer_contraction`            | `g < d ≤ 12`                                     |
| `answer_farther`                | More than 12 positions later                     |

On these eligible cuts `g` is always between one and six. Even a unique match
might be coincidental. For example a repeated earlier fact could appear in two
different places. "Expansion" and "contraction" concern distances, without a
claim about the actual editing operation. The rows conditional on an answer
location deliberately advantage controls that always copy there. `before_skip`
combines unique forward occurrences at a cut with `g = 0` and a new answer about
to differ. `before_new` requires no occurrence in the older paragraph.

## Has the proposed replacement ever appeared?

At every eligible return, define `X` as the older positions skipped, clipped at
End. Define `Y` as the visible interval since the last ordered match followed by
any extra literal positions proposed before returning. Both are known without
the author’s answer. An insertion has an empty `X`.

A proposed interval counts as previously seen when _some_ training page contains
`X` anywhere in its older lead and `Y` anywhere in its newer lead. Empty `X`
occurs on every page. The test even accepts unrelated placements on the same
page. If this permissive test fails, the exact replacement cannot have been
learned verbatim from one of these paired leads. Individual parts may still be
familiar and other paragraphs may have supplied them elsewhere.
[The lookup](screen.hpp) searches through the less frequent side and reads the
opposite paragraph, or uses the newer side alone for insertion.

Measure the number of distinct `(X,Y)` by taking the first proposal for each in
page order. Also consider proposals unique within that split and omit the 10 or
100 most frequent. The ranking uses only issued counts, with ties broken by
earliest proposal. `alpha` requires every Mass across both intervals to be
alphabetic. `alpha_both` also requires at least one older Mass. None of these
screens requires the remaining six positions to be new. The separate
[response checks](novel.py) apply to those positions even when `X` or `Y` has
appeared often.

## Repeated generation

For the first eligible proposal in each free `marked6` generation, preserve the
full first ballot taken there. This can occur several replies into generation,
or never. When a proposal ends early, preserve its End. Otherwise try all three
alternatives.

- `once6` makes every later decision with `base`, still updating the alignment
  after each emitted word.
- `origin6` continues at consecutive positions in the older text when the
  proposal returns to it. For an entirely literal proposal, continue from the
  chosen training witness. This control asks whether the writer needs any
  further lookups.
- `donor6` continues from the same training witness even after an old position
  was proposed. Skip the first six positions of that witness’s continuation or
  stop on reaching its End. The first six chosen positions remain identical to
  `marked6`.

With no proposal all three give the ordinary `marked6` draft.
[The writer](feedback.hpp) records each eligible proposal, use of old positions
and difference from the baseline as separate bits. A second proposal can repeat
exactly what the baseline would have written. A second different proposal can
also come after a first mistake. Count successes from the original cut
throughout. The later-activity groups in [long.cpp](long.cpp) condition on the
writer’s own behavior and are descriptive.

The older-paragraph swap rotates among _other_ questions of exactly the same old
length in input order. A singleton length is skipped for that control. Compare
only on the corresponding `_matched` groups. The author’s unseen status always
uses the true old text for comparability, while the issued text of `wrong_old6`
is tested against the swapped one.

## Reciprocal proposals

The [lead-only exchange table](exchanges.hpp) is used for direct and indirect
displacement proposals. In a training lead a change must keep the left pair and
have just one candidate old width agreeing on the right pair. A single real Mass
next to Start or End is enough for that pair. Distinct intermediate spellings or
Collections count once each. The two arms require different pages even where one
page can supply both. A supported width suggests the next six at that
displacement in the prompt's old paragraph.

The first test of an indirect suggestion excludes _every_ direct exchange at
_any admissible width_ in that table. Some may still be seen on other,
non-leading paragraphs. For a further check, [transfer.py](transfer.py) consults
the [independent training tables](../meaning/plan.md) before scoring. These
other observations use stricter spelling criteria including alphabetic Masses.
Rank widths there by pages for direct observations, or by number of
intermediaries and separately by number of forward chains. Require no direct
evidence from either table for the latter two checks. `no_direct_either` further
filters lead-derived proposals this way. This additional source is never used by
the main writer.

In `paths.tsv` each method competes against each control on positions where both
can make the corresponding suggestion. Always compare to consuming one old Mass,
consuming the visible gap, choosing the closest admissible width to that gap,
and the main writer. `alternatives` counts the smaller number of observed
changes involving each endpoint without requiring an intermediary. `independent`
also requires agreement at some signed edge on each change. `possible` retains
all candidate questions, using `marked` whenever the indicated rule would be
ineligible. Because a rule can achieve many successes while always placing just
one word later, report changes in the actual reply against `one`. Elsewhere the
first observation for each proposed pair and comparisons restricted to widths
greater than one address the same concern.

## Which origin matters?

For every eligible proposal [origins.py](origins.py) recomputes the main reply
from its training witness and checks the literal-first variant the same way. It
issues three other replies without consulting a hidden word.

- `current_transfer` begins with the donor that won on current training
  paragraphs alone. At its training site, mark any return to its old text and
  transfer using the prompt's ordered origin. This isolates the need to choose
  the donor with paired evidence.
- `both_at_cut` uses the same current-only donor but treats its visible length
  as the origin in its older lead. For the offset tie use zero gap. Also take
  the visible length as origin in the older paragraph of the question.
- `recipient_at_cut` keeps the main vote and its offsets but takes the visible
  length as origin in the older paragraph of the question.

Each position at or beyond an earlier End gives End. The comparison rows in
`origins.tsv` use the same questions on both sides. Among other contrasts, `raw`
against `base` changes the donor search without transferring positions. `late`
against `raw` transfers positions from that same winning donor. `marked` against
`late` allows different donors to agree on a positional reply before any winner
is named.

In the earliest development rehearsal the first ballot explained most of the
long generation gains. Among the 2,614 first visible changes followed by twelve
real tokens, `base6` reproduced 154. The full writer reproduced 281, the
first-ballot-only version 280 and the straight continuation 279. This motivated
reporting these controls even if the apparent long gains persist. A repeated
application is informative to the extent it actually changes and improves later
writing.

## A position with an unfamiliar Mass

Numbering does not collapse unseen spellings. Count a spelling as unfamiliar if
it is absent from _both_ training lead streams. It might occur in other
paragraphs. In `scores.tsv` the `unknown_next` and `unknown_six` groups classify
authors' answer tokens. The first group separates cases where the word can be
found in the question's old paragraph from cases where it cannot.
`offered_unknown_alpha` requires at least one unseen alphabetic Mass among the
next six, and the `_new` subset additionally requires absence of that whole
answer from training and the supplied input. `replied_unknown_six` looks instead
at _issued_ sixes containing an unfamiliar spelling.

A separate, exploratory comparison asks whether a signed position remains useful
after removing its occupant's identity. At every opening with a missing last
Mass and a gap of one to six, a paired lookup needs both the last visible Mass
and the next old Mass. Either can be absent from both training streams. At those
cuts the main lookup necessarily fails.

[The additional writer](mask.cpp) leaves each unfamiliar position occupied,
hiding its identity on the corresponding side of _every_ training comparison. On
the current side take five consecutive positions starting at −2 if the latest
word is unfamiliar and −1 otherwise. On the old side take five starting at +2 if
the next old word is unfamiliar and +1 otherwise. Retain a matching gap length
and alternate sides as in the main test. Require at least the first of each. For
a hidden old position, require that position to exist on each donor as well. It
may be followed by End. The matching word on the hidden position itself never
enters the comparison. Start and End pad the rest of their side.

Compute the same positional replies and controls, including literal votes,
moving one position farther, requiring a panel from three pages, and rotating
the donors' old texts. Record actual proposals before scoring. With no support
use the ordinary corresponding baseline. In [the results](masked.py), `left`
means the last visible word alone is unfamiliar, `right` the first old word
after the origin alone, and `both` means both. `_voted` requires a matching
panel, `_supported` one with three pages somewhere in the panel, and `_several`
more than one voter at the longest agreement. The three pages need not all
support the winning answer.

### How much does the other side add?

The first masked rehearsal on development showed a simpler control worth
keeping. Asking only for a matching current side, but still transferring old
positions from training changes with the same gap, outperformed the masked
comparison on six real positions, 305 versus 245 among 2,602 opportunities. This
prompted the broader comparison in `arms.tsv`. It covers **all** missing last
words at gaps one through six, including the ordinary eligible openings where
both nearest words were observed in training. These comparisons, like the masked
rehearsal, are exploratory.

- `current_side` keeps up to six current positions, skipping only the last one
  if unfamiliar. It still requires the same gap. `current_raw` uses the ordinary
  literal ballot at these very sites, `current_three` instead requires a panel
  spanning at least three pages, and `current_column` uses the positional column
  ballot.
- `older_side` keeps up to six old positions, skipping only the first one if
  unfamiliar. `gap_only` requires the same gap but no matching words.
- `both_masked` always hides the nearest word on each side, even on ordinary
  eligible probes, and then uses the five positions on each side above. A
  missing old position at End cannot be hidden.
- `offered` and `no_offer` split on eligibility for the original paired vote.
  `known` and `unknown` indicate familiarity of both words or absence of at
  least one from training. `both_sides` requires support for both one-sided
  votes.

Each lookup operates on _paired_ training changes with the same measured gap.
Even a lookup using no old spellings in the query can transfer old positions
only because it observes the complete older version of every training lead and
receives the older paragraph of the question.

### Scope of unfamiliar spellings

`replied_unknown_six` counts only **eligible** principal votes supplying a full
six that contains at least one unfamiliar Mass. The groups ending in
`issued_unseen` in `masked.tsv` require an actual masked panel and six real
issued words. Hiding a spelling affects the lookup columns alone. Alignment
still uses the visible inputs, and the positional reply still reads the
question's old paragraph. Any unfamiliar Mass in either of these principal
replies must come from that older text. The task tests carrying an identity to a
new position.
