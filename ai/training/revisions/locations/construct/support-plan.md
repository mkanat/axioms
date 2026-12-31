# Which complete paragraphs remain possible?

After defining the writer and running it on a development rehearsal, and before
scoring those outputs, add the following diagnostic. When an insertion count is
supported by some greatest alignment, that does not guarantee that the right
words can be placed at the right places on one path. For example, when identical
words repeat, the same missing word can have more than one possible home, yet
never occupy both.

For each known reference, ask whether **any** greatest path can construct the
exact wording. Check separately using all spans on a path and permitting each
span to be declined. Keep the set of reachable reference prefix lengths after
each pair of origins, following only compatible pairs in consecutive layers. On
a transition, append the visible words and, where allowed, the intervening
earlier words. Advance only on equality with the next portion of the reference.
Keep paths separate until they reach the same pair with the same prefix length.
Report how often a reference is possible when the primary path failed. No
reference-dependent choice is sent back to a writer.

For exactness, compare whole output and all missing runs at their actual gaps
separately. For uncertainty in the total number of inserted words, measure
whether each supported set contains the right count, the number of alternatives
in the set and the success of singleton sets. Record whether the supported
counts have holes and compare to taking the entire range of counts from zero to
the earlier width. These diagnostics add no prediction rule.
