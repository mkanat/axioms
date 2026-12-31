# Does the sampling limit explain the value of earlier positions?

The [original comparison](../README.md) takes up to 1,024 witnesses at a time.
Sometimes the word chosen locally has a longer witness outside that sample.
Taking every witness could remove useful changes. It could also admit longer
Collections where too few documents had been found.

This is a sensitivity check on the **same** PG-19 and WikiText test prompts. An
exploratory count first removed the limit on the final three positions only,
leaving shorter alignments as originally sampled. On the book openings the local
and selective rules went from 12,746 and 12,904 hits to 12,752 and 12,931. On
the book interiors always following the longer alignment overtook the selective
rule by four hits. On WikiText the selective advantage was just one hit after
excluding prompts with repeated passages. We chose the following checks after
seeing these results.

1. Reuse all three prompt lists. Keep the original rules for when to take
   shorter alignments, choosing among candidates, when to stop extending the
   Collection and resolving ties. Increase only the maximum number of
   occurrences considered, at **every** width including the one-word and
   two-word fallback. Keep every abstention.
2. Compare the local choice with always taking the longest accepted alignment
   and with keeping a local choice that still has one witness there. Compare
   also with reversing or rotating the earlier words. Recompute each local
   choice under the same conditions as its challenger. Count every next token,
   including End, and separately count alphabetic hits.
3. Check the original sample against the recorded predictions, including ties
   and both order controls. Check the full computation against a slower direct
   count on small fixtures. Show totals by local width, changes that fix or
   spoil an answer and variation between documents.
4. As secondary diagnostics use the
   [same passage screen](../README.md#how-much-depends-on-repeated-passages) to
   exclude flagged prompts, then in a separate comparison retain every prompt
   and withhold the implicated training paragraphs. Keep the choice of local
   alignment width and the original sample fixed before withholding. These
   checks use later words from the test text and cannot be used by the writer.
   The main comparison sends only the visible prefix.
