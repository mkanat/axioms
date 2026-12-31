# Independent check of transferred positions

The [planned comparison](../plan.md) uses a difference in two aligned endings. A
visible X takes the place of a training Y at distance d from the opening. A
later return of Y suggests a place to try X. This audit checks the decisions and
the corresponding
[Mobility observations](../../../../../symbols.md#alignment-by-mobility).

## How the check works

[The raw replay](replay.py) reads the pilot's training and development
paragraphs and original training article IDs. It rebuilds all placements with
the [one-difference audit](../../gap/check/), retains the longest placements
preserving the last visible Mass, and takes every occurrence as one vote.

[Python](votes.py) represents a later Y with **−d**, distinct from a spelling ID
and from End. A tie goes to the earliest relevant occurrence in training. The
same X spelling at two distances can therefore give two different marked
replies. We count each full reply and, separately, filter the votes by one
column at a time. We also elect the two original replies with all marks removed.

For each marked winner the check rebuilds all 23 evidence fields. These include
the previous visible position, the distinct visible Mass with nearest training
frequency and the original source and its own return positions. The accepted
rule requires a pair of sites from **different articles with different Ys**,
sharing d and every marked column. We test actual pairs as well as the distinct
article and Y sets. A separate count requires identical marked replies.

For every accepted assignment [the witness check](proof.py) compares the
proposed words with every training occurrence of their rarest adjacent pair,
stopping on a complete match of six. Short replies through End are separate. For
each mark in zero-based column j it also searches occurrences of X for a second
X exactly d+j positions later in the **same paragraph**. It verifies every
positive witness address and requires exhaustive absence where no observation
was recorded.

[A generated fixture](fixture.py) supplies Python ballots to fresh builds of the
exchange writer and witness checker. It includes identical visible spellings at
different addresses, repeated returns, unfamiliar recipients, a 42-position
alignment, a known return at distance 36 and a transferred six with a positive
training witness. The latter checks a branch missing from the natural pilot.

## Pilot results

All 75,452 openings agreed, including absences and all primary replies. The
counts below describe the proposals before checking the author's words. The two
columns can include the same opening.

| Pilot check                                     | Column | Whole |
| ----------------------------------------------- | -----: | ----: |
| Marked winners                                  |     84 |   724 |
| Multiple placements in the vote                 |     41 |   387 |
| Tied leading count                              |     13 |   248 |
| Changed winning site after marking              |      6 |    10 |
| Multiple returns in the winning reply           |     12 |    40 |
| Matching placements across articles             |     23 |   194 |
| Across articles and Ys, accepted                |     11 |    69 |
| Also identical full marked reply                |      8 |    50 |
| Accepted with unfamiliar X                      |      0 |     5 |
| Accepted with any new displacement              |      7 |    42 |
| Accepted with familiar X and a new displacement |      7 |    37 |
| Accepted ending before six real positions       |      3 |    10 |
| Accepted complete sixes absent from training    |      8 |    59 |

The 11 and 69 accepted assignments required 13 and 73 position checks
respectively, since X can return several times. Of these, 9 and 46 displacements
were new. A new displacement is a statement about recorded positions in the
training paragraphs. It establishes neither accuracy nor equality of Meaning.

[The numeric reader](sample.py) reproduced the entire pilot again using the
shared training postings and paragraph tables. For development the reader uses
the systematic sample in the [gap audit](../../gap/check/). It supplements this
with up to 1,024 offers and 2,048 accepted records per mode, taking the middle
record in each equal-sized segment of each file. Repeated request numbers are
checked once. The additional cases deliberately emphasize rare transfers, so
these totals measure audit coverage.

## Checking the pilot comparisons

[The paired score replay](score.py) checks the filed proposals against the raw
authors' words and [recomputed literal votes](../../gap/check/panels.py). It
reproduced all 83 groups, including page signs, largest page effects, matched
controls and exposure screens. It marks a page's first accepted and first
changed assignment before checking whether the author supplied a complete six.
The pilot's separate stronger literal and return controls use the ordinary
literal fallback.

On the accepted openings the marked vote matched 8 of 11 first positions and 22
of 54 eligible sixes. Taking the original winning training occurrence and
applying the substitution **after** the vote matched 9 of 11 and 22 of 54. The
distinction matters. This small rehearsal offers no evidence that re-electing
the source after marking helped. All 22 exact sixes came from seven articles,
and none of those sixes consisted entirely of alphabetic Masses.

## Reproduction

Use the pilot and C++ environment from the [gap audit](../../gap/check/). The
commands run from the repository root. The raw check reconstructs the ballots
without the numeric position index.

```sh
python3 -m unittest ai.training.prose.joint.exchange.check.test_exchange
python3 -m ai.training.prose.joint.exchange.check.fixture
sha256sum -c ai/training/prose/joint/exchange/before.sha256
python3 -m ai.training.prose.joint.exchange.run write dev --pilot
python3 -m ai.training.prose.joint.exchange.run prove dev --pilot
python3 -m ai.training.prose.joint.exchange.run report dev --pilot
sha256sum -c ai/training/prose/joint/exchange/check/pilot.sha256
python3 -m ai.training.prose.joint.exchange.check.replay
python3 -m ai.training.prose.joint.exchange.check.sample pilot
python3 -m ai.training.prose.joint.exchange.check.score
```

After the corresponding development files are available, repeat the numeric
audit from the repository root.

```sh
python3 -m ai.training.prose.joint.exchange.check.sample dev
```
