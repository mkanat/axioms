# Plan fixed after development

This is a follow-up to the [space recovery](../wordspaces/stream.md) and
[exchange](../rephrase/methods.md) experiments. We designed it on the
development split. The segmentation study had already measured test cut
accuracy. No held-out link or correct division enters any prediction based on
inferred cuts. Before scoring test rewrites, keep all settings below fixed and
write one answer per method per row, including abstentions.

## Questions

1. **What survives erasing the spaces?** Compare the whole-interval exchange
   rate on inferred cuts to supplied cuts, reversed inferred lengths, and fixed
   widths three, four and five. Primary comparisons use both exact letters and
   exact words on direct links whose original changed spans are each one to
   three words. Repeat on all links and on stricter spelling subsets. Keep
   indirect evidence separate.
2. **Which origin matters?** Compare minimal intervals to those that can include
   one shared preceding unit, one shared following unit, or either, holding the
   maximum width at three. Compare ranking by shared positions alone, reciprocal
   choices, a capitalization check and changes between more dissimilar
   spellings. Also drop the left, right, both or interior boundary requirements
   at application time.
3. **Can the exchange teach us about smaller units?** Count shorter aligned
   words that survive at either end of an exchange. Require both proposed parts
   to occur independently at least three times as often as the old unit. A
   one-letter part must occur alone in a training row. Make one further division
   at most. Compare all cut controls in [cuts.py](cuts.py). Measure cut
   recovery, then compare repairing only the original outputs with learning and
   applying exchanges again on the revised rows.
4. **How dependent is this on repeated forms?** Refit divisions and exchanges
   with CK's training rows removed and with a comparison subset matched exactly
   for rows at each letter length. Check same-CK and known different-owner
   non-CK pairs. Drop whole training matches and then pairs with either side one
   original projected word away from a training row. Report equal weight by
   component and by distinct letter change.
5. **What happens without a known alternative?** Read a deterministic sample of
   unlinked inputs with five to twelve alphabetic words, allowing apostrophes
   and ending with a period. Select 96 before inspecting answers, then 64
   disjoint sources with inferred preceding-origin rate at least 1/8 and neither
   complete spelling a subsequence of the other. Take 32 other sources with
   directly linked far alternatives as a reading check. Sample components at
   most once. The second sample is deliberately selective.

## Development observations that shaped the plan

Fixed groups of four recovered 8,774 direct letter strings. Of those, 7,948 were
exchanges adding or removing the four letters of `that`. Keep this case
separate. On the stricter direct spelling contrast, indicated by `D_far`,
inferred and supplied cuts yielded 463 and 217 matches in 1,548 trials. Inferred
cuts often grouped the preceding word with the changed material. This led to the
additional shared origin comparison and a sensitivity check excluding
`planning`. Allowing a preceding origin raised the scores to 630 and 687.

For cut repair, we first compared thresholds of zero, one and three, both with
and without single-letter restrictions. Other checks included observations at
the start or end of rows, as entire rows, and adjacent in either order. We
explored these on every eighth development row. On the complete development set,
word F1 rose from 77.37 to 78.37. Requiring the two proposed parts to be
independently attested and adjacent on three occasions, without exchange
evidence, reached 78.26. Learning exchanges again raised the count of exact
words on `D_far` with the preceding origin from 162 to 196 but reduced letter
matches from 630 to 602. Both changes matter.

## Blinding and checks

[review.py](review.py) selects rows by a fixed hash, hides methods, shuffles the
order, groups identical answers and shows each source at most once per reader.
Compare inferred raw count, inferred rate, inferred preceding origin and
supplied preceding origin. Use two fresh AI readers per batch with the same
[rubric](reading.md), no method information and no evidence other than the
displayed rows. Both must assign 3 to count as strict success. Report agreement,
grammaticality and uncertainty as well. Each reader sees only unspaced proposed
letters. Reading a plausible division is a different task from recovering those
boundaries automatically. The readers have related training, so concordance is
descriptive.

The exact contrast definitions and controls are executable in
[score.py](score.py), [contrast.py](contrast.py) and [write.py](write.py). Treat
these as descriptive experiments and retain negative comparisons.
