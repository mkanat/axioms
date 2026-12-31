# Mechanical completion of the revision test

2026-12-31 UTC. The checkpoint recorded 77 passing tests. The original,
development, training, witnesses and offsets SHA-256 manifests passed. The
issued packet manifests passed before the ballot check and again before sealing
the forecasts. [test.sha256](test.sha256) binds the existing questions and keys,
completed forecasts and both ballot files. It was written and checked at
16:21:48 UTC before any scoring or label join. The independent replay and
destination counts were also hashed before comparison.

## Input and comparison counts

| Check                                                      |                                                         Exact count |
| ---------------------------------------------------------- | ------------------------------------------------------------------: |
| Primary writing queries and answers                        |                                                         24,598 each |
| Assignment queries and predictions across all panels       |                                                          3,774 each |
| Strict two-position assignment pairs                       |                                                                 503 |
| Transfer queries and placements across all panels          |                                                         33,054 each |
| Witness decisions                                          |                                                              24,598 |
| Matched witness pairs                                      |                                                128 fixed, 76 unique |
| Witness audit                                              |               512 reconstructed disagreements, 20 reconciled groups |
| Primary reading comparisons                                |                                         224 (128 arcs, 96 pathways) |
| Primary returned packet responses and validated votes      |                                             32 responses, 896 votes |
| Offset reading comparisons                                 |                             331 (128 position, 75 other, 128 joint) |
| Offset returned packet responses and validated votes       |                                           48 responses, 1,324 votes |
| Offset ordinary-position forecast rows                     | 12,888 across 2,148 contests (390 position, 288 other, 1,470 joint) |
| Offset ordinary-position test use rows                     |                                                             102,540 |
| Offset evaluable comparisons per method in the `all` scope |                                390 position, 287 other, 1,469 joint |
| Independent writer replay                                  |                     4,096 queries, 155,648 fields, zero differences |
| Reference displays with unambiguous targets                |                                     48,664 development, 48,416 test |
| Independent direct reference checks                        |                     8 open rows, 10 paired-choice rows, all matched |
| Independent indirect reference checks                      |                     8 open rows, 10 paired-choice rows, all matched |

The primary and offset packet audits ran before the checkpoint. The parser
validated the archived copies of the ballots against the original packet order.
There were zero reissues. The original packet text, keys and per-term audit
records remain in the ignored workspace at `tmp/symbols/revisions/meaning`.

## Training audits

All three independent passes completed on development and training inventories.

| Inventory and role   | Links reconstructed | Usage records checked | Directed supports checked | Decision rows checked |
| -------------------- | ------------------: | --------------------: | ------------------------: | --------------------: |
| Development arcs     |              16,063 |                16,063 |                    32,126 |                30,541 |
| Development pathways |               3,370 |                 3,370 |                     6,740 |                 1,173 |
| Training arcs        |             882,181 |               882,181 |                 1,764,362 |             1,105,768 |
| Training pathways    |             792,025 |               792,025 |                 1,584,050 |               100,510 |

The usage pass checked 511,112 development and 21,098,294 training ordinary
samples. The test forecast, replay and reference-audit checksums passed again at
16:35:22 UTC.

## Archive

| File                                                                  | Lines including headers |
| --------------------------------------------------------------------- | ----------------------: |
| [Writing](results/test.writing.txt)                                   |                     958 |
| [Assignment](results/test.assignment.txt)                             |                   1,201 |
| [Transfer](results/test.transfer.txt)                                 |                   3,025 |
| [Direct destination comparisons](results/test.arcs.choices.txt)       |                     421 |
| [Direct destination open choices](results/test.arcs.open.txt)         |                      85 |
| [Indirect destination comparisons](results/test.pathways.choices.txt) |                     301 |
| [Indirect destination open choices](results/test.pathways.open.txt)   |                      61 |
| [Witness comparison](witnesses/test.txt)                              |                     254 |
| [Primary reading results](test.readings.txt)                          |                     234 |
| [Offset ordinary-position results](offsets/test.txt)                  |                     145 |
| [Offset reading results](offsets/test.readings.txt)                   |                     416 |

The saved reader responses are in [ballots.txt](ballots.txt) and
[offsets/ballots.txt](offsets/ballots.txt).

## Scope

Previously completed extraction, training, development checks, dictionary
scoring and dictionary reconstruction were reused. Existing questions, panels,
packet audits and offset test positions were reused. The registered editorial
reference comparison uses test labels and a development display inventory for
the fresh subset. A separate `score dev` run was skipped. Rehearsal and test
suite commands were not repeated. The existing READMEs were left unchanged.

Execution records are in `tmp/symbols/revisions/meaning/resume.log`,
`pipeline.primary` and `pipeline.secondary` in that directory, and
`{dev,train}/training-audit.{links,usage,choices}.log`. The corresponding
independent SHA-256 records are `verify/test-4096.sha256` and
`recheck/test-destinations.sha256`.
