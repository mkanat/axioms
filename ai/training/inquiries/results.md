# Internal development counts

The [shared scoring protocol](schema.md) uses 13,618 requests, including 8,950
with a recorded answer and 4,668 without one. The answer counts below use all
8,950 supported requests and include abstentions as misses. The issued manifests
were verified before scoring Positions and Respond. An independent recount
checked exact and folded counts and paired differences against the tables for
all four answer studies. The common reader checks that identical visible prompts
received identical replies and retains each request in the denominator.

| Study and plan                   | Main method vs. comparison  | Whole-answer counts   | Paired gains / losses | Aggregate files                                                                                                                                                                                 |
| -------------------------------- | --------------------------- | --------------------- | --------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Positions](positions/plan.md)   | `combined` vs. `signed`     | Folded 1,572 vs. 342  | 1,368 / 138           | [Outcomes](positions/results/dev/outcomes.tsv), [pairs](positions/results/dev/pairs.tsv), [checksums](positions/results/dev/SHA256SUMS)                                                         |
| [Respond](respond/plan.md)       | `place` vs. `single`        | Exact 106 vs. 83      | 23 / 0                | [Outcomes](respond/results/dev/outcomes.tsv), [pairs](respond/results/dev/pairs.tsv), [checksums](respond/results/dev/SHA256SUMS)                                                               |
| [Move](move/plan.md)             | `cross` vs. `same`          | Folded 362 vs. 305    | 99 / 42               | [Outcomes](move/results/dev/outcomes.tsv), [pairs](move/results/dev/pairs.tsv), [checksums](move/results/dev/SHA256SUMS)                                                                        |
| [Reciprocal](reciprocal/plan.md) | `reciprocal` vs. `original` | Exact 1,469 vs. 1,570 | 230 / 331             | [Outcomes](reciprocal/results/dev/outcomes.tsv), [pairs](reciprocal/results/dev/pairs.tsv), [conditions](reciprocal/results/dev/conditions.tsv), [checksums](reciprocal/results/dev/SHA256SUMS) |

[Silence](silence/plan.md) uses a separate primary comparison on 2,071
within-passage pairs matched on absent and retained-absent positions. The
`conflict` gate passed only the supported request on 366 pairs, only the
unsupported request on 283, both on 1,092 and neither on 330.
[Permissions](silence/results/dev/permissions.tsv),
[pair comparisons](silence/results/dev/comparisons.tsv),
[refusal balance](silence/results/dev/balance.tsv),
[checksums](silence/results/dev/SHA256SUMS).

Applying the sealed `conflict` permissions to the verified, ordered Positions
`combined` replies changed exact answers from 1,570 to 1,086 of 8,950 supported
requests and correct rejections from 0 to 1,654 of 4,668 unsupported requests.
The unfiltered writer answered all 4,668 unsupported requests. Exact answers
plus correct rejections changed from 1,570 to 2,740 of 13,618 total requests.
[Filtered and unfiltered counts](silence/results/dev/positions-conflict.tsv),
[checksums](silence/results/dev/SHA256SUMS).

## Pending

- Positions and Move have development answer counts. The plans call for
  additional placement checks, comparisons within jointly issued or changed
  replies where specified, and later-split evaluation under the release
  protocol.
- Respond still needs its separate short-reply issuance and scoring and masked
  statement readings.
- Reciprocal still needs the separate backward trial.
- Reserve and final evaluations remain pending. See the
  [checkpoint](CHECKPOINT.md) for commands and artifacts.
