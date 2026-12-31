# Frozen transfer design

Build links only on casefolded Brown train, punctuation retained. Reuse
[reciprocity](../../reciprocity/README.md)'s unrestricted narrow rule and
enumerate **all** enabling changed-frame pairs. Compare the least fixed point to
counting successful walks with repetitions at each pass. Count each distinct
pair of witnessed changed trigrams only once for the unique score. Also require
a concrete proof using separate Brown documents for all trigrams. Keep one
canonical successful document-separated proof per pair, first by generation then
enumeration order, a lower bound. Count distinct changed trigram pairs extending
such proofs. Compare how many pairs survive and how often documents or evidence
are recycled.

Use the other Brown documents (dev and test together) only for transfer offers.
For each distinct L y R with alphabetic y try every x sharing **exactly one**
narrow frame with y in training. Require L x or x R in Brown train, and L x R
absent throughout Brown. Group alternatives by offer, x frequency band and bands
for counts of L x and x R, with zero separate and positive bands 1, 2-3, 4-7
etc. Keep groups with at least two choices. Also compare within identical
partial scores. Evaluate L x R once per choice against the first 1,218 PG-19
training books in prepared order, staying within paragraphs. Primary success
requires at least two distinct books. Report one-book sensitivity. These splits
have been used in previous studies. No tuning on book results.

Choose one x per group. Compare common signed neighbors, partial fixed origins
as in reciprocity (no changed endpoint link needed), number of changed row pairs
regardless of link, walk counts at the unrestricted fixed point and two more
passes, unique and document-separated witnesses. Also break partial ties by each
proof count. Use a fixed SHA-256 order for residual ties and as a baseline.
Report paired gains and losses against partial on the identical opportunities,
abstentions as zero evidence with the same fallback, and results restricted to
groups with at least one document-separated proof. Measure per-offer successes,
repeated targets, and unique output confirmations. These are observations of new
positions only.
