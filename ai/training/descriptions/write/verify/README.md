# Reconstructing the writer's decisions

[Similarity from Symbols](../../../../symbols.md) uses a change of origin to
line up repeated Collections. In [this experiment](../plan.md) it matters
exactly which positions are counted. A replacement at one position may have a
different width, move several later positions and alter whether an exchange in
the other direction recovers the original. We checked the implementation by
constructing the same decisions independently.

## Direct search

For the [planned sample](plan.md), [search.cpp](search.cpp) enumerates the
physical positions in the long training rows. It stores the possible runs in the
supplied paragraphs, walks them from each training position, then finds the
physical witnesses of the required widths. It never reads the writer's position
index. A unit test compares the search with a nested loop over every pair of
starts.

[positions.py](positions.py) groups visible spans by their two immediate
neighbors. It measures agreement beyond them and checks overlaps separately in
the new paragraph, the old paragraph and its short description. It applies the
replacements from right to left. To check reversibility, the same operation with
the paragraphs exchanged must restore the whole prior description.

[descriptions.cpp](descriptions.cpp) recomputes paragraph and description
presence counts from the physical training rows. It checks complete description
counts and directly enumerates visible descriptions, literal prefixes and
literal endings. [votes.py](votes.py) rebuilds the
[29 blank and 12 prefix decisions](../decisions.md) including End, limit and
pass. The only code importing the writer is the synthetic test that supplies its
outputs for comparison.

| Direct search                 | Paragraphs | Prefixes | Candidate positions | Retained pages across requests | Placements | Replies |
| ----------------------------- | ---------: | -------: | ------------------: | -----------------------------: | ---------: | ------: |
| [Pilot](pilot.txt)            |      1,000 |    3,423 |             224,994 |                         68,590 |      5,005 |  70,076 |
| [Development](sample-dev.txt) |        407 |    2,015 |              73,334 |                         30,671 |      4,107 |  35,983 |

Every retained position, placement, reversal flag and reply agreed. A reply
means one proposed remainder together with its terminal state. Candidate
positions count occurrences after applying the writer's sampling limits and
before reducing them to one per training page. A page contributing to several
paragraphs counts again each time. Of the 407 development paragraphs, 279 were
periodically selected and 128 added for differences between the moved and
unchanged writers. The proportion changed here cannot estimate its population
rate.

## Broader checks

[Additional checks](coverage.md) after the pilot use the same training rows.
[raw.py](raw.py) reconstructs the spelling at every position and checks the row
boundaries. In the [pilot](raw-pilot.txt), 59,321 of the first 75,000 article
pairs supplied both sides. The [full training check](raw.txt) recovered
324,281,159 paragraph Masses and 32,321,628 description Masses in 6,263,048
eligible pairs out of 7,024,915 articles. It checked all 3,937,334 distinct
nonempty spellings. [full.py](full.py) also checks every retained alignment,
recomputes every movement and reconstructs every issued reply. The
[pilot replay](all-pilot.txt) matches the direct count.

| Complete replay            | Paragraphs | Prefixes | Retained pages across requests | Changed proposals | Placements |   Replies |
| -------------------------- | ---------: | -------: | -----------------------------: | ----------------: | ---------: | --------: |
| [Pilot](all-pilot.txt)     |      1,000 |    3,423 |                         68,590 |             4,833 |      5,005 |    70,076 |
| [Development](all-dev.txt) |     71,624 |  330,214 |                      5,127,840 |           466,653 |    488,153 | 6,039,664 |

Every recomputed field agreed, including the 21 blank development paragraphs
with no source, 21,132 proposals containing several placements and 236,263
placements of unequal widths. The replay also checked the 12,018 unsuccessful
returns. It includes 2,077,096 blank and 3,962,568 prefix decisions on
development.

The broader replay takes selection as given. A [separate check](sites.md) added
after the development sample validates the sorted position tables and searches
them again by a different algorithm for every paragraph. In the
[pilot](sites-pilot.txt) both methods found the same 224,994 candidate positions
and 68,590 retained positions. The programs share the same rules, sampling
limits and source data. Agreement cannot establish truth or equivalence in
Meaning.

## What a successful return tells us

Each exchange accepted by the writer always has a valid inverse. The
[argument and a counterexample](coordinates.md) distinguish recovering words
from recovering the particular positions that gave rise to them. Our follow-up
comparison asks how often the independently selected exchanges recover exactly
those positions. See [the return counts](returns.md).

## Broader votes selected on development

A [supplement](breadth.md) after the original audit reuses the physical search
and reconstructs every broader vote. This includes the selected blank rule
`linked_positions` and prefix rule `tail`, each alongside its unchanged control.
The [pilot](breadth-pilot.txt) matched 26,000 blank and 116,382 prefix replies
across the 26 blank and 34 prefix rules. It also matched every supporter count.
A matching ending supplied a fallback for 538 prefix requests after no exact
prefix match. The alternative using a possible last exchange supplied 126. These
sets can overlap.

## Reproduction

Run from the repository root on a little-endian host with Python 3.12 or later
and a C++20 compiler. The [audit manifest](before.sha256) records the checks and
their plans before opening held-out requests. The tests create a small synthetic
experiment in a temporary directory. They include a deliberate alteration to a
reversal flag, an early anchor stop, a duplicate vocabulary entry and a
placement whose final position depends on an earlier exchange of unequal widths.
During development this fixture caught a verifier error that treated the
paragraph as a supplied description prefix in one branch. It was corrected
before running the pilot.

```sh
sha256sum -c ai/training/descriptions/write/verify/before.sha256
sha256sum -c ai/training/descriptions/write/verify/additional.sha256
python3 -m unittest ai.training.descriptions.write.verify.test_verify
python3 -m unittest ai.training.descriptions.write.verify.test_breadth
```

For the corpus checks first generate the
[paired training rows](../../../corpus/descriptions/) and the writer's index,
requests, evidence and issued replies. The commands below compile the
independent scans in temporary directories beneath
`tmp/symbols/descriptions/write/verify/`. The scans use one worker. They never
open the reference descriptions of development or test articles. Nonempty
prefixes come only from the requests already issued to the writer.

```sh
python3 -m ai.training.descriptions.write.verify.run dev --pilot
python3 -m ai.training.descriptions.write.verify.raw --pilot
python3 -m ai.training.descriptions.write.verify.full dev --pilot
python3 -m ai.training.descriptions.write.verify.indexed dev --pilot
python3 -m ai.training.descriptions.write.verify.coordinates dev --pilot
python3 -m ai.training.descriptions.write.verify.breadth dev --pilot
python3 -m ai.training.descriptions.write.verify.raw
python3 -m ai.training.descriptions.write.verify.run dev
python3 -m ai.training.descriptions.write.verify.full dev
python3 -m ai.training.descriptions.write.verify.indexed dev
python3 -m ai.training.descriptions.write.verify.coordinates dev
python3 -m ai.training.descriptions.write.verify.breadth dev
sha256sum -c ai/training/descriptions/write/verify/answers.sha256
```
