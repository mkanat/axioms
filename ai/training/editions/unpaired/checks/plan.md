# Can order or earlier text explain a success?

Use the development pair BBE and YLT, then the five study pairs involving the
two new renderings. Check both directions of writing for each pair. Use the
second round of passage discovery and the Strong writer as the main case. The
scorer may use addresses and complete references. None of these checks changes
the training examples selected for a forecast.

## Reorder and rename the passages

[Rebuild each training inventory](rekey.py) from the original token files. For a
restricted original edition use the retained row numbers to check membership.
Require the sorted full token sequences to reproduce the two input files. Give
the [discovery program](../align/run.py) only independently permuted files in a
new working directory. Require byte identity for every file it produces.

Next [rename every token](opaque.py), including punctuation, by a unique
substitute. Share one mapping across the two editions. Preserve the tests for an
entirely alphabetic token and a token beginning with a letter or number.
Preserve equality, positions and boundaries. File order after sorting will
usually change. Restore the original spellings after discovery. Compare all
three main sets of proposed pairs, including the selected positions, learned
links and both rounds of recorded support counts. Spelling-based controls are
outside this comparison.

These tests still supply the boundaries of each passage, the choice of editions
and a shared set of addresses selected during corpus preparation. They check
whether matching needs the editorial order or familiar spellings after those
choices.

## Recount the evidence

Check that deleting nonalphabetic tokens after case folding produces exactly the
projected inputs. [Recalculate](origins.py) the alignment of every selected pair
using the [Python comparison](../../discover/trace.py). Require at least two
distinct uncommon words on each side of the chosen path. Read the unmatched
intervals directly from their two ends to recover pairs of different words.
Exclude spellings found anywhere in both passages. Count each proposed word pair
once per passage pair. Compare the support ratios and repeat the selection of
reciprocal unique maxima after reserving previously chosen partners.

From each independently sorted side take row zero and every 997th row after it,
whether paired or unpaired. Repeat all three rounds. For each sampled query
[score every opposite passage](contest.cpp) without candidate filtering. Each
prefix comparison carries the score and whether it has already matched two
distinct uncommon words on each side. If a unique winner exists, repeat the
complete search in reverse for that winner, preserving the orientation of the
tie rules. Require the same selection or rejection.

[Check the writer's actual training files](margins.py) against the recovered
whole texts in both directions, including multiplicity. Ambiguity in this check
includes any repeated alphabetic projection. A reciprocal selection with such an
endpoint fails the check. Verify that both ways of breaking the second round's
pairings preserve each inventory exactly, displace every recovered pair and give
the same answers for Align, Loose and Pivot. Check the same inventories and
answers between the full reference set and its randomly paired control. Count
accidental wording matches with the reference by multiset intersection.

## Reissue the writing requests

For the main training condition, [shuffle paired training lines](replay.py).
Issue all requests with no target opening in a fresh process, then all requests
with a six-position opening in another. Reverse the requests within each group
and duplicate every 83rd prompt starting at zero. Neither group contains a
longer opening from which the answer could be read. Finally rename every token
in training and in requests, reverse the entire prompt stream so that the
longest openings arrive first, and restore the answers. Compare every output
field in these runs, including the explicit End marker.

Use the [separate vote counter](../../write/checks/replay.hpp) on every 83rd
request in each of the two long groups in original request order and on other
openings at multiples of 509 in the full ledger. Indices start at zero. Add all
exact complete Strong responses that need two distinct new lexical spellings.
After a six-position opening, require at least six real positions remaining.
This last check selects successes after scoring. The independent program gets
only the paired training strings and the selected prompts. Require agreement in
all 13 fields for all sampled requests.

## Compare exact scores and reuse

[Read the complete books again](overlap.py) and [verify](scores.py) every
source, visible prefix, cut, ordering and reference. Require each cut once,
including Start and the last real position. Check the study's two flags for
every request. Use all six original editions in development and those plus the
two new editions at test. Earlier text includes even original training and
development passages dropped when assembling the larger collection.

- For passage overlap look for a shared run of eight alphabetic words in a
  single earlier passage, or the complete target wording when shorter. A hit in
  any edition blocks the address. Use training for development, and both
  training and development for test. Repeat keeping **all** tokens, including
  punctuation, as a separate screen.
- For novelty test the exact next six real tokens against all training rows, the
  complete source and the visible prefix separately. An early End cannot count.
  A new lexical spelling starts with a letter or number and appears in neither
  visible text. Count distinct spellings.

Recount by book the denominators, exact hits, disagreements, gains and losses
for every six-position and complete-ending panel in the
[writing study](../write/interface.md). Check all seven methods in the main
condition and Strong with first, third, shuffle, nearby, oracle and random.
Verify that every emitted token except End was available in the supplied source
or the retained training targets. Count requests requiring a lexical spelling
absent from those targets and both visible texts. Such a request cannot match
exactly under these procedures.

For the first and second discovery rounds, count the gains where the first round
lacked a required spelling and the losses where the second lacked one. Subtract
these from the paired gains and losses to compare on requests for which both had
the required vocabulary. Availability is only a necessary condition. A word in
training may have no usable occurrence at the position under consideration.

Use these extra screens for the same methods and comparisons.

- **Strict six** uses nonempty openings, both passage screens and at least two
  new lexical spellings in the six positions. The exact six must be absent from
  earlier editions, including development at test, and from each visible text.
- **Unseen ending** starts with no opening or exactly six supplied positions.
  Require both passage screens, at least six real positions left and at least
  two new lexical spellings anywhere in the rest. At least one consecutive run
  of six in that ending must be absent from the earlier editions and both
  visible texts. This suffices to rule out copying the complete ending from any
  one of them.
- **Strict ending** requires every such run in the ending to be absent. In both
  ending groups, exact agreement includes End. Smaller reused fragments and
  independent occurrences of individual words remain possible.
