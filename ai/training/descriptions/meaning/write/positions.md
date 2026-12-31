# What moved, exactly?

The [writing plan](plan.md) asks whether a learned change can locate another
Mass. A word might land at the right absolute position even though the writer
placed the learned partner somewhere else. It might simply be a common word in
the paragraph. These checks ask what happened at each end of the move.

This supplement follows an independent source review and the rehearsal. The full
discovery had already started. The writing trials on separate articles had yet
to run. All checks use the same primary replies and the same unchanged controls
from the plan. They supply no new knowledge to any writer.

## Positions in the two rows

Suppose the example moved a Mass from two places before X in the paragraph to
one place after Y in the description. Let X and Y begin at positions i and q
respectively. If Y has two words, the latter position is q + 2. The
[transport check](transport.py) compares the proposed word there with the
released continuation. It asks four additional questions.

1. Do **both** the whole interval Y at q and the moved word at its new position
   match the author's words? Compare this with retaining the example's original
   word next to the very same Y.
2. On opportunities with a different alphabetic word at the opposite signed
   distance in the paragraph, how often would that word have been right instead?
   Report the joint counts with Y as well. The [opposite writer](select.hpp)
   keeps its original proposal when no such word exists. In this check the
   unavailable cases are excluded for both answers.
3. If Y was correctly placed and two positions at opposite equal distances exist
   in the _unrevealed_ short text, on which side did the proposed word occur?
   Repetitions can score on both sides.
4. Had discovery ever seen this arrangement for this exact X and Y? Count the
   distances from the common Mass to X and Y in discovery. The two signs must
   both be **reversed** to use X and Y as the origins for a new move. Take
   arrangements outside the original search range separately.

Use only actual changes after the prompt's cut. There can be several changes per
answer. Separate cases with Y entirely in the future, already visible or
partially revealed. For a visible Y the joint test has less to establish. The
[interval check](effects.py) measures Y itself only when the whole interval
remains to be written. It tries X at the same position, or Y′ when using a
different partnership. Here equal width compares the lengths of the **two
alternatives at that position**. The separate counts of agreement in both widths
compare X with X′ and Y with Y′.

## Preserving opportunities

The [contrast check](contrast.py) makes one change at a time in a whole
description written from Start. Keep every other emitted word fixed. Try each of
these alternative sources for the moved Mass.

| Alternative                        | Eligibility                                                                                                                                                      |
| ---------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Other position                     | Any alphabetic word within eight places of X in the same paragraph                                                                                               |
| Same side                          | Also keep the sign of the displacement                                                                                                                           |
| Similar frequency                  | As for other position. The two words appeared in numbers of discovery paragraphs differing by at most a factor of two. If either count is zero both must be zero |
| Similar frequency on the same side | Both of these restrictions                                                                                                                                       |
| Other article                      | Any other actual move with the same partnership X and Y, and the same pair of signed offsets                                                                     |
| Other article and same text        | Also require the rest of the emitted description, including lengths on each side of the changed site, to be identical                                            |

Remove alternatives that would give exactly the original word back. Restrict
both original and alternative to cases with at least one alternative left. Give
each such case equal weight. Within it, give every eligible position or other
article equal weight. Summing these fractions gives the expected number of hits,
without drawing a sample. Count success both at the changed word alone and
through the End of the whole proposed text. A complete reply with two moves
supplies two separate opportunities for this check.

The words used in the comparison come from the visible paragraphs or from
already issued answers. Their frequencies use the discovery articles A, B and C.
The released answers determine only whether each option succeeded and whether
the reference text was familiar. The other-article check does not describe a
rule for writing in isolation.

## Clarifications from the rehearsal

- [Placing and varying](tally.hpp) require evidence of different prior spellings
  only for changes in the **remaining** words. An opening with already changed
  positions cannot alone qualify a continuation for placing. The
  [tests](test_write.py) include a change in the opening with no known variation
  followed by a change with known variation in the continuation.
- The 32-position storage limit also applies to the answer made by changing
  partnerships. Count overlong replacements as unavailable and report their
  number. An overlong intervention keeps the primary answer.
- When a second pair also points to the first, the same two intervals can be
  reached in either direction. The [placement check](placements.py) keeps
  directed offers, separate counts of distinct articles and a count using just
  the right-hand source interval first for exact mutual predictions. When the
  two intervals point to one another but disagree on the order of the answer,
  the two offered texts can differ.
- On the small rehearsal the vocabulary numbered all development words including
  the prompt articles. Its unknown-word figures are therefore unusable. The full
  trials number the training vocabulary first. Only a Mass outside **all**
  training vocabulary, prose and descriptions, is called unknown. Within a new
  answer, only a moved Mass with that spelling counts as an unknown move.
- Full-target novelty is measured against earlier short descriptions. If a whole
  answer from Start is identical to an earlier example, it cannot recover an
  unseen reference. Copied descriptions thus give a structural zero for that
  particular measure. Use generative alternatives for evidence about signed
  movement on this subset. A terminal prompt already reveals the description.
  Report nonterminal continuation separately.
- Earlier election controls such as anywhere and joined vary the inventory. All
  final writers still use the same positional gate and comparisons.
- [Coverage](select.hpp) counts unseen opportunities, encounters with no
  examples, failures to find a matching opening and replies, as well as the
  number of partnerships and their examples never encountered. The
  [overall count](score.py) includes issued answers on prompts with no released
  short description. Those issues have no exact comparison.
- [Verification](verify.py) independently recovers the selected words from the
  original example article and visible prompt. It checks enrollment, outside
  contacts, signed positions, unseen spellings, agreement with the entire
  opening, the complete future and the prompt order. It verifies the chosen path
  and does not repeat the search over losing candidates.
