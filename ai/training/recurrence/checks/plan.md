# Follow-up checks before the recurrence test

Development decisions have already been inspected. Hold the set of writing
positions, the selected X, the chosen B and C and the suffix width fixed at each
cut. The [paper](../../../symbols.md) records occurrences in columns. We want to
know whether repeated occurrences **within a single training page** or arbitrary
choices between equally supported continuations explain a difference.

1. Reproduce all ordinary witness counts and winning continuations.
   Independently enumerate training occurrences for the original Move choice and
   for the whole suffix continuation. Use each writer's own eligible training
   positions.
2. Repeat voting with only the first eligible occurrence per training page,
   separately for each of these two writers. If one occurrence has multiple
   opening widths, take the narrowest on a tie. Also try the opposite cap,
   keeping the last per page and the widest at a shared position. The original
   eligibility and alignment extension remain fixed.
3. Restore all votes and change each writer's tie choice from earliest
   occurrence to latest occurrence. Report whether both votes were unambiguous
   in the original comparison as a separate group. A suffix tie counts whenever
   more than one Collection shares the largest support. For Move use a tie
   between Collections **before** spelling out the positions of X.
4. In each of the four conditions above, try Move only when the selected
   Collection contains a return and has at least two votes. In every other case
   take that condition's own whole suffix answer. Compare to the same suffix
   answer on exactly the same prompts. Count gains and losses, total correct,
   changed decisions and page comparisons. The main comparison requires six real
   tokens following the prompt. Check exact agreement through a single early End
   separately.

A second diagnostic asks whether a selected group of repeating positions can
supply three distinct training pages and three distinct opening Collections
**simultaneously**. The writer asks those questions separately. This is a test
of how its evidence should be described and changes no proposed answer.

These choices followed inspection of development outputs. No test results from
the recurrence study were available when they were chosen.
