# Predict the next name without a candidate list

The [earlier procedure](../transfer/README.md) used the new position `in U , V`
mostly to decide whether U was a useful continuation. A rotation of V changed
very few answers, because the high-frequency V spellings kept their eligibility.
Here we ask what the **identity** of V can do. Can a generated U now serve as an
origin and select the correct next name? Keep the same question open when that
next name is missing from the entire subject article.

## Eligibility and separation

Use the previous 9,174 subjects and their checksummed city and year
[decisions](../transfer/outputs.sha256) without modification. We have already
scored the cities and years in this group. We have not opened the state fields.
Independently evaluate [another 1,518 people](../baseball/extra.md) with
incomplete game dates, withheld from the earlier register panel. The question
asks for a sentence with an additional place name at each event. There is no
supplied city name, list of states, or country at generation.

We know the second group has 1,179 matching headings and 1,180 matching pages.
Exclude all those pages from discovery along with all the previously excluded
titles. Recover each original discovery ordinal and check every removed pair
against the subject's page. Verify that subtracting contributions from the
previous document counts leaves the strongest roles and sentence frames the
same. Rebuild the initial names and aligned positions on this reduced set. Use
these to apply the same article-to-city rule to the second group.

A separate agent prepared [state names for scoring](../baseball/states.md)
without using the article corpus or seeing any forecasts. The two US event
fields are scorable together on 8,659 previous records and 1,439 additional
records. Exclude events outside that mapping from the state score, including two
US events marked `<unmapped>`. Keep them for the four-field score. The two state
files have these digests in panel order.

- `16724762bfa00a6b93e07166e29991765fa9fe3a746209b923b247d1d0de4caa`
- `0de1c33feb9371290ac34f3dbbd1d728c268dd9944127e2b672c089af06a147e`

The extra four-field answer file has digest
`44eb68980ae27fe3394eae947d78d8e5f88df1cd79b2e1719cafedeca366062b`. Save
predictions and their checksum before opening any of these three keys.

## Decision

The most frequent intervening Mass is still a comma. For each already chosen U,
take the capitalized run V immediately after that comma on the same occurrence.
If unavailable, find the V supported on the most discovery pages in that very
position relative to U. Use only the recorded `in U , V` observations. Break
ties by first occurrence in the table, ordered by article and then by spelling
within the article. Retain casing from an actual occurrence. Replace each name
Collection in the earlier sentence by `U , V`. To emit a full sentence require
all four names and both years. The [program](generate.py) also retains the
four-field results.

## Measurement

The principal test of transfer is on scorable events where the automatically
selected U matches the reference city and the local V is unavailable. This
stratum is determined only at scoring time. Count exact V, including missing
predictions as failures. Also show the subset where the reference V does not
occur in any paragraph on that page after folding and tokenization. Compare with
the same lookup after rotating V by half the discovery observations. Also use
the most common V, U itself and the other event's projection as controls. Report
paired gains and losses against rotation.

Measure the complete procedure with all six fields correct as a fraction of
every scorable person and of complete six-field sentences. Report the same for
local evidence alone, global evidence alone and the stricter four-field rule.
Count records with different state names separately. Give the two panels
separate results. Check the four-field decisions on the additional subjects
against the introduction and the prior direct word and date rule. These probes
concern literal positions, spelling and evidence of a relationship. A name can
refer to more than one locality.
