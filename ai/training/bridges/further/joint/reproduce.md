# Reproduce the comparison with several origins

Start from the repository root. Prepare the
[same Tatoeba and PG-19 sources](../../../corpus/README.md) used for the
[earlier study](../../README.md#reproduce). Run the
[previous pass](../README.md#trace-and-reproduce) through
`ai.training.bridges.further.confirm --confirm` if those tables and counters are
not already present. That also prepares the separate B index, local frames and D
and E boundaries. These scripts import the observation reader from
[longer rows](../longer/rows.py) without requiring its experiment to run.

The additional data use about 150 MiB under
`tmp/symbols/bridges/further/joint/`. Allow several minutes for local scans. The
counters use the earlier native four-byte format. The checksums here were made
on a little-endian machine.

## Select, ask and check

Run the following commands with Python 3.12 or later. The three checksum files
cover the [plan](plan.md), implementations at the selection steps, and generated
files. They allow a repeat run to check the same comparisons, forecasts and
displays.

```sh
python3 -m ai.training.bridges.further.joint.align
sha256sum -c ai/training/bridges/further/joint/groups.sha256
python3 -m ai.training.bridges.further.joint.propose
sha256sum -c ai/training/bridges/further/joint/offers.sha256
python3 -m ai.training.bridges.further.joint.reading --prepare
sha256sum -c ai/training/bridges/further/joint/reading.sha256
python3 -m ai.training.bridges.further.joint.reading
python3 -m ai.training.bridges.further.joint.confirm
python3 -m ai.training.bridges.further.joint.results
python3 -m ai.training.bridges.further.joint.checks
```

[Reading](reading.py) regenerates the masked passages and checks every content
identifier in the [saved judgments](ratings.tsv). No new readers or service are
needed. Each row of the saved file has one identifier for a pair of passages
followed by the two readers' codes in
[the specified order](../reading.md#instructions-to-readers). In the original
reading we used one fresh session per file, 48 for each panel. The two readers
of a pair saw its passages in reverse orders.

[Confirmation](confirm.py) reads all three possible recipients for every offer.
It first checks the absence of the position in A and B and the single donor's
count, number of books and earliest position in D. It then looks up the
positions in E. The same method thus records failures and successes.
[Results](results.py) reports the comparisons across all panels.
[Checks](checks.py) reports the specific exchanges, narrower subsets and 1,000
alternate assignments. Its slash-separated counts are total triples, triples
with any offers, offers per side, confirmed proposals and confirmed rivals. For
the reading measures each triple contributes one possible judgment per side,
counting missing displays as zero.

## Follow individual paths

The [trace](trace.py) uses zero-based group numbers within each disjoint panel.
`many` is the panel with three or more opportunities and is the default. `two`,
`many-strict` and `two-strict` are separate selections. Use `--sign -1` to check
preceding positions.

```sh
python3 -m ai.training.bridges.further.joint.trace 21
python3 -m ai.training.bridges.further.joint.trace 8 --panel many-strict
python3 -m ai.training.bridges.further.joint.trace 67
python3 -m ai.training.bridges.further.joint.trace 181
python3 -m ai.training.bridges.further.joint.trace 2
python3 -m ai.training.bridges.further.joint.trace 292
python3 -m ai.training.bridges.further.joint.trace 99
python3 -m ai.training.bridges.further.joint.trace 267
python3 -m ai.training.bridges.further.joint.trace 44
python3 -m ai.training.bridges.further.joint.trace 213
python3 -m ai.training.bridges.further.joint.trace 623 --panel two
python3 -m ai.training.bridges.further.joint.trace 742 --panel two
```

For every exchange the output gives the
[original utterances and contributors](sources.md), signed counts by B book and
one reserved B passage per word. Then it checks for any shared immediate frame
in A or B, shows the two D readings where available and compares D offers in
both directions against E. The book IDs and offsets identify actual token
positions. Matched offers count in the reverse comparison. The other offers are
visible too. For following positions on the two main panels, `collection` and
`change` give generated sequences, their exact E counts at each length and a
witness of the longest match where one exists.

## Reproduce the follow-ups

We wrote the [next-word and repetition plan](continuation.md) after the initial
confirmation counts, then the [longer continuation plan](phrase.md) after seeing
the first-word results. The separate checksum covers these two plans. See the
[continuation report](writing.md) and
[repetition checks](controls.md#are-two-books-really-two-different-examples).
The subsequent [exposure check](exposure.md) uses the same offers on exactly
matched counts in E.

```sh
sha256sum -c ai/training/bridges/further/joint/checks.sha256
python3 -m ai.training.bridges.further.joint.continuation --prepare
python3 -m ai.training.bridges.further.joint.windows
python3 -m ai.training.bridges.further.joint.phrase
sha256sum -c ai/training/bridges/further/joint/exposure.sha256
python3 -m ai.training.bridges.further.joint.exposure
python3 -m unittest ai.training.bridges.further.joint.test_joint
```

`continuation` prints twice the credit for the B comparison under
`neighbors_twice` so that each tied choice contributes an integer. Divide by two
for the table. In `phrase`, the two donors have indices 0 and 1. The `paired`
counts require both donors to supply that length. Exact hits use every
occurrence, including repetitions within one book.

## What we independently checked

A separate agent reconstructed the selection, book constraints, comparisons and
outcomes using local verification scripts. It checked the original assignments
and the 24,699 B positions involved before disjoint selection. Requiring
distinct books rejected one otherwise eligible triple. Three positions involving
`chesnel` had only two available books between them.

The check recovered all 1,348 distinct triples, 25,612 assignment choices,
24,310 offers and the counts and witnesses of 139,472 requested signed positions
in E, including zero counts. The agent also checked every displayed passage,
packet assignment, order reversal and all 5,122 responses. It reproduced the
reported totals and the assignment, repetition and exposure checks. A separate
stream over 55,290,271 positions across the union of anchors confirmed the exact
continuations, including both three-token matches. The panels overlap, so this
total is smaller than their summed exposures.

The scripts above are the maintained reproducer. The independent check used
separate temporary code and the same corpus. It verifies implementation and
counting. It cannot resolve the subjective judgments or provide a new sample of
English.
