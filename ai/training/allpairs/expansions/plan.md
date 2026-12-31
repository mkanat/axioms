# Before scoring

Use only Tatoeba train.txt. Treat whole unlinked exterior matches as possible
exchanges. As in [rephrase](../../rephrase/exchanges.py), require three
alphabetic-initial words outside and at most four distinct eligible occupants.
Keep one through three alphabetic-initial words inside, compare every two or
three against every one, exclude units present in the Collection. Preserve one
train line pair per distinct shared frame per exchange. In preparing these data
I corrected an initial pruning error that would have removed four-word rows
after position zero. No test read.

For every member of each Collection align that member and the proposed unit on
their longest common prefix (at least two characters). Record the other
Collection members in order with a hole, the lost ending and the acquired
ending. Use this relationship as origin and count distinct retained beginnings.
Try its change on new inputs with the same hole surroundings, excluding the
input beginning from its own support. Require at least two other beginnings.
Require an observed output Mass outside the input members. Never add a
prediction to observations.

Supply just the longer changed interval. Use the highest whole-frame count for
direct retrieval. Try the most supported family when available, otherwise
direct. Compare on the identical family choices using only unit frequency, and
using support pooled across hole surroundings of the same width and position.
Break ties by output frequency then lexically. Report paired changes, coverage
and inventory ceilings.

Evaluate exact exchange types once per channel, also give row counts. Remove
maximal common left then right runs from English pairs, keeping the above shape
and disjointness of occupants with no exterior restriction. Separate direct
links and non-direct shared translations in at least two languages. Check absent
exchanges independently by literal single-interval substitution in all training
rows, including crowded and short frames. Break out alphabetic-only cases, first
versus later member, and missing input exposures. Include failures. Test
components have appeared in earlier studies. I inspected dev exchange counts and
examples before this plan. No tuning on test.

Development exposed substantial losses when overriding direct observations (21
direct and 81 indirect types). Before opening test, add a secondary conservative
comparison using a family only on direct abstention. Keep the original priority
and all original comparisons. Also count distinct rules behind successful
unobserved exchanges so that one common transformation is distinguishable from
broad transfer. The first attempt to read dev frames coincided with a training
replay and failed. The completed replay matched the earlier corrected frame file
byte for byte, and dev then ran successfully.
