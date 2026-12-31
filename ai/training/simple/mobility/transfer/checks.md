# Measurement details

These details fix the open writer checks before inspecting calibration results.

- Use the first differing Mass to stop credit for consecutive matching
  positions. One exact continuation requires every one of six positions,
  stopping at End if earlier. Report a separate exact count on openings with
  **six real tokens** available, including punctuation. Any six-token answer
  comes from one training paragraph because the winning sites remain aligned
  after each vote.
- On the same input compare the number of right next words gained and lost, how
  many pages saw a net gain or loss, and first interventions per page and per
  distinct proposed exchange. Account for changed answers that simply exchange
  one mistake for another. Compare rounds successively and against Literal on
  **all** prefixes.
- Check the
  [shared overlap screen](../../../corpus/simple/plan.md#overlap-and-rivals).
  The stricter screen also drops a target introduction if any continuous stretch
  of twelve tokens is found in either training edition. Both screens affect
  evaluation only.
- Inspect new placements separately. For a supported proposal call the left
  placement new when the one token just before `Y R` was never observed
  immediately before that entire Collection in either training edition. Use the
  same test for a new right placement, with the one token immediately **after**
  `Y R`. Distinguish when the proposed word is new in that position from when
  the actual word is new. Omit End from these right placement checks. Also
  separate the cases where R is empty.
- Keep the broad comparison with
  [all controls](../plan.md#controls-and-unresolved-questions). Restrict an
  exchange to each value of R separately, or require a lack of strict majority
  among literal first positions, or a lack of any qualifying first-round
  proposal. Compare changed assignments in the published table by rotating
  English ends within bands of both phrase widths, discovery round and floor of
  the base-two logarithm of article count. A bucket of size one is unchanged.
  Keep accidental matches. For the stronger page exclusion test also remove
  donors when their paired training page contains the requested Y anywhere. This
  uses information from the supplied training pairs. The held-out counterpart
  stays outside the writer in every condition.
