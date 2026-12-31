# Replay the exchange on the 2023 openings

The archived [plan](plan.md) refers to
[4. Combining the Matrices](../../../../symbols.md#4-combining-the-matrices).
The numbered link here corrects the section shortcut while preserving the
recorded plan and its checksum.

Begin with [the preceding study](../reproduce.md), including the `.one` records
and `.prefix.votes`. We used Python 3.14, standard library, on a little-endian
system. The writer reads the same training tables and stores about 10 MiB per
split under `tmp/symbols/recurrence/interior/returns/`. Allow about 3.5 GiB of
memory for the sequential passes. The calculations on both splits took a few
minutes.

```sh
set -e
a=ai/training/recurrence/interior/returns
t=tmp/symbols/recurrence/interior/returns
mkdir -p "$t"
sha256sum -c "$a/before.sha256"
python3 -m unittest ai.training.recurrence.interior.returns.test_returns
for s in dev test
do
    for pass in write report audit
    do
        python3 -m "ai.training.recurrence.interior.returns.$pass" "$s" > "$t/$s-$pass.txt"
        cmp "$t/$s-$pass.txt" "$a/$s-$pass.txt"
    done
    sha256sum -c "$a/$s.sha256"
done
python3 -m ai.training.recurrence.interior.returns.trace test 13189 50
python3 -m ai.training.recurrence.interior.returns.trace test 2225 31
python3 -m ai.training.recurrence.interior.returns.trace test 150 84
python3 -m ai.training.recurrence.interior.returns.trace test 34469 27
```

[Witness assembly](witnesses.py) reads the earlier requests, suffix widths and
saved decisions, allowing single witnesses too. It recovers up to ten positions
after the earlier opening transfer. [Alignment](alignment.py) indexes all pairs
of equal positions in the two trimmed intervals by signed displacement. At a
proposed source, it counts matching positions on the left using the difference
of the two starts, and on the right using the difference of their ends. The
[writer](write.py) receives no reference answers.
[The independent check](audit.py) enumerates intervals in a different order,
tests their complete spelling restrictions, superimposes the flanks directly,
checks every proposed reply and compares to the earlier Tie responses. After
making the choices it counts opportunities where some placement could have fixed
a miss. [The tests](test_returns.py) include unequal widths, two uses of the
earlier opening, a transfer in the last position, and short repeated intervals.

## Files and denominators

- `.votes` is sparse. It stores every request with at least one admissible
  exchange before the final two-sided check. The first fields give the request
  ordinal, row, cut, retained site and the winning i, u, j, v, h. Here U starts
  at i in J and occupies u positions. V starts at j in J′ and occupies v, and h
  is its position in the earlier proposal. All indices start at zero. The
  following fields count agreements on each side, possible and two-sided
  placements and whether any candidate led to a different answer before
  positional and width tie decisions. Each later field stores one reply.
- In the [reports](test-report.txt) `panel` gives all, two, three and six real
  positions available (all includes End) and pages with a six-token opportunity.
  Hits are first including End, first two, three and six real positions, and
  full through six or earlier End. Then come changes, gains, losses, pages with
  positive net change and pages with negative net change. These five figures are
  given for six tokens and then for the first position. The comparison is Tie
  unless `pair` names both methods. `return-position` uses only changes with six
  real positions left and agreement up to h. It counts these, first positions at
  h correct before and after exchange, times the full U fits and times the reply
  agrees through the entire U.
- `return` is the [primary procedure](plan.md). `open` drops the final
  restriction. `old` prefers preserved displacements first. `position` prefers
  total signed matches and `position_open` also drops the final restriction.
  `single` tries only one-word exchanges. `both` requires both immediate flanks
  inside J. `anchor` requires at least one old displacement. `extra` requires at
  least one agreement beyond the contiguous matches. `closed`, `local` and
  `mass` restrict the candidates before ranking. `shift`, `rotate` and `reflect`
  move the source within J. Such a change may alter a reply whose primary
  exchange was different only beyond the truncation.
- `all` measures all saved requests. `clear` and `unseen` apply the same screens
  as the earlier study. In `changed` and the descriptive panels, count only
  actual changes of surface words between Tie and the primary exchange.
  `neighbors` requires both immediate neighbors to match when measured on the
  **untrimmed** visible and donor prefixes. `different_suffix` excludes the
  selected donor if it matches the entire suffix W. `new_origin` indicates that
  neither of the two old displacements was preserved. `far` requires U to end at
  least twelve positions before the cut.
- `.changes` gives only gains and losses on six real positions, indexed by row
  and cut. [Trace](trace.py) shows the actual placements marked by braces,
  residual intervals in brackets and the alternative answers. Omitting the row
  and cut prints every case in that file.
