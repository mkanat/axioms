# Decisions for the held-out articles

The [sequence](studies.md) distinguishes the first predictions from the
development choices and follow-ups. These decisions and the
[program digests](before.sha256) precede access to the held-out first paragraphs
or short descriptions for this study.

- **Primary.** Compare `repeated` with `shared` on the same paired articles.
  Count exact whole descriptions including End, gains and losses. The same
  retained pages and order must be used. Also compare with `donor`, the
  unchanged short row of the actual winning page after transfer.
- **Continuation.** Give each visible nonempty opening and record both the
  immediate next decision and the entire remainder through End. Keep the final
  cut, score it separately and report nonfinal cuts alone as well. Many cuts
  belong to one article. Count abstentions and limits among the misses.
- **Selected from development.** For blank prompts use `linked_positions`
  compared with `linked_positions_raw`. For supplied openings use `tail`
  compared with `tail_raw`. These are the [fixed choices](breadth/choices.tsv).
  Keep all other original and breadth decisions.
- **Size and iteration.** Repeat the [nested sizes](size.md) and
  [iterative transfers](again/plan.md) including the weaker single-pass
  comparison. Keep both gains and losses when more evidence is available.
- **Direction.** Use [the same candidates](direction/plan.md) to generate from
  either edge. Compare the two one-sided orders with no prescribed length first.
  Keep the controls on length estimation and alternating edges. Assess
  [source availability](support/plan.md) and
  [changes of contributor](direction/handoffs.md) only after writing.
- **Two sources.** Keep [the repair and joining rules](combine/plan.md)
  separate. A single complete correct `exclusive` reply with a successful
  independent check is evidence that the combined procedure can do something
  unavailable to any one of its retained pages even under arbitrary disjoint
  permitted moves. It is evidence within the tested bounds. Also count these
  matches among unseen targets. Estimate the cost of using this rule on
  **every** eligible prompt by gains and losses versus the initial selection.
  Preserve the initial answer on ineligible prompts for that comparison.

The supplementary two-source program has passed its invented cases and the small
rehearsal. Its full development check and the independent inventory of the
directional output are scheduled after this freeze. They cannot alter the
selected rules. Any implementation correction needed before release must be
recorded separately.

## Separation of files

Issue and seal the blank outputs for all studies on the supplied first
paragraphs alone. Include all supplied articles. Do not request visible
description openings until all blank ledgers are sealed. Issue and seal all the
opening continuations before scoring. The scoring scripts read true short
descriptions. The writers read just the training index and individual requests.
Rerun shuffled subsets against their original ledgers and retain the
[separate position checks](verify/README.md).

The checked-in digest file includes the implementation, tests, plans, choice
table and the manifests of the earlier design and audits. The text and result
tables reporting what happened are outside that record. Changes to the
documentation after these decisions do not change the recorded programs. The
[reproduction instructions](reproduce.md) give the commands.
