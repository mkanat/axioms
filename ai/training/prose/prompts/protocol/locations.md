# The three places are given

Consider a record ending three statements with names. Our
[open writer](../plan.md) must supply a name unaided. Suppose we had identified
the three earlier name locations. Could we locate the one that belongs at the
end of a rephrased question? And what changes if we know how many times to use
each location across three questions?

This separate diagnostic gives extra information. We know each complete
statement up to the name slot and the boundaries of the slots. At each slot,
position zero would contain the first word of the name. Mask the names and
shuffle the three statements and requests independently by hash. The task then
requires no knowledge of spelling a person's name. A correct location would
identify the whole name under any assignment of names to locations. No placement
of the name or final punctuation is credited to the open writer.

Use the same 72 records as in the open trials. The main test here is 216
wordings with a different closing pair of words from the original cue. The 216
echoes give a positive control. Use all of them. Release the side information
only after the open ledger is sealed. The digest of the masked assignments
before release is
80a20210e8c452e8e5daab12ba228c824756288d33d0e52daa148ab2aaf00f50.

## Shared positions

[Similarity from Symbols](../../../../symbols.md) describes changing the origin,
comparing distances and aligning Collections. For each request, compare its
visible text with each of the three statements.

- Count distinct shared Masses (**shared**). Also compare the count of shared
  terms distinctive to one statement and the count of all matching pairs of
  occurrences.
- Align by the proposed name and count matching words in the same signed column
  (**column**). Compare suffix length, alignment by Start, a reversed statement
  and one rotated by one position. Move the origin to the best common shift and
  count how many positions still agree.
- Take ordered pairs of Masses within each row. Count shared distinct triples of
  first Mass, second Mass and distance (**signed**). Compare same order alone,
  adjacent pairs, reversed order at the same distance and distance without
  regard to order.

Compare shared words and signed columns directly. Also let the placement
comparisons decide ties in shared words. A rule marked with a plus uses the
quantity on the right only at a tie. Do not tune coefficients or thresholds.

## What if they used different words?

Each distinct request Mass x absent from the three statements gets one vote. For
each location, use as possible origins only Masses y occurring in that statement
alone. Use the strongest match among those y for that location. A vote requires
a unique highest value among the three locations. Empty sets give zero support.

- Break the Mass into characters. Count the common prefix, common ending or
  longest shared consecutive run (**pieces**), each separately. Also compare a
  single character substitution, addition or deletion. Keep any punctuation as
  printed in the shared spelling representation.
- Take the whole training article as a component. Among articles containing y,
  compare the fraction that also contain x (**article**). Then require x and y
  to occur together in a paragraph on that same article (**paragraph**). These
  are co-occurrence controls that allow every relative position within their
  respective components. They may capture shared subject matter without
  identifying any more specific connection. An unobserved y offers zero support.
- Check the unadjusted joint article count (**raw**). For the **rotation**
  control, offset the article positions of one word by one, wrapping around.
  Visit each unordered pair when the less frequent spelling by token count
  appears. Count how often the other word was present in the immediately
  preceding nonempty article. At a frequency tie the first spelling in lexical
  order triggers the visit. Use the same denominator for article and rotation.
  This preserves the article counts. Neighbors can still share subject matter.
- A single pass while measuring the [word alternatives](recognition.md) records
  these observations for the 20,838 distinct pairs of terms. No label enters the
  observations or the voting program. Seal the location votes before reading the
  key.

Use **shared+paragraph** for the primary test of further evidence after a tie on
common words. Compare with staying tied, direct signed columns, letter runs,
whole articles and the rotated articles. Keep variants using each source alone,
and tie checks giving first priority to shared words followed by either the
signed columns or letter runs, then paragraph support.

## Reusing an assignment

Keep the following questions separate.

1. **Direct.** Which location has strongest support for the one request? Keep
   every tied maximum.
2. **Mutual.** Suppose all three requests are known, one for each location. Take
   a link only when each side points uniquely to the other. Keep unassigned
   requests unresolved.
3. **Iterate.** Remove the mutually accepted links from consideration. Check the
   remaining rows and columns again. Stop when there are no further links. A
   last link can follow by elimination even if its own evidence is empty. Record
   both useful recoveries and propagated mistakes.
4. **Joint.** Compare all six assignments by the sum of their evidence,
   preserving the priority order when comparing those sums. Keep all tied
   maxima. A request has a determinate answer when all winning assignments give
   it the same location.

For primary credit require a unique correct answer. Count how often all three
were uniquely correct in the same record. Keep the unresolved and wrong counts,
plus a secondary tally dividing credit equally over the possible locations for
one request. A tie contributes only when the desired location is among the
remaining ones. Inspect the 40 rewordings that preserve the final word
separately from the other 176, and distinguish cases where common words already
favor one answer from those where they tie. Compare all decisions on identical
records. The absolute number of attempts is 216 per wording, with 72 families.
Multiple name spellings and permutations cannot increase the number of
independent opportunities in this conditional test.
