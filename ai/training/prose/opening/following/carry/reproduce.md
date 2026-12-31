# Repeating the count from the training sites

Run from the repository root after the [two-block study](../reproduce.md),
including its first set of scores. Files added here are in
`tmp/symbols/prose/opening/following/<split>/`. All programs use Python 3.14 and
the standard library. For the development pilot add `--pilot` to each command
involving a split.

```sh
p=ai/training/prose/opening/following/carry
sha256sum -c "$p/design.sha256"
sha256sum -c "$p/recount.sha256"
sha256sum -c "$p/freeze.sha256"
python3 -m unittest ai.training.prose.opening.following.test_replay ai.training.prose.opening.following.carry.test_carry ai.training.prose.opening.following.carry.test_joint
for s in dev test
do
    python3 -m ai.training.prose.opening.following.replay "$s"
    python3 -m ai.training.prose.opening.following.carry.write "$s"
    python3 -m ai.training.prose.opening.following.carry.score "$s"
done
```

## Independent Python recount

[The replay](../replay.py) starts from the stored five-position frame tables and
the original choices of X width and extended flanks B and C. It verifies the
first proposal for each predicted position and width. Within every chosen frame
it visits every indexed site in order. It directly compares the two required
intervals, including sites that do not return. It checks for three distinct
training articles and three distinct spellings of Y among the returning
observations before holding the interior.

For two interiors including their flanks, the greatest number of positions that
can be matched from the ends is the smaller of

- the sum of the independent common prefix and suffix lengths, and
- the length of the shorter string.

The required B and C already match without overlap. If two longer matches would
overlap, we can shorten one or both, keeping B and C, until they just meet. Thus
the above count agrees with direct enumeration. The [tests](../test_replay.py)
compare it with every pair of disjoint end lengths of every pair of binary
strings of length zero through four. Exact matches take priority regardless of
the length comparison.

We enumerate every retained site again. We read its actual paragraph positions
to locate the earliest complete return of Y and compare that position with the
stored training offset. We count whole sequences with negative integers marking
positions of X. This yields the winning vote, ties, first supporter and **all**
supporters. We verify the original scores for length, support, counts of
articles and returns, tied winners, first site, generated words and shifted
continuations in both views. We also recount the selected ballots in fresh live
switches on the primary view. No author-supplied positions after a request are
needed.

This check depends on the completeness of the original training index and the
selected B, C and X. It does not redo the search over competing frames or
rebuild the literal training votes. For those checks see the
[opening fixtures and earlier ledger comparison](../../reproduce.md#small-data-and-earlier-decisions)
and [the checks on generated prefixes](../reproduce.md).

The file `replay` counts observations visited, including repeated visits for
different prompts. `initial_supporters` covers the original proposals.
`supporters` also includes fresh winning live votes. `supporters` in the
**filename** denotes the binary file of initial supporter addresses. Each group
consists of the request number, site count and all site indices as 32-bit
little-endian unsigned integers. This output appears only after the checks
succeed.

## Generating and scoring the additional continuation

[An end-to-end fixture](test_joint.py) exercises both a second live switch and a
failure to restart. Each of three training paragraphs has the same form
`Y alpha beta gamma delta epsilon first Y second third fourth fifth sixth seventh eighth Y ninth tenth`.
Use three different Y of lengths one, two and three. The new prefix ends at
`epsilon`. No later author text exists in this test.

With a new three-position X of `Golden City Road`, the generated block is
`first golden city road second third`. The fresh literal match can use only
`second third`. A new opening vote would need to match at least the final three
positions including `road`, which is absent from training. The restarted writer
supplies the first donor's `red` as the sixth token of the next block. The
same-supporter method supplies `golden` there. With a one- or two-position X the
new alignment can also transfer that return.

[The writer](write.py) reads the earlier generated requests, sealed replies,
original supporting addresses and relevant training paragraphs. No held-out
paragraph files are opened while writing. It checks the existing aligned vote
against a direct count on those same sites and checks the first new return by
two separate substitution procedures. With at least one output position supplied
per new X, at most 30 training positions can be needed to place six new tokens
even when every Y consumes five positions.

`carry.records` stores 43 little-endian unsigned integers per nonterminal case.
The first 13 are named in `Result`. `candidates` counts training supporters with
at least one available Y. `origin` and `literal_origin` are the earliest
training site indices supporting the new winning marked and literal votes
respectively. Offsets h, late, early and every equal six if no markers were
used. `repeated` counts supporters actually placing a second or further Y in the
additional six under the repeated-substitution control. `several` counts the
number of returns in that control's winning reply. Each of the five proposals in
`NAMES` order has six positions padded with zeros.

[Scoring](score.py) verifies all published totals for the existing choices
before reporting. `carry.scores` gives the same counts as
[the original study](../reproduce.md#files). In `carry.pairs`, `both` counts
cases where the two methods generate the entire reply correctly. The other
columns count changes and paired successes. `carry.positions` uses the same
controls as
[the second vote analysis](../reproduce.md#second-votes-and-examples). These
placement counts refer only to full proposals by `carry`.

The `return` panel requires a marker in the new winning reply. `complete`
additionally requires all of X to fit. `restart_complete` uses the earlier
**restarted** writer's proposal of the entire original X. `both_same_position`
requires these two methods to propose that full return at the same offset. Some
panels can be absent when they have no cases. `several_possible` and
`several_chosen` concern only the repeated-substitution control.
