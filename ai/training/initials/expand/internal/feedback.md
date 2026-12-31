# Feed one proposed position back into the reading

This follow-up was designed after the [internal partition](design.md) results
were known. Reuse that exact partition and its saved answers. The question comes
from “A Recursive Process for Learning” in
[Similarity from Symbols](../../../../symbols.md).

The first direction already takes a reading and checks whether its later short
uses in source articles permit a proposed +1. Reverse that check. Given the
current name and one token at +1, keep the reading if there is even one such
source witness. Otherwise require two witnesses for any replacement. Among
eligible names repeat the original passage and offset comparison. If there is no
candidate, keep the first reading.

Use three tokens in separate calculations.

1. **Plain** uses the ordinary short-spelling proposal before checking the
   reading.
2. **Chosen** uses the saved next token after the reading restriction. This is
   the actual loop. Reapply the original forward restriction to the new name and
   check for further changes.
3. **Observed** waits for the author to write one more token before interpreting
   the earlier initials. This is retrospective evidence and cannot count as a
   prefix-only guess.

For each, compare permission at +1 with permission at −1 and with the source
readings cyclically rotated inside the same initials, as in the first
experiment. Include all eligible later cases. Also report the subset where the
actual follower is alphabetic and is no component of any candidate name. This
latter subset is a diagnostic selected at scoring time.

## A prediction before running the check

Under these exact replacement rules, the closed loop can change a name only once
and cannot change the saved next position.

- If the chosen token differs from plain, it already has two witnesses with the
  current reading. The name check must keep that reading.
- If it equals plain and the name changes, the new name must have two witnesses
  for plain. The forward restriction keeps plain. The reverse restriction now
  keeps the new name.
- If neither changes, applying the same deterministic checks again sees
  identical evidence.

Check these equalities on every case. A stable answer can still be a wrong one.
Count corrections and losses in the full name for each direction.
