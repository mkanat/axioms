# Decisions before the held-out articles

This register separates the tests that arose on development pages from the
held-out comparison. The [original questions](plan.md) preceded the full
development responses. Development includes the first 1,000 pages used in the
small rehearsal. The results support comparisons and the choice of rules. They
do not provide independent confirmation of those choices.

## Which comparisons matter most?

For each paired page compare the complete response to the publisher's row,
including End. The primary comparison uses the
[writer selected on development](../write/breadth/plan.md) and its corresponding
raw control on the **same** questions.

| Task                                 | Selected           | Matched raw            | Main denominator                                           |
| ------------------------------------ | ------------------ | ---------------------- | ---------------------------------------------------------- |
| Whole description from Start         | `linked_positions` | `linked_positions_raw` | All paired pages                                           |
| Continuation from a supplied opening | `tail`             | `tail_raw`             | All paired nonempty openings, including terminal decisions |

Gains minus losses gives the net change. Keep the separate nonterminal panel to
show whether the changes extend past choosing when to stop. Use the other
writers to distinguish effects of wider support, unchanged examples, changed
words, article-specific evidence and word-by-word decision order. Success at the
single next position and success through End answer different questions.

We also ask whether these writers can construct new combinations. Give both the
number of exact recoveries among new targets and the number of exact agreements
among new proposals. Keep the conservative four-source check in
[the protocol](protocol.md), the screen for repeated paragraphs, and the
alphabetic projection motivated by development successes involving dates. For
continuations, examine separately the **remaining** sequence absent in all
sources and at least two real tokens long. A correct answer on an already
complete prefix cannot count as new material.

The [assignment checks](shuffle.py), [position interventions](move/plan.md) and
[reader judgments](reading/plan.md) test different interpretations of exact
agreement. In particular, changing a word in a long row may change its Meaning
or remove the grammatical fit. Interpret the intervention scores as positional
tests on a selected set of cases. They are not estimates of the fraction of
ordinary prose that can safely be altered.

## What was added after seeing development outcomes?

- Long and short forms with differing Masses are examined by a
  [separate writer](../meaning/write/plan.md) with its own selection plan.
  Compare it both conditionally on attempts and unconditionally with the two
  fixed fallback policies. Changing the attempted set can change results.
- Seeing different success rates for new words and swaps motivated the
  [competition comparison](move/competition.md). [Double movement](move/two.md)
  checks simultaneous changes at separate positions, including a reversal of
  their order. The procedures precede observing the new interventions at full
  scale.
- Seeing that initial decisions can persist after re-reading prompted the
  [fixed-choice analysis](resume/mechanism.md) and the comparison with
  replanning columns. Give the one-word schedule first, with intervals two,
  three and six as sensitivity checks. Treat the retrospective upper bound
  strictly as a diagnostic. No rule uses the answer to choose when to ask.
- The [blind reading study](reading/plan.md) has its own register and
  validation. It uses sealed outputs. Reader decisions supply no input to these
  writers.

Keep all held-out comparisons under these names. A different rule finishing
first on the held-out questions would be a new observation. It would not change
which writer is called selected. All panels are descriptive counts on this
source. Several openings can come from one page, the same description can
describe many pages, and different pages can concern related subjects. Retain
paired differences, page signs, distinct forms, repeated label checks and
clear-paragraph sensitivities. No calculation assumes that all openings are
independent replications.

## Release and verification

The small request manifest covers the paragraph-only path, including the
visible-property controls. The design manifest covers the scoring rules,
position interventions and continuation checks. They can be verified without
opening any reserved material. The register was closed after development
selection and fixture testing, before either row of the held-out description
task was released to these checks. The remaining development validation and
publication of results can continue with the fixed programs.

1. Release only the article openings for new whole descriptions.
2. Seal the blank writers' responses before using the publisher descriptions for
   new questions, including the controlled interventions.
3. Issue all ordered prefix requests. Make each decision independently.
4. Use the independently fixed outputs for scoring and the exposure audit. Keep
   original and supplementary ledgers distinct. Record any necessary corrections
   after closure alongside the affected digest.

Run the [reproduction commands](reproduce.md) to verify the manifests and
measurements. They identify generated inputs and paired decisions separately
from the human-readable interpretation.
