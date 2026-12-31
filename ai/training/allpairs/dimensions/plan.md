# What does an extra origin separate?

Read the full prepared WikiText-103 training split. Keep exact whitespace token
Masses. Take each run ending in a standalone period, restarting at a paragraph
boundary or just after the previous period. Exclude the period as a target.
These are reproducible rows, including fragments. Use no linguistic labels.

1. For every token with a target three places later in its row, group by origin
   Mass. Refine by target distance to period, then Start. End immediately after
   the period is a constant shift control.
2. To separate direction and repeated anchors, use rows with at least two
   literal `the` tokens. Take both ±3 from the first where available, excluding
   `the` targets. Start with unsigned distance, then retain sign, period, Start,
   last `the` and all `the` distances in order. Repeat with exactly three
   occurrences to fix multiplicity. Check affine dimension on actual
   coordinates.
3. For each partition count positions distinguishable by these keys, observed
   target Masses per key (sum), and occurrences with a witness in another
   training article for the placement alone and for the same target there.
   Expect more distinctions to cost some corroboration. Compare against direct
   enumeration on miniature inputs. Distinguish observed Mobility from possible
   substitutions and Meaning.
